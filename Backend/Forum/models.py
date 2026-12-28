from django.db import models
from django.conf import settings
# Create your models here.
class Post(models.Model):
    class Tag(models.TextChoices):
        GENERAL = "General", "General"
        ICS31 = "ICS31", "ICS 31"
        ICS32 = "ICS32", "ICS 32"
        ICS33 = "ICS33", "ICS 33"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="forum_posts",
        )
    tags = models.JSONField(default=list, blank=True)
    title = models.CharField(max_length=200)
    is_pinned = models.BooleanField(default=False)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.title


class Reply(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="replies",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="forum_replies",
    )
    parent = models.ForeignKey(
    "self",
    on_delete=models.CASCADE,
    null=True,
    blank=True,
    related_name="children",
)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reply by {self.author} on {self.post}"

class Bookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "post"], name="unique_forum_bookmark"),
        ]


class Notification(models.Model):
    class Kind(models.TextChoices):
        COMMENT = "comment", "Comment"
        REPLY = "reply", "Reply"
        MENTION = "mention", "Mention"

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                  related_name="forum_notifications")
    reply = models.ForeignKey(Reply, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=7, choices=Kind.choices)
    read = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["recipient", "reply"], name="unique_forum_notification"),
        ]
        indexes = [
            models.Index(fields=["recipient", "-id"], name="forum_notification_recent"),
            models.Index(fields=["recipient", "read"], name="forum_notification_unread"),
        ]


class PostVote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="votes")
    value = models.SmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["post", "user"], name="unique_forum_post_vote"),
            models.CheckConstraint(condition=models.Q(value__in=[-1, 1]), name="valid_forum_post_vote"),
        ]


class ReplyVote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reply = models.ForeignKey(Reply, on_delete=models.CASCADE, related_name="votes")
    value = models.SmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["reply", "user"], name="unique_forum_reply_vote"),
            models.CheckConstraint(condition=models.Q(value__in=[-1, 1]), name="valid_forum_reply_vote"),
        ]
