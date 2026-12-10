from django.contrib import admin

from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "created_at", "updated_at")
    list_display_links = ("id", "title")
    search_fields = ("title", "content")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)
