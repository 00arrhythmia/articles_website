import json

from django.test import TestCase

from .models import Article

# Тесты /articles, /articles/create, /articles/<id>/edit
class WebPagesTests(TestCase):
    def setUp(self):
        self.article = Article.objects.create(
            title="Первая статья",
            content="Содержимое первой статьи.",
        )

    def test_home_redirects_to_articles(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/articles")

    def test_article_list_page(self):
        response = self.client.get("/articles")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Первая статья")
        self.assertContains(response, "Редактировать")

    def test_article_list_works_with_and_without_slash(self):
        self.assertEqual(self.client.get("/articles").status_code, 200)
        self.assertEqual(self.client.get("/articles/").status_code, 200)

    def test_article_list_sorted_newest_first(self):
        Article.objects.create(title="Вторая статья", content="Текст второй статьи.")
        response = self.client.get("/articles")
        titles = list(response.context["articles"].values_list("title", flat=True))
        self.assertEqual(titles, ["Вторая статья", "Первая статья"])

    def test_article_list_shows_publication_date(self):
        response = self.client.get("/articles")
        self.assertContains(response, "Опубликовано")

    def test_article_create_page(self):
        response = self.client.get("/articles/create")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Заголовок")

    def test_article_create_post(self):
        response = self.client.post(
            "/articles/create",
            {"title": "Новая статья", "content": "Текст новой статьи."},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/articles")
        self.assertTrue(Article.objects.filter(title="Новая статья").exists())

    def test_article_create_post_invalid(self):
        response = self.client.post("/articles/create", {"title": "", "content": ""})
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.assertEqual(Article.objects.count(), 1)

    def test_article_edit_page(self):
        response = self.client.get(f"/articles/{self.article.id}/edit")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Первая статья")

    def test_article_edit_post(self):
        response = self.client.post(
            f"/articles/{self.article.id}/edit",
            {"title": "Обновлённая статья", "content": "Обновлённое содержимое."},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/articles")
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, "Обновлённая статья")
        self.assertEqual(self.article.content, "Обновлённое содержимое.")

    def test_article_edit_post_invalid(self):
        response = self.client.post(
            f"/articles/{self.article.id}/edit",
            {"title": "", "content": "Текст на месте."},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, "Первая статья")

    def test_article_edit_not_found(self):
        response = self.client.get("/articles/999/edit")
        self.assertEqual(response.status_code, 404)

# Тесты JSON API: GET, POST, PUT, PATCH, ошибки 400 и 404."""
class ApiTests(TestCase):
    def setUp(self):
        self.article = Article.objects.create(
            title="API статья",
            content="Текст статьи для API.",
        )

    def test_api_list_get(self):
        response = self.client.get("/api/articles")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["title"], "API статья")
        self.assertEqual(data[0]["content"], "Текст статьи для API.")

    def test_api_list_get_empty(self):
        Article.objects.all().delete()
        response = self.client.get("/api/articles")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_api_create_post(self):
        response = self.client.post(
            "/api/articles",
            data=json.dumps({"title": "Созданная статья", "content": "Новый текст."}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["title"], "Созданная статья")
        self.assertTrue(Article.objects.filter(title="Созданная статья").exists())

    def test_api_create_post_invalid(self):
        response = self.client.post(
            "/api/articles",
            data=json.dumps({"title": "", "content": ""}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("title", response.json()["errors"])
        self.assertIn("content", response.json()["errors"])

    def test_api_create_post_invalid_json(self):
        response = self.client.post(
            "/api/articles",
            data="это не json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_api_detail_get(self):
        response = self.client.get(f"/api/articles/{self.article.id}")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["id"], self.article.id)
        self.assertEqual(data["title"], "API статья")

    def test_api_detail_get_not_found(self):
        response = self.client.get("/api/articles/999")
        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.json())

    def test_api_update_put(self):
        response = self.client.put(
            f"/api/articles/{self.article.id}",
            data=json.dumps({"title": "PUT заголовок", "content": "PUT текст."}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["title"], "PUT заголовок")
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, "PUT заголовок")
        self.assertEqual(self.article.content, "PUT текст.")

    def test_api_update_patch(self):
        response = self.client.patch(
            f"/api/articles/{self.article.id}",
            data=json.dumps({"title": "PATCH заголовок"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, "PATCH заголовок")
        self.assertEqual(self.article.content, "Текст статьи для API.")

    def test_api_update_invalid(self):
        response = self.client.put(
            f"/api/articles/{self.article.id}",
            data=json.dumps({"title": "", "content": ""}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("title", response.json()["errors"])

    def test_api_update_not_found(self):
        response = self.client.put(
            "/api/articles/999",
            data=json.dumps({"title": "x", "content": "y"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)

    def test_api_routes_work_with_and_without_slash(self):
        self.assertEqual(self.client.get("/api/articles/").status_code, 200)
        self.assertEqual(
            self.client.get(f"/api/articles/{self.article.id}/").status_code, 200
        )
