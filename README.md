# ArticleHub — мини-сервис публикаций

**ArticleHub** — cервис на Django для отображения, создания и редактирования
публикаций (статей). Чистый адаптивный интерфейс на Bootstrap 5 и полноценное JSON API
на стандартном `JsonResponse` — без сторонних зависимостей.

## Возможности

- 📄 **Список статей** (`/articles`) — карточки с заголовком, анонсом, датой публикации
  и кнопкой «Редактировать» (сортировка от новых к старым).
- ✍️ **Создание статьи** (`/articles/create`) — форма с валидацией, после сохранения —
  редирект на список.
- ✏️ **Редактирование статьи** (`/articles/<id>/edit`) — форма редактирования, после
  сохранения — редирект на список.
- 🔌 **JSON API** — получение, создание и редактирование статей через HTTP
  (`GET`, `POST`, `PUT`, `PATCH`) с корректными статусами `200`, `201`, `400`, `404`.
- 🌱 **Тестовые данные** — идемпотентная management-команда `seed_articles`.
- ✅ **Тесты** — набор юнит-тестов для всех веб-маршрутов и API-эндпоинтов.

Маршруты работают **и со слэшем, и без него** (`/articles` и `/articles/`),
главная страница `/` перенаправляет на `/articles`.

## Стек

- Python 3.10+
- Django 6.1
- Bootstrap 5 (CDN)
- SQLite (по умолчанию)

## Структура проекта

```
.
├── articlehub/                  # Конфигурация проекта
│   ├── __init__.py
│   ├── settings.py              # Настройки (в т.ч. APPEND_SLASH = False)
│   ├── urls.py                  # Корневые маршруты: /, /admin/
│   ├── asgi.py
│   └── wsgi.py
├── articles/                    # Приложение «Статьи»
│   ├── management/
│   │   └── commands/
│   │       └── seed_articles.py # Команда тестовых данных (идемпотентная)
│   ├── migrations/
│   │   └── 0001_initial.py
│   ├── admin.py                 # Удобное отображение Article в админке
│   ├── forms.py                 # Форма создания/редактирования
│   ├── models.py                # Модель Article
│   ├── tests.py                 # Юнит-тесты веб-страниц и API
│   ├── urls.py                  # Веб-маршруты и API
│   └── views.py                 # Представления (веб + JSON API)
├── templates/                   # Шаблоны (Bootstrap 5)
│   ├── base.html                # Базовый layout, шапка с навигацией
│   └── articles/
│       ├── article_list.html    # Список статей
│       └── article_form.html    # Форма создания/редактирования
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Быстрый запуск

```bash
# 1. Клонируйте репозиторий и перейдите в каталог
git clone https://github.com/<ваш-логин>/articlehub.git
cd articlehub

# 2. Создайте и активируйте виртуальное окружение
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Установите зависимости
pip install -r requirements.txt

# 4. Примените миграции
python manage.py migrate

# 5. Заполните базу тестовыми статьями (можно пропустить)
python manage.py seed_articles

# 6. Запустите сервер
python manage.py runserver
```

Сервис будет доступен по адресу <http://127.0.0.1:8000/articles>.
Админ-панель — <http://127.0.0.1:8000/admin/> (создайте суперпользователя командой
`python manage.py createsuperuser`).

> `seed_articles` идемпотентна: повторный запуск не создаёт дублей.

## Тесты

```bash
python manage.py test
```

Тесты проверяют все три веб-маршрута (список, создание, редактирование), редирект с
главной страницы, сортировку, валидацию форм, а также все методы API
(`GET`, `POST`, `PUT`, `PATCH`) и ошибки `400`/`404`.

## API

| Метод  | URL                  | Описание                       | Успех |
|--------|----------------------|--------------------------------|-------|
| GET    | `/api/articles`      | Список всех статей             | 200   |
| POST   | `/api/articles`      | Создание статьи                | 201   |
| GET    | `/api/articles/<id>` | Получение одной статьи         | 200   |
| PUT    | `/api/articles/<id>` | Полное обновление статьи       | 200   |
| PATCH  | `/api/articles/<id>` | Частичное обновление статьи    | 200   |

Ошибки: `400` — невалидные данные (или некорректный JSON), `404` — статья не найдена.
Формат тела ошибки: `{"error": "..."}` или `{"errors": {"title": ["..."]}}`.

### Примеры запросов (curl)

**Получить список статей**

```bash
curl http://127.0.0.1:8000/api/articles
```

**Создать статью**

```bash
curl -X POST http://127.0.0.1:8000/api/articles \
  -H "Content-Type: application/json" \
  -d '{"title": "Моя новая статья", "content": "Текст статьи..."}'
```

Ответ — `201 Created` и созданный объект:

```json
{"id": 5, "title": "Моя новая статья", "content": "Текст статьи...", "created_at": "...", "updated_at": "..."}
```

**Получить одну статью**

```bash
curl http://127.0.0.1:8000/api/articles/1
```

**Обновить статью (PUT — оба поля обязательны)**

```bash
curl -X PUT http://127.0.0.1:8000/api/articles/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Обновлённый заголовок", "content": "Обновлённый текст..."}'
```

**Частично обновить статью (PATCH — только переданные поля)**

```bash
curl -X PATCH http://127.0.0.1:8000/api/articles/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Новый заголовок"}'
```

**Пример ошибки валидации (`400`)**

```bash
curl -i -X POST http://127.0.0.1:8000/api/articles \
  -H "Content-Type: application/json" \
  -d '{"title": "", "content": ""}'
```

```json
{"errors": {"title": ["Заголовок обязателен и не может быть пустым."], "content": ["Текст статьи обязателен и не может быть пустым."]}}
```

**Пример ошибки `404`**

```bash
curl -i http://127.0.0.1:8000/api/articles/999
```

```json
{"error": "Статья не найдена"}
```
