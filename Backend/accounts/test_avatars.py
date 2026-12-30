import base64
import io

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase
from PIL import Image

from Forum.models import Post, Reply
from .models import ProfilePicture


def encoded_image(color="blue", size=(320, 180)):
    image = Image.new("RGB", size, color)
    data = io.BytesIO()
    exif = Image.Exif()
    exif[270] = "Original private metadata"
    image.save(data, format="JPEG", exif=exif)
    return base64.b64encode(data.getvalue()).decode("ascii")


class ProfilePictureTests(TestCase):
    def setUp(self):
        cache.clear()
        users = get_user_model().objects
        self.user = users.create_user(username="student", password="StrongPassword!42")
        self.other = users.create_user(username="other", password="StrongPassword!42")
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.user)

    def change(self, data, client=None):
        client = self.client if client is None else client
        csrf = client.get("/api/account/csrf/").json()["token"]
        return client.post("/api/account/update-avatar/", data, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)

    def test_upload_normalizes_and_displays_only_version_in_profile_and_forum(self):
        self.assertIsNone(self.client.get("/api/me/profile/").json()["avatar_version"])
        response = self.change({"image": encoded_image()})
        self.assertEqual(response.status_code, 200, response.content)
        version = response.json()["avatar_version"]
        public = Client()
        picture = public.get(f"/api/account/avatars/{version}/")
        self.assertEqual(picture.status_code, 200)
        self.assertEqual(picture["Content-Type"], "image/jpeg")
        self.assertEqual(picture["X-Content-Type-Options"], "nosniff")
        self.assertLessEqual(len(picture.content), 96 * 1024)
        with Image.open(io.BytesIO(picture.content)) as result:
            self.assertEqual(result.size, (256, 256))
            self.assertEqual(result.format, "JPEG")
            self.assertFalse(result.getexif())
        self.assertEqual(self.client.get("/api/me/profile/").json()["avatar_version"], version)
        self.assertEqual(self.client.get("/api/dashboard/welcome/").json()["avatar_version"], version)
        post = Post.objects.create(user=self.user, title="Question", body="Hello")
        Reply.objects.create(post=post, author=self.other, body="No avatar")
        Reply.objects.create(post=post, author=self.user, body="Has avatar")
        feed = public.get("/api/forum/posts/").json()
        self.assertEqual(feed["posts"][0]["avatar_version"], version)
        detail = public.get(f"/api/forum/posts/{post.pk}/").json()
        self.assertEqual(detail["avatar_version"], version)
        self.assertEqual([reply["avatar_version"] for reply in detail["replies"]], [None, version])
        self.assertNotIn("image", detail)

    def test_replacement_and_removal_invalidate_old_public_url(self):
        original = self.change({"image": encoded_image("red")}).json()["avatar_version"]
        replacement = self.change({"image": encoded_image("green")}).json()["avatar_version"]
        self.assertNotEqual(original, replacement)
        self.assertEqual(ProfilePicture.objects.count(), 1)
        self.assertEqual(self.client.get(f"/api/account/avatars/{original}/").status_code, 404)
        self.assertEqual(self.change({"remove": True}).json(), {"avatar_version": None})
        self.assertEqual(self.client.get(f"/api/account/avatars/{replacement}/").status_code, 404)
        self.assertEqual(self.client.get("/api/me/profile/").json()["avatar_version"], None)
        self.assertEqual(ProfilePicture.objects.count(), 0)

    def test_upload_rejects_non_images_large_images_and_anonymous_users(self):
        self.assertEqual(self.change({"image": "not base64"}).status_code, 400)
        svg = base64.b64encode(b"<svg><script>alert(1)</script></svg>").decode()
        self.assertEqual(self.change({"image": svg}).status_code, 400)
        self.assertEqual(self.change({"image": "A" * 524_292}).status_code, 400)
        self.assertEqual(self.change({"image": encoded_image(size=(4100, 2))}).status_code, 400)
        self.assertEqual(self.change({"image": encoded_image()}, Client(enforce_csrf_checks=True)).status_code, 401)
        self.assertEqual(self.client.post("/api/account/update-avatar/", {"image": encoded_image()},
            content_type="application/json").status_code, 403)
        self.assertEqual(ProfilePicture.objects.count(), 0)

    def test_user_cannot_change_another_users_picture(self):
        own = self.change({"image": encoded_image()}).json()["avatar_version"]
        other_client = Client(enforce_csrf_checks=True)
        other_client.force_login(self.other)
        other = self.change({"image": encoded_image("red"), "user_id": self.user.pk}, other_client).json()["avatar_version"]
        self.assertNotEqual(own, other)
        self.change({"remove": True, "user_id": self.user.pk}, other_client)
        self.assertEqual(str(ProfilePicture.objects.get(user=self.user).version), own)
        self.assertFalse(ProfilePicture.objects.filter(user=self.other).exists())
