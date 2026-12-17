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
