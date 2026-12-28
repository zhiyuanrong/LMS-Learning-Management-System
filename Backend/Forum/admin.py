from django.contrib import admin

from .models import Post, Reply

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "is_pinned", "created_at")
    list_filter = ("is_pinned",)
    search_fields = ("title", "body", "user__username")
    list_editable = ("is_pinned",)


admin.site.register(Reply)
