from django.urls import re_path

from . import views

urlpatterns = [
    # Веб-страницы
    re_path(r"^articles/?$", views.article_list, name="article_list"),
    re_path(r"^articles/create/?$", views.article_create, name="article_create"),
    re_path(
        r"^articles/(?P<id>\d+)/edit/?$",
        views.article_edit,
        name="article_edit",
    ),
    # JSON API
    re_path(r"^api/articles/?$", views.api_article_list, name="api_article_list"),
    re_path(
        r"^api/articles/(?P<id>\d+)/?$",
        views.api_article_detail,
        name="api_article_detail",
    ),
]
