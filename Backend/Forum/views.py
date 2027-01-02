import json
import logging

from django.middleware.csrf import get_token
from django.db import DatabaseError, transaction
from django.db.models import Count, IntegerField, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.http import HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from accounts.models import ProfilePicture
from .models import Bookmark, Notification, Post, PostVote, Reply
from .notifications import notify_reply


def with_votes(queryset, vote_model, target, user):
    # Independent subqueries prevent the reply/vote joins from multiplying counts.
    votes = vote_model.objects.filter(**{target: OuterRef("pk")})
    scores = votes.order_by().values(target).annotate(total=Sum("value")).values("total")
    viewer_vote = Subquery(votes.filter(user=user).values("value")[:1]) if user.is_authenticated else Value(0)
    return queryset.annotate(
        vote_score=Coalesce(Subquery(scores, output_field=IntegerField()), Value(0)),
        viewer_vote=Coalesce(viewer_vote, Value(0), output_field=IntegerField()),
    )


def vote_data(item, user, owner_id):
    return {
        "vote_score": item.vote_score,
        "viewer_vote": item.viewer_vote,
        "can_vote": user.is_authenticated and owner_id != user.pk,
    }


def can_delete_content(user, owner_id):
    return user.is_authenticated and (user.pk == owner_id or user.is_staff)


def post_data(post, user):
    return {
        "id": post.pk,
        "title": post.title,
        "is_pinned": post.is_pinned,
        "body": post.body,
        "tag": post.tags[0] if post.tags else None,
        "tags": post.tags,
        "author": post.user.get_username(),
        "avatar_version": post.avatar_version,
        "created_at": post.created_at,
        "reply_count": post.reply_count,
        **vote_data(post, user, post.user_id),
    }


def reply_data(reply):
    return {
        "id": reply.pk,
        "post_id": reply.post_id,
        "parent_id": reply.parent_id,
        "body": reply.body,
        "author": reply.author.get_username(),
        "avatar_version": reply.avatar_version,
        "created_at": reply.created_at,
    }


@never_cache
@require_http_methods(["GET", "POST"])
def post_list(request):
    if request.method == "POST":
        return create_post(request)

    posts = with_votes(
        Post.objects.select_related("user")
        .annotate(reply_count=Count("replies"), avatar_version=Subquery(
            ProfilePicture.objects.filter(user_id=OuterRef("user_id")).values("version")[:1],
        ))
        .order_by("-is_pinned", "-created_at", "-id"), PostVote, "post", request.user,
    )
    bookmarked_post_ids = []
    if request.user.is_authenticated:
        bookmarked_post_ids = list(
            Bookmark.objects.filter(user=request.user).values_list("post_id", flat=True)
        )
    return JsonResponse({
        "viewer_id": request.user.pk,
        "posts": [post_data(post, request.user) for post in posts],
        "bookmarked_post_ids": bookmarked_post_ids,
        "notifications": [],  # Notifications are fetched separately.
    })


@never_cache
@require_http_methods(["GET", "DELETE"])
def post_detail(request, post_id):
    if request.method == "DELETE":
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Sign in to delete a post."}, status=401)
        with transaction.atomic():
            post = Post.objects.select_for_update().filter(pk=post_id).first()
            if post is None:
                return JsonResponse({"error": "Post not found."}, status=404)
            if not can_delete_content(request.user, post.user_id):
                return JsonResponse({"error": "Only the author or staff can delete this post."}, status=403)
            post.delete()
        return HttpResponse(status=204)

    post = with_votes(
        Post.objects.select_related("user")
        .annotate(reply_count=Count("replies"), avatar_version=Subquery(
            ProfilePicture.objects.filter(user_id=OuterRef("user_id")).values("version")[:1],
        ))
        .filter(pk=post_id), PostVote, "post", request.user,
    ).first()
    if post is None:
        return JsonResponse({"error": "Post not found."}, status=404)

    replies = post.replies.select_related("author").annotate(avatar_version=Subquery(
        ProfilePicture.objects.filter(user_id=OuterRef("author_id")).values("version")[:1],
    )).order_by("created_at", "id")
    return JsonResponse({
        **post_data(post, request.user),
        "viewer_id": request.user.pk,
        "can_delete": can_delete_content(request.user, post.user_id),
        "can_edit": request.user.is_authenticated and post.user_id == request.user.pk,
        "can_pin": request.user.is_authenticated and request.user.is_staff,
        "replies": [
            {**reply_data(reply), "can_delete": can_delete_content(request.user, reply.author_id)}
            for reply in replies
        ],
    })


@never_cache
@require_GET
def csrf_token(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to post or reply."}, status=401)
    return JsonResponse({"token": get_token(request)})


def read_payload(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def text_field(data, key):
    value = data.get(key)
    return value.strip() if isinstance(value, str) else ""


def create_post(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to post."}, status=401)

    data = read_payload(request)
    title, body = text_field(data, "title"), text_field(data, "body")
    if not title or len(title) > 200 or not body:
        return JsonResponse({"error": "Enter a title and a message."}, status=400)

    tags = data.get("tags", [data["tag"]] if data.get("tag") else [])
    if tags is None:
        tags = []
    if not isinstance(tags, list) or len(tags) > len(Post.Tag.values) or any(
        not isinstance(tag, str) or tag not in Post.Tag.values for tag in tags
    ):
        return JsonResponse({"error": "Choose valid tags."}, status=400)

    post = Post.objects.create(user=request.user, title=title, body=body, tags=list(dict.fromkeys(tags)))
    return JsonResponse({"id": post.pk}, status=201)


@never_cache
@require_POST
@transaction.atomic
def create_reply(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to reply."}, status=401)

    post = Post.objects.select_for_update().filter(pk=post_id).first()
    if post is None:
        return JsonResponse({"error": "Discussion not found."}, status=404)

    data = read_payload(request)
    body = text_field(data, "body")
    if not body:
        return JsonResponse({"error": "Enter a reply."}, status=400)

    parent_id = data.get("parent_id")
    parent = None
    if parent_id is not None:
        if type(parent_id) is not int or not 0 < parent_id <= 2**63 - 1:
            return JsonResponse({"error": "Invalid parent reply."}, status=400)
        parent = post.replies.filter(pk=parent_id).first()
        if parent is None:
            return JsonResponse({"error": "Parent reply not found in this discussion."}, status=404)

    reply = Reply.objects.create(post=post, author=request.user, parent=parent, body=body)
    notify_reply(reply, post, parent)
    return JsonResponse({"id": reply.pk}, status=201)


@never_cache
@require_http_methods(["DELETE"])
@transaction.atomic
def delete_reply(request, post_id, reply_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to delete a reply."}, status=401)

    post = Post.objects.select_for_update().filter(pk=post_id).first()
    reply = post.replies.filter(pk=reply_id).first() if post else None
    if reply is None:
        return JsonResponse({"error": "Reply not found."}, status=404)
    if not can_delete_content(request.user, reply.author_id):
        return JsonResponse({"error": "Only the author or staff can delete this reply."}, status=403)

    post.replies.filter(parent=reply).update(parent_id=reply.parent_id)
    reply.delete()
    return HttpResponse(status=204)


@never_cache
@require_http_methods(["PUT", "DELETE"])
def post_bookmark(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to save discussions."}, status=401)
    if not 0 < post_id <= 2**63 - 1:
        return JsonResponse({"error": "Discussion not found."}, status=404)

    if request.method == "PUT":
        if not Post.objects.filter(pk=post_id).exists():
            return JsonResponse({"error": "Discussion not found."}, status=404)
        Bookmark.objects.bulk_create(
            [Bookmark(user_id=request.user.pk, post_id=post_id)], ignore_conflicts=True,
        )
    else:
        Bookmark.objects.filter(user=request.user, post_id=post_id).delete()
    return JsonResponse({"saved": request.method == "PUT"})


@never_cache
@require_POST
def import_bookmarks(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to save discussions."}, status=401)

    post_ids = read_payload(request).get("post_ids")
    if not isinstance(post_ids, list) or len(post_ids) > 200 or any(
        type(post_id) is not int or not 0 < post_id <= 2**63 - 1 for post_id in post_ids
    ):
        return JsonResponse({"error": "Invalid bookmark list."}, status=400)

    posts = Post.objects.filter(pk__in=post_ids).values_list("pk", flat=True)
    Bookmark.objects.bulk_create(
        [Bookmark(user=request.user, post_id=post_id) for post_id in posts],
        ignore_conflicts=True,
    )
    return JsonResponse({"imported": True})


@never_cache
@require_GET
def notification_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to view notifications."}, status=401)
    try:
        notifications = Notification.objects.filter(recipient=request.user)
        # Resolve the sender's current avatar alongside the notification without
        # fetching image bytes or performing a separate query for each sender.
        rows = notifications.select_related("reply__author", "reply__post").annotate(
            avatar_version=Subquery(ProfilePicture.objects.filter(
                user_id=OuterRef("reply__author_id"),
            ).values("version")[:1]),
        ).order_by("read", "-id")[:50]
        return JsonResponse({
            "notifications": [{
                "id": item.pk,
                "reply_id": item.reply_id,
                "post_id": item.reply.post_id,
                "post_title": item.reply.post.title,
                "author": item.reply.author.get_username(),
                "avatar_version": item.avatar_version,
                "body": item.reply.body[:240],
                "created_at": item.reply.created_at,
                "kind": item.kind,
                "read": item.read,
            } for item in rows],
            "unread_count": notifications.filter(read=False).count(),
        })
    except DatabaseError:
        logging.getLogger(__name__).warning("Forum notification storage unavailable; check database migrations.")
        return JsonResponse({"error": "Notification storage is unavailable.", "code": "notification_store_unavailable"}, status=503)


@never_cache
@require_POST
def read_notification(request, notification_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to continue."}, status=401)
    if not 0 < notification_id <= 2**63 - 1:
        return JsonResponse({"error": "Notification not found."}, status=404)
    updated = Notification.objects.filter(pk=notification_id, recipient=request.user).update(read=True)
    if not updated:
        return JsonResponse({"error": "Notification not found."}, status=404)
    return JsonResponse({"read": True})



@never_cache
@require_http_methods(["PUT"])
@transaction.atomic
def set_vote(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to vote."}, status=401)
    value = read_payload(request).get("value")
    if type(value) is not int or value not in (-1, 0, 1):
        return JsonResponse({"error": "Invalid vote."}, status=400)
    if not 0 < post_id <= 2**63 - 1:
        return JsonResponse({"error": "Discussion not found."}, status=404)

    # Match the lock used by reply creation/deletion. Serialize mutations within
    # a discussion; the database constraint also prevents duplicate votes.
    post = Post.objects.select_for_update().filter(pk=post_id).first()
    if post is None:
        return JsonResponse({"error": "Discussion not found."}, status=404)
    model, target, owner_id = PostVote, {"post": post}, post.user_id

    if owner_id == request.user.pk:
        return JsonResponse({"error": "You cannot vote on your own content."}, status=403)

    if value == 0:
        model.objects.filter(user=request.user, **target).delete()
    else:
        model.objects.update_or_create(user=request.user, **target, defaults={"value": value})
    score = model.objects.filter(**target).aggregate(total=Sum("value", default=0))["total"]
    return JsonResponse({"vote_score": score, "viewer_vote": value})


@never_cache
@require_http_methods(["PUT"])
def set_pin(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to continue."}, status=401)
    if not request.user.is_staff:
        return JsonResponse({"error": "Only staff can pin posts."}, status=403)
    pinned = read_payload(request).get("pinned")
    if type(pinned) is not bool:
        return JsonResponse({"error": "Invalid pin state."}, status=400)
    if not 0 < post_id <= 2**63 - 1:
        return JsonResponse({"error": "Discussion not found."}, status=404)
    if not Post.objects.filter(pk=post_id).update(is_pinned=pinned):
        return JsonResponse({"error": "Discussion not found."}, status=404)
    return JsonResponse({"is_pinned": pinned})


@never_cache
@require_http_methods(["PUT"])
def edit_post(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to continue."}, status=401)
    if not 0 < post_id <= 2**63 - 1:
        return JsonResponse({"error": "Discussion not found."}, status=404)
    data = read_payload(request)
    title, body = text_field(data, "title"), text_field(data, "body")
    if not title or len(title) > 200 or not body:
        return JsonResponse({"error": "Enter a title and a message."}, status=400)
    # Update only the content; preserve author, tags, pin, votes and replies.
    if not Post.objects.filter(pk=post_id, user=request.user).update(title=title, body=body):
        if Post.objects.filter(pk=post_id).exists():
            return JsonResponse({"error": "Only the author can edit this post."}, status=403)
        return JsonResponse({"error": "Discussion not found."}, status=404)
    return JsonResponse({"id": post_id})
