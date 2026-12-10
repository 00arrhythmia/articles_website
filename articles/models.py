from django.db import models


class Article(models.Model):
    title = models.CharField("Заголовок", max_length=200)
    content = models.TextField("Текст статьи")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Статья"
        verbose_name_plural = "Статьи"

    def __str__(self):
        return self.title
