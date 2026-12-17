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
