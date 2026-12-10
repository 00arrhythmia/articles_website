import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt

from .forms import ArticleForm
from .models import Article

def article_list(request):
    articles = Article.objects.order_by("-created_at")
    return render(request, "articles/article_list.html", {"articles": articles})


def article_create(request):
    form = ArticleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("/articles")
    return render(
        request,
        "articles/article_form.html",
        {"form": form, "page_title": "Написать статью", "button_text": "Опубликовать"},
    )


def article_edit(request, id):
    article = get_object_or_404(Article, pk=id)
    form = ArticleForm(request.POST or None, instance=article)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("/articles")
    return render(
        request,
        "articles/article_form.html",
        {
            "form": form,
            "page_title": "Редактировать статью",
            "button_text": "Сохранить",
            "article": article,
        },
    )


# JSON API
def _serialize(article):
    return {
        "id": article.id,
        "title": article.title,
        "content": article.content,
        "created_at": article.created_at.isoformat(),
        "updated_at": article.updated_at.isoformat(),
    }


def _load_json(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, JsonResponse({"error": "Некорректный JSON"}, status=400)
    if not isinstance(data, dict):
        return None, JsonResponse({"error": "Ожидается JSON-объект"}, status=400)
    return data, None


def _validate(data, partial):
    errors = {}
    if "title" in data or not partial:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            errors["title"] = "Заголовок обязателен и не может быть пустым."
        elif len(title) > 200:
            errors["title"] = "Заголовок не должен превышать 200 символов."
    if "content" in data or not partial:
        content = data.get("content")
        if not isinstance(content, str) or not content.strip():
            errors["content"] = "Текст статьи обязателен и не может быть пустым."
    return errors


@csrf_exempt
def api_article_list(request):
    if request.method == "GET":
        articles = Article.objects.order_by("-created_at")
        return JsonResponse([_serialize(a) for a in articles], safe=False)

    if request.method == "POST":
        data, error = _load_json(request)
        if error:
            return error
        errors = _validate(data, partial=False)
        if errors:
            return JsonResponse({"errors": errors}, status=400)
        article = Article.objects.create(
            title=data["title"].strip(),
            content=data["content"].strip(),
        )
        return JsonResponse(_serialize(article), status=201)

    return JsonResponse({"error": "Метод не поддерживается"}, status=405)


@csrf_exempt
def api_article_detail(request, id):
    article = Article.objects.filter(pk=id).first()
    if article is None:
        return JsonResponse({"error": "Статья не найдена"}, status=404)

    if request.method == "GET":
        return JsonResponse(_serialize(article))

    if request.method in ("PUT", "PATCH"):
        data, error = _load_json(request)
        if error:
            return error
        errors = _validate(data, partial=(request.method == "PATCH"))
        if errors:
            return JsonResponse({"errors": errors}, status=400)
        if "title" in data:
            article.title = data["title"].strip()
        if "content" in data:
            article.content = data["content"].strip()
        article.save()
        return JsonResponse(_serialize(article))

    return JsonResponse({"error": "Метод не поддерживается"}, status=405)
