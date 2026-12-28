from django.urls import path

from . import views

urlpatterns = [
    path("forum/notifications/", views.notification_list, name="forum-notifications"),
    path("forum/notifications/<int:notification_id>/read/", views.read_notification, name="forum-notification-read"),
    path("forum/bookmarks/import/", views.import_bookmarks, name="forum-import-bookmarks"),
    path("forum/posts/<int:post_id>/bookmark/", views.post_bookmark, name="forum-post-bookmark"),
    path("forum/posts/<int:post_id>/vote/", views.set_vote, name="forum-post-vote"),
    path("forum/posts/<int:post_id>/pin/", views.set_pin, name="forum-post-pin"),
    path("forum/posts/<int:post_id>/edit/", views.edit_post, name="forum-post-edit"),
    path("forum/csrf/", views.csrf_token, name="forum-csrf"),
    path("forum/posts/<int:post_id>/replies/<int:reply_id>/", views.delete_reply, name="forum-delete-reply"),
    path("forum/posts/<int:post_id>/replies/", views.create_reply, name="forum-create-reply"),
    path("forum/posts/", views.post_list, name="forum-posts"),
    path("forum/posts/<int:post_id>/", views.post_detail, name="forum-post-detail"),
]
