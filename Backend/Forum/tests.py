from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from accounts.models import ProfilePicture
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
        self.assertFalse(self.client.get(self.url).json()["can_edit"])
        self.assertEqual(self.client.delete(self.url).status_code, 403)

        self.client.force_login(self.author)
        self.assertTrue(self.client.get(self.url).json()["can_delete"])
        self.assertTrue(self.client.get(self.url).json()["can_edit"])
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

    def test_notification_uses_senders_current_avatar_and_original_timestamp(self):
        import uuid
        # The recipient has a picture too, but it must never be used as the sender avatar.
        ProfilePicture.objects.create(user=self.owner, image=b"recipient")
        picture = ProfilePicture.objects.create(user=self.writer, image=b"sender")
        reply_id = self.send(self.writer, "Hi @reader")
        timestamp = Reply.objects.get(pk=reply_id).created_at
        for recipient in (self.owner, self.reader):
            item = self.notifications(recipient)["notifications"][0]
            self.assertEqual(item["avatar_version"], str(picture.version))
            self.assertEqual(item["author"], self.writer.username)
            self.assertEqual(timezone.datetime.fromisoformat(item["created_at"]).replace(microsecond=0),
                             timestamp.replace(microsecond=0))
            self.assertNotIn("image", item)
        old_version = picture.version
        picture.version = uuid.uuid4()
        picture.save(update_fields=["version"])
        self.assertNotEqual(old_version, picture.version)
        self.assertEqual(self.notifications(self.owner)["notifications"][0]["avatar_version"], str(picture.version))
        picture.delete()
        self.assertIsNone(self.notifications(self.owner)["notifications"][0]["avatar_version"])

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


class VoteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.author = users.create_user(username="vote-author")
        cls.reader = users.create_user(username="vote-reader")
        cls.other = users.create_user(username="vote-other")
        cls.post = Post.objects.create(user=cls.author, title="Help", body="Question")
        cls.reply = Reply.objects.create(post=cls.post, author=cls.author, body="Answer")
        cls.url = f"/api/forum/posts/{cls.post.pk}/"
        cls.post_vote = cls.url + "vote/"
        cls.reply_vote = cls.url + f"replies/{cls.reply.pk}/vote/"

    def vote(self, url, value):
        return self.client.put(url, {"value": value}, content_type="application/json")

    def test_votes_are_idempotent_changeable_and_independent(self):
        from .models import PostVote

        self.client.force_login(self.reader)
        for _ in range(2):
            self.assertEqual(self.vote(self.post_vote, 1).json(), {"vote_score": 1, "viewer_vote": 1})
        self.assertEqual(PostVote.objects.count(), 1)
        self.assertEqual(self.vote(self.post_vote, -1).json(), {"vote_score": -1, "viewer_vote": -1})
        self.assertEqual(self.vote(self.reply_vote, 1).status_code, 404)
        self.client.force_login(self.other)
        self.assertEqual(self.vote(self.post_vote, 1).json(), {"vote_score": 0, "viewer_vote": 1})
        self.assertNotIn("viewer_vote", self.client.get(self.url).json()["replies"][0])
        self.client.force_login(self.reader)
        self.assertEqual(self.vote(self.post_vote, 0).json(), {"vote_score": 1, "viewer_vote": 0})
        self.assertEqual(PostVote.objects.count(), 1)

    def test_guests_own_content_invalid_values_and_cross_thread(self):
        for url in (self.post_vote,):
            self.assertEqual(self.vote(url, 1).status_code, 401)
            self.client.force_login(self.author)
            self.assertEqual(self.vote(url, 1).status_code, 403)
            self.client.force_login(self.reader)
            for value in (True, "1", 2, -2, None, 1.0):
                self.assertEqual(self.vote(url, value).status_code, 400)
            self.client.logout()
        self.client.force_login(self.reader)
        different = Post.objects.create(user=self.author, title="Other", body="Other")
        self.assertEqual(self.vote(f"/api/forum/posts/{different.pk}/replies/{self.reply.pk}/vote/", 1).status_code, 404)
        self.assertEqual(self.vote("/api/forum/posts/999999999999999999999/vote/", 1).status_code, 404)

    def test_counts_not_multiplied_and_viewer_fields_private(self):
        Reply.objects.create(post=self.post, author=self.author, body="Another")
        for user in (self.reader, self.other):
            self.client.force_login(user)
            self.vote(self.post_vote, 1)
        feed = self.client.get("/api/forum/posts/").json()["posts"][0]
        detail = self.client.get(self.url).json()
        for item in (feed, detail):
            self.assertEqual((item["reply_count"], item["vote_score"], item["viewer_vote"], item["can_vote"]),
                             (2, 2, 1, True))
        self.assertNotIn("vote_score", detail["replies"][0])
        self.client.logout()
        detail = self.client.get(self.url).json()
        self.assertEqual((detail["vote_score"], detail["viewer_vote"], detail["can_vote"]), (2, 0, False))
        self.assertNotIn("viewer_vote", detail["replies"][0])

    def test_votes_require_csrf(self):
        from django.test import Client

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.reader)
        self.assertEqual(client.put(self.post_vote, {"value": 1}, content_type="application/json").status_code, 403)
        token = client.get("/api/forum/csrf/").json()["token"]
        self.assertEqual(client.put(self.post_vote, {"value": 1}, content_type="application/json",
                                    HTTP_X_CSRFTOKEN=token).status_code, 200)

    def test_cascade_deletion(self):
        from .models import PostVote, ReplyVote

        self.client.force_login(self.reader)
        self.vote(self.post_vote, 1)
        # Previously stored reply votes remain intact until their target is deleted.
        ReplyVote.objects.create(reply=self.reply, user=self.reader, value=1)
        self.client.force_login(self.author)
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertFalse(PostVote.objects.exists())
        self.assertFalse(ReplyVote.objects.exists())

    def test_query_count_does_not_grow_with_posts_or_replies(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        self.client.force_login(self.reader)
        def query_count(url):
            with CaptureQueriesContext(connection) as queries:
                self.assertEqual(self.client.get(url).status_code, 200)
            return len(queries)

        baseline = [query_count("/api/forum/posts/"), query_count(self.url)]
        for i in range(10):
            Post.objects.create(user=self.author, title=f"Post {i}", body="Body")
            Reply.objects.create(post=self.post, author=self.author, body=f"Reply {i}")
        self.assertEqual([query_count("/api/forum/posts/"), query_count(self.url)], baseline)



class PinAndEditTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.owner = users.create_user(username="owner")
        cls.other = users.create_user(username="other")
        cls.staff = users.create_user(username="moderator", is_staff=True)
        cls.post = Post.objects.create(user=cls.owner, title="Welcome", body="Hi", tags=["General"])
        cls.newer = Post.objects.create(user=cls.other, title="Newer", body="Hello")
        cls.reply = Reply.objects.create(post=cls.post, author=cls.other, body="Thanks")
        cls.url = f"/api/forum/posts/{cls.post.pk}/"

    def put(self, endpoint, payload):
        return self.client.put(self.url + endpoint + "/", payload, content_type="application/json")

    def test_staff_can_moderate_posts_without_editing_them(self):
        self.client.force_login(self.staff)
        detail = self.client.get(self.url).json()
        self.assertTrue(detail["can_delete"])
        self.assertFalse(detail["can_edit"])
        self.assertEqual(self.put("edit", {"title": "Changed", "body": "Changed"}).status_code, 403)
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())
        self.assertFalse(Reply.objects.filter(pk=self.reply.pk).exists())

    def test_staff_can_delete_comments_and_preserve_nested_replies(self):
        child = Reply.objects.create(post=self.post, author=self.owner, parent=self.reply, body="Nested")
        self.client.force_login(self.staff)
        detail = self.client.get(self.url).json()
        self.assertTrue(all(reply["can_delete"] for reply in detail["replies"]))
        self.assertEqual(self.client.delete(self.url + f"replies/{self.reply.pk}/").status_code, 204)
        self.assertFalse(Reply.objects.filter(pk=self.reply.pk).exists())
        child.refresh_from_db()
        self.assertIsNone(child.parent_id)
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_pin_and_unpin_are_staff_only_and_order_the_feed(self):
        self.assertEqual(self.put("pin", {"pinned": True}).status_code, 401)
        self.client.force_login(self.owner)
        self.assertEqual(self.put("pin", {"pinned": True}).status_code, 403)
        self.client.force_login(self.staff)
        self.assertEqual(self.put("pin", {"pinned": "true"}).status_code, 400)
        self.assertEqual(self.put("pin", {"pinned": True}).status_code, 200)
        self.assertTrue(self.client.get(self.url).json()["can_pin"])
        self.client.logout()
        feed = self.client.get("/api/forum/posts/").json()["posts"]
        self.assertEqual(feed[0]["id"], self.post.pk)
        self.assertTrue(feed[0]["is_pinned"])
        self.assertFalse(self.client.get(self.url).json()["can_pin"])
        self.client.force_login(self.staff)
        self.assertEqual(self.put("pin", {"pinned": False}).status_code, 200)
        self.assertEqual(self.client.get("/api/forum/posts/").json()["posts"][0]["id"], self.newer.pk)

    def test_edit_is_owner_only_and_preserves_existing_content_relationships(self):
        from .models import PostVote
        payload = {"title": "Welcome! 🎉", "body": "Happy studying! 💚👩🏽‍💻", "is_pinned": False}
        self.assertEqual(self.put("edit", payload).status_code, 401)
        for user in (self.other, self.staff):
            self.client.force_login(user)
            self.assertEqual(self.put("edit", payload).status_code, 403)
        self.client.force_login(self.staff)
        self.put("pin", {"pinned": True})
        PostVote.objects.create(post=self.post, user=self.other, value=1)
        self.client.force_login(self.owner)
        self.assertEqual(self.put("edit", {"title": "", "body": "Hi"}).status_code, 400)
        self.assertEqual(self.put("edit", payload).status_code, 200)
        detail = self.client.get(self.url).json()
        self.assertEqual((detail["title"], detail["body"]), (payload["title"], payload["body"]))
        self.assertEqual((detail["is_pinned"], detail["tags"], detail["reply_count"], detail["vote_score"]),
                         (True, ["General"], 1, 1))
        self.assertEqual(detail["replies"][0]["id"], self.reply.pk)

    def test_emoji_round_trip_in_new_post_and_comment(self):
        self.client.force_login(self.owner)
        body = "Let's study 📚🐍! 👩🏽‍💻"
        response = self.client.post("/api/forum/posts/", {"title": "Hello 👋", "body": body}, content_type="application/json")
        self.assertEqual(response.status_code, 201)
        url = f"/api/forum/posts/{response.json()['id']}/"
        self.client.force_login(self.other)
        response = self.client.post(url + "replies/", {"body": "Thanks! 🙌💚"}, content_type="application/json")
        self.assertEqual(response.status_code, 201)
        detail = self.client.get(url).json()
        self.assertEqual(detail["title"], "Hello 👋")
        self.assertEqual(detail["body"], body)
        self.assertEqual(detail["replies"][0]["body"], "Thanks! 🙌💚")
