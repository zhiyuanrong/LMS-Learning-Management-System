import re

from django.contrib.auth import get_user_model

from .models import Notification

# Match Django usernames, not the @ in an ordinary email address.
MENTION = re.compile(r"(?<![\w.@+-])@([\w.@+-]+)")


def notify_reply(reply, post, parent):
    """One notification per recipient, with direct replies taking precedence."""
    recipients = {}
    direct = parent.author_id if parent else post.user_id
    if direct != reply.author_id:
        recipients[direct] = Notification.Kind.REPLY if parent else Notification.Kind.COMMENT

    names = {match.group(1) for match in MENTION.finditer(reply.body)}
    if names:
        candidates = {name for raw in names for name in (raw, raw.rstrip(".")) if 0 < len(name) <= 150}
        users = dict(get_user_model().objects.filter(username__in=candidates, is_active=True)
                     .values_list("username", "pk"))
        for name in names:
            recipient = users.get(name, users.get(name.rstrip(".")))
            if recipient is not None and recipient != reply.author_id:
                recipients.setdefault(recipient, Notification.Kind.MENTION)

    Notification.objects.bulk_create([
        Notification(recipient_id=recipient, reply=reply, kind=kind)
        for recipient, kind in recipients.items()
    ], ignore_conflicts=True)
