from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from .models import Post, Reply


class ForumModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.poster = users.create_user(username="jason")
        cls.responder = users.create_user(username="morgan")
        cls.post = Post.objects.create(
            user=cls.poster,
            title="Anyone want to study together?",
            body="I'm free Thursday afternoon.",
        )
        cls.reply = Reply.objects.create(
            post=cls.post,
            author=cls.responder,
            body="Thursday works for me.",
        )

    def test_post_uses_existing_user_account(self):
        post = self.poster.forum_posts.get()
        self.assertEqual(post.user, self.poster)
        self.assertEqual(post.title, "Anyone want to study together?")
        self.assertEqual(post.body, "I'm free Thursday afternoon.")

    def test_reply_links_to_post_and_its_own_author(self):
        reply = self.post.replies.get()
        self.assertEqual(reply.post, self.post)
        self.assertEqual(reply.author, self.responder)
        self.assertEqual(reply.body, "Thursday works for me.")
        self.assertEqual(self.responder.forum_replies.get(), reply)

    def test_creation_timestamps_are_saved_and_survive_edits(self):
        for entry in (self.post, self.reply):
            with self.subTest(model=type(entry).__name__):
                entry.refresh_from_db()
                original_timestamp = entry.created_at
                self.assertIsNotNone(original_timestamp)
                self.assertTrue(timezone.is_aware(original_timestamp))
                self.assertLessEqual(original_timestamp, timezone.now())

                entry.body = "Updated message."
                entry.save()
                entry.refresh_from_db()
                self.assertEqual(entry.created_at, original_timestamp)

    def test_display_labels(self):
        self.assertEqual(str(self.post), "Anyone want to study together?")
        self.assertEqual(
            str(self.reply),
            "Reply by morgan on Anyone want to study together?",
        )

    def test_deleting_post_removes_its_replies(self):
        reply_id = self.reply.pk
        self.post.delete()
        self.assertFalse(Reply.objects.filter(pk=reply_id).exists())


class ForumAccessTests(TestCase):
    def setUp(self):
        self.student = get_user_model().objects.create_user(username="student")
        self.post = Post.objects.create(
            user=self.student, title="Study group", body="Thursday?"
        )
        self.reply = Reply.objects.create(
            post=self.post, author=self.student, body="I can join."
        )

    def test_guests_can_read_but_cannot_write(self):
        feed = self.client.get("/api/forum/posts/").json()
        self.assertIsNone(feed["viewer_id"])
        self.assertEqual(feed["notifications"], [])
        self.assertEqual(feed["posts"][0]["id"], self.post.pk)

        thread_url = f"/api/forum/posts/{self.post.pk}/"
        thread = self.client.get(thread_url).json()
        self.assertEqual(thread["replies"][0]["id"], self.reply.pk)

        self.assertEqual(self.client.post("/api/forum/posts/", {}).status_code, 401)
        self.assertEqual(self.client.post(f"{thread_url}replies/", {}).status_code, 401)

    def test_signed_in_student_can_submit_with_csrf(self):
        from django.test import Client

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        token = client.get("/api/forum/csrf/").json()["token"]
        payload = {"title": "New post", "body": "Hello!", "tag": "ICS31"}
        self.assertEqual(
            client.post("/api/forum/posts/", payload, content_type="application/json").status_code,
            403,
        )
        response = client.post(
            "/api/forum/posts/", payload, content_type="application/json", HTTP_X_CSRFTOKEN=token
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Post.objects.get(pk=response.json()["id"]).user, self.student)

        result = client.post(
            f"/api/forum/posts/{self.post.pk}/replies/",
            {"body": "Me too.", "parent_id": self.reply.pk},
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(result.status_code, 201)
        nested = Reply.objects.get(pk=result.json()["id"])
        self.assertEqual(nested.parent, self.reply)
        self.assertEqual(nested.author, self.student)


class BookmarkTests(TestCase):
    def test_bookmarks_are_private_and_idempotent(self):
        users = get_user_model().objects
        student = users.create_user(username="reader")
        other = users.create_user(username="other")
        post = Post.objects.create(user=other, title="Study group", body="Thursday?")
        url = f"/api/forum/posts/{post.pk}/bookmark/"
        self.assertEqual(self.client.put(url).status_code, 401)
        self.client.force_login(student)
        for _ in range(2):
            self.assertEqual(self.client.put(url).status_code, 200)
        self.assertEqual(self.client.get("/api/forum/posts/").json()["bookmarked_post_ids"], [post.pk])

        self.client.force_login(other)
        self.assertEqual(self.client.get("/api/forum/posts/").json()["bookmarked_post_ids"], [])
        self.client.delete(url)

        self.client.force_login(student)
        self.assertEqual(self.client.delete(url).status_code, 200)
        self.assertEqual(self.client.get("/api/forum/posts/").json()["bookmarked_post_ids"], [])

    def test_import_ignores_missing_posts_and_duplicates(self):
        student = get_user_model().objects.create_user(username="reader")
        post = Post.objects.create(user=student, title="Study group", body="Thursday?")
        self.client.force_login(student)
        result = self.client.post(
            "/api/forum/bookmarks/import/",
            {"post_ids": [post.pk, post.pk, post.pk + 1]},
            content_type="application/json",
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual(self.client.get("/api/forum/posts/").json()["bookmarked_post_ids"], [post.pk])


class PostTagTests(TestCase):
    def test_posts_accept_empty_and_multiple_tags(self):
        user = get_user_model().objects.create_user(username="tagtester")
        self.client.force_login(user)
        for tags in (None, [], ["ICS31", "ICS33"], ["ICS32", "ICS32"]):
            response = self.client.post(
                "/api/forum/posts/",
                {"title": "Tagged post", "body": "A discussion.", "tags": tags},
                content_type="application/json",
            )
            self.assertEqual(response.status_code, 201)
            post_id = response.json()["id"]
            detail = self.client.get(f"/api/forum/posts/{post_id}/")
            self.assertEqual(detail.json()["tags"], list(dict.fromkeys(tags or [])))

        invalid = self.client.post(
            "/api/forum/posts/",
            {"title": "Invalid", "body": "A discussion.", "tags": ["Unknown"]},
            content_type="application/json",
        )
        self.assertEqual(invalid.status_code, 400)


class DiscussionInteractionTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.author = users.create_user(username="thread-author")
        self.reader = users.create_user(username="thread-reader")
        self.post = Post.objects.create(user=self.author, title="Thread", body="Discussion")
        self.url = f"/api/forum/posts/{self.post.pk}/"

    def test_only_author_can_delete(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(self.client.delete(self.url).status_code, 401)
        self.client.force_login(self.reader)
        self.assertFalse(self.client.get(self.url).json()["can_delete"])
        self.assertEqual(self.client.delete(self.url).status_code, 403)

        self.client.force_login(self.author)
        self.assertTrue(self.client.get(self.url).json()["can_delete"])
        reply = Reply.objects.create(post=self.post, author=self.reader, body="Comment")
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertFalse(Reply.objects.filter(pk=reply.pk).exists())
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_reader_can_comment_and_reply_to_existing_replies(self):
        self.client.force_login(self.reader)
        url = f"{self.url}replies/"
        parent_id = None
        for body in ("Comment", "Reply", "Nested reply"):
            response = self.client.post(
                url, {"body": body, "parent_id": parent_id}, content_type="application/json"
            )
            self.assertEqual(response.status_code, 201)
            reply = Reply.objects.get(pk=response.json()["id"])
            self.assertEqual(reply.post_id, self.post.pk)
            self.assertEqual(reply.parent_id, parent_id)
            parent_id = reply.pk

        other = Post.objects.create(user=self.author, title="Other", body="Discussion")
        response = self.client.post(
            f"/api/forum/posts/{other.pk}/replies/",
            {"body": "Wrong thread", "parent_id": parent_id},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)


class ReplyDeletionTests(TestCase):
    def test_only_reply_author_can_delete_and_nested_replies_survive(self):
        users = get_user_model().objects
        author = users.create_user(username="post-author")
        reader = users.create_user(username="reply-author")
        post = Post.objects.create(user=author, title="Discussion", body="Hello")
        parent = Reply.objects.create(post=post, author=author, body="Parent")
        reply = Reply.objects.create(post=post, author=reader, parent=parent, body="Reply")
        child = Reply.objects.create(post=post, author=author, parent=reply, body="Nested")
        thread_url = f"/api/forum/posts/{post.pk}/"
        url = f"{thread_url}replies/{reply.pk}/"

        self.assertEqual(self.client.delete(url).status_code, 401)
        self.client.force_login(author)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.client.force_login(reader)
        flags = {row["id"]: row["can_delete"] for row in self.client.get(thread_url).json()["replies"]}
        self.assertEqual(flags, {parent.pk: False, reply.pk: True, child.pk: False})
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Reply.objects.filter(pk=reply.pk).exists())
        child.refresh_from_db()
        self.assertEqual(child.parent_id, parent.pk)


class NotificationTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.owner = users.create_user(username="owner")
        self.writer = users.create_user(username="writer")
        self.reader = users.create_user(username="reader")
        self.unrelated = users.create_user(username="unrelated")
        self.post = Post.objects.create(user=self.owner, title="Study discussion", body="Hello")
        self.url = f"/api/forum/posts/{self.post.pk}/replies/"
        self.inbox = "/api/forum/notifications/"

    def send(self, user, body, parent_id=None):
        self.client.force_login(user)
        response = self.client.post(self.url, {"body": body, "parent_id": parent_id},
                                    content_type="application/json")
        self.assertEqual(response.status_code, 201)
        return response.json()["id"]

    def notifications(self, user):
        self.client.force_login(user)
        return self.client.get(self.inbox).json()

    def test_comment_mentions_and_deduplication(self):
        reply = self.send(self.writer, "Hi @owner, @reader and @reader. @writer unknown@example.com @missing")
        for user, kind in [(self.owner, "comment"), (self.reader, "mention")]:
            inbox = self.notifications(user)
            self.assertEqual(inbox["unread_count"], 1)
            self.assertEqual(len(inbox["notifications"]), 1)
            item = inbox["notifications"][0]
            self.assertEqual((item["reply_id"], item["post_id"], item["kind"]),
                             (reply, self.post.pk, kind))
        self.assertEqual(self.notifications(self.writer)["unread_count"], 0)
        self.assertEqual(self.notifications(self.unrelated)["unread_count"], 0)

    def test_nested_reply_targets_parent_not_every_participant(self):
        comment = self.send(self.writer, "Comment")
        nested = self.send(self.reader, "Reply", comment)
        self.assertEqual(self.notifications(self.owner)["unread_count"], 1)
        item = self.notifications(self.writer)["notifications"][0]
        self.assertEqual((item["kind"], item["reply_id"]), ("reply", nested))

    def test_private_read_idempotent_and_deletion(self):
        comment = self.send(self.writer, "Hi")
        item = self.notifications(self.owner)["notifications"][0]
        url = f"{self.inbox}{item['id']}/read/"
        self.client.force_login(self.reader)
        self.assertEqual(self.client.post(url).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(self.inbox).status_code, 401)
        self.assertEqual(self.client.post(url).status_code, 401)
        self.client.force_login(self.owner)
        for _ in range(2):
            self.assertEqual(self.client.post(url).status_code, 200)
        inbox = self.notifications(self.owner)
        self.assertEqual(inbox["unread_count"], 0)
        self.assertTrue(inbox["notifications"][0]["read"])
        self.client.force_login(self.writer)
        self.assertEqual(self.client.delete(f"{self.url}{comment}/").status_code, 204)
        self.assertEqual(self.notifications(self.owner)["notifications"], [])

    def test_self_comment_without_mentions_does_not_notify(self):
        self.send(self.owner, "Just a note")
        self.assertEqual(self.notifications(self.owner)["notifications"], [])

    def test_notification_store_unavailable_has_actionable_error(self):
        from unittest.mock import patch
        from django.db import DatabaseError
        self.client.force_login(self.owner)
        with patch("Forum.views.Notification.objects.filter", side_effect=DatabaseError):
            response = self.client.get(self.inbox)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["code"], "notification_store_unavailable")
