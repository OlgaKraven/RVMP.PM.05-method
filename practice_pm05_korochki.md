# Производственная практика

## Тема

Проектирование и разработка информационных систем.

База практики — учебный проект **«Корочки.есть»**: трёхуровневое веб-приложение для приёма и обработки заявок пользователей. Реализован полный цикл: реляционная БД, серверная часть на Flask, REST API, клиентские страницы на HTML/JS.

Технологический стек:

| Уровень | Технология |
|---------|------------|
| Клиент | HTML5, CSS3, JavaScript (Fetch API) |
| Сервер | Python 3.10+, Flask, Flask-CORS |
| Драйвер БД | PyMySQL |
| СУБД | MySQL 8 / MariaDB 10 |
| Администрирование БД | phpMyAdmin |
| VCS | Git |

Индивидуальная часть задания — на странице [Варианты индивидуальных заданий](variants.md).

---

## Цель

Освоить полный цикл разработки информационной системы: от анализа предметной области и проектирования реляционной модели до сборки рабочего веб-приложения с REST API, контролем версий и тестированием по сценариям.

---

## Задачи

1. Проанализировать предметную область назначенного варианта.
2. Спроектировать модель данных и построить ER-диаграмму.
3. Развернуть СУБД, импортировать схему БД и наполнить справочники.
4. Запустить серверное приложение и проверить подключение к БД.
5. Проверить штатные сценарии: регистрация, аутентификация, CRUD заявок.
6. Реализовать индивидуальную доработку по техническому заданию варианта.
7. Провести тестирование по контрольным сценариям.
8. Зафиксировать результаты в Git-репозитории.

---

## Планируемый результат

Работоспособное веб-приложение, обеспечивающее:

- регистрацию и аутентификацию пользователей с хешированием паролей;
- разграничение доступа по ролям через `role_id`;
- CRUD-операции с заявками от лица пользователя;
- административный интерфейс с правом изменения статусов;
- сохранность данных в MySQL с целостностью через внешние ключи;
- реализованную доработку из ТЗ варианта;
- историю разработки в Git с публикацией на удалённый репозиторий.

---

## Теоретическая часть

### 1. Информационная система

Информационная система — программно-аппаратный комплекс для сбора, хранения, обработки и предоставления данных, обслуживающий бизнес-процессы конкретной предметной области.

Логическая структура:

| Слой | Реализация в проекте |
|------|----------------------|
| Хранение данных | Таблицы MySQL, ограничения целостности |
| Бизнес-логика | Flask-обработчики, валидация, SQL-запросы |
| Представление | HTML-шаблоны, JS-скрипты, fetch к REST API |
| Пользователи | Учётные записи, роли, права доступа |

Привязка к предметной области определяет терминологию и набор бизнес-правил, но не архитектуру.

### 2. Жизненный цикл разработки

```mermaid
flowchart LR
  A[Анализ ПрО] --> B[Проектирование БД]
  B --> C[Разработка backend]
  C --> D[Разработка frontend]
  D --> E[Интеграция и тестирование]
  E --> F[Документирование, Git]
```

В учебном проекте применяется упрощённая каскадная модель: каждая фаза завершается артефактом (ER-диаграмма, SQL-дамп, рабочий API, контрольные тесты).

### 3. Предметная область

Предметная область — формализованное описание участников, объектов, процессов и ограничений вне привязки к технической реализации. Базовая область проекта — приём заявок на услуги. В вариантах меняется терминология и набор обязательных полей; общая структура (пользователь → заявка → статус) сохраняется.

### 4. Роли пользователей

| Роль (`role_id`) | Доступные операции | Защищённые маршруты |
|---|---|---|
| `guest` | GET `/login`, GET `/register`, POST `/api/register`, POST `/api/login` | — |
| `user` | POST `/api/applications`, GET `/api/applications/my`, POST `/api/reviews` | Свои записи в `applications` |
| `admin` | GET `/api/admin/applications`, PATCH `/api/admin/applications/<id>/status` | Все записи без фильтра по `user_id` |

Разграничение доступа реализовано проверкой `role_id` на серверной стороне перед выполнением SQL-запроса.

### 5. Трёхуровневая архитектура

```mermaid
flowchart TB
  Client[Браузер: HTML + JS]
  Server[Flask app]
  DB[(MySQL)]
  Client -->|HTTP/JSON| Server
  Server -->|SQL через PyMySQL| DB
```

Преимущества разделения:

- независимая замена клиента (web → mobile) при сохранении API;
- независимое масштабирование уровней;
- изоляция бизнес-логики от хранилища данных.

### 6. Модель данных

| Таблица | Назначение | Ключевые поля |
|---------|------------|---------------|
| `roles` | Справочник ролей | `id`, `name` |
| `users` | Учётные записи | `id`, `login UNIQUE`, `password_hash`, `email UNIQUE`, `role_id FK` |
| `payment_methods` | Способы оплаты | `id`, `name` |
| `application_statuses` | Статусы заявок | `id`, `name` |
| `applications` | Заявки пользователей | `id`, `user_id FK`, `course_name`, `start_date`, `payment_method_id FK`, `status_id FK` |
| `reviews` | Отзывы | `id`, `user_id FK`, `text`, `created_at` |

### 7. ER-моделирование

ER-диаграмма фиксирует сущности, атрибуты и связи. Используется нотация Чена или Crow's Foot. Связи в проекте — «один ко многим» через внешние ключи.

```mermaid
erDiagram
  ROLES ||--o{ USERS : role_id
  USERS ||--o{ APPLICATIONS : user_id
  PAYMENT_METHODS ||--o{ APPLICATIONS : payment_method_id
  APPLICATION_STATUSES ||--o{ APPLICATIONS : status_id
  USERS ||--o{ REVIEWS : user_id
```

### 8. Нормализация

| Форма | Требование | В проекте |
|-------|------------|-----------|
| 1НФ | Атомарные значения | Все скалярные поля |
| 2НФ | Полная зависимость от PK | Суррогатные `id INT AUTO_INCREMENT` |
| 3НФ | Отсутствие транзитивных зависимостей | Справочники `application_statuses`, `payment_methods` |

Хранение названия статуса строкой в `applications` нарушает 3НФ; правильное решение — `status_id` + JOIN со справочником.

### 9. SQL: DDL и DML

DDL (структура):

```sql
CREATE TABLE applications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  course_name VARCHAR(200) NOT NULL,
  start_date DATE NOT NULL,
  payment_method_id INT NOT NULL,
  status_id INT NOT NULL DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (payment_method_id) REFERENCES payment_methods(id),
  FOREIGN KEY (status_id) REFERENCES application_statuses(id)
) ENGINE=InnoDB;
```

DML (выборка с JOIN):

```sql
SELECT a.id, u.login, a.course_name, a.start_date,
       pm.name AS payment, s.name AS status
FROM applications a
JOIN users u ON u.id = a.user_id
JOIN payment_methods pm ON pm.id = a.payment_method_id
JOIN application_statuses s ON s.id = a.status_id
ORDER BY a.created_at DESC;
```

### 10. HTTP и REST

| Метод | Семантика | Идемпотентность |
|-------|-----------|-----------------|
| GET | Получение ресурса | да |
| POST | Создание ресурса | нет |
| PATCH | Частичное изменение | условно |
| DELETE | Удаление | да |

Формат обмена — `application/json`. Коды ответа: 2xx — успех, 4xx — ошибка клиента (валидация, авторизация), 5xx — ошибка сервера.

Пример POST `/api/register`:

```json
{
  "login": "student01",
  "password": "Pa$$w0rd!",
  "full_name": "Иванов Иван Иванович",
  "phone": "8(999)123-45-67",
  "email": "ivanov@example.com"
}
```

Ответ:

```json
{ "success": true, "user_id": 12 }
```

### 11. Flask: маршрутизация и обработка запросов

Основные элементы серверной части:

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.post("/api/register")
def register():
    data = request.get_json()
    if not is_valid_login(data.get("login")):
        return jsonify(error="invalid login"), 400
    # ... INSERT в users
    return jsonify(success=True, user_id=new_id)
```

Цепочка обработки: маршрут → парсинг JSON → валидация → SQL через PyMySQL → формирование JSON-ответа.

### 12. PyMySQL и работа с БД

```python
import pymysql

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "database": "korochki",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}

def fetch_user(login: str):
    with pymysql.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, password_hash, role_id FROM users WHERE login = %s", (login,))
            return cur.fetchone()
```

Параметризованные запросы (`%s` + кортеж аргументов) обязательны: они защищают от SQL-инъекций. После DML-операций — `conn.commit()`.

### 13. Безопасность

Серверные правила:

- хеширование паролей (`werkzeug.security.generate_password_hash`, `check_password_hash`);
- параметризованные SQL-запросы;
- валидация на серверной стороне независимо от клиентской;
- ограничение прав по `role_id` перед SQL-операцией.

Регулярные выражения для проверки входных данных:

| Поле | Регулярное выражение |
|------|----------------------|
| Логин | `^[A-Za-z0-9]{6,}$` |
| ФИО | `^[А-Яа-яЁё\s\-]+$` |
| Телефон | `^8\(\d{3}\)\d{3}-\d{2}-\d{2}$` |
| Email | `^[^@\s]+@[^@\s]+\.[^@\s]+$` |

### 14. Клиентская часть

Страницы используют Fetch API для асинхронных вызовов REST:

```javascript
async function login(login, password) {
  const res = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ login, password }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
```

Состояние сессии (id пользователя, роль) хранится в `sessionStorage`. Маршрутизация после входа определяется значением `role_id` в ответе сервера.

### 15. Жизненный цикл заявки

```mermaid
stateDiagram-v2
  [*] --> Новая: POST /api/applications
  Новая --> Идёт_обучение: PATCH admin
  Идёт_обучение --> Обучение_завершено: PATCH admin
```

Переходы между статусами выполняются только администратором. Прямой переход из `Новая` в `Обучение_завершено` запрещён.

### 16. Тестирование

| Тип | Что проверяется | Инструмент |
|-----|-----------------|------------|
| Функциональное | Соответствие сценариям ТЗ | Браузер + phpMyAdmin |
| API | Корректность ответов REST | Postman / `curl` |
| Целостность БД | Состояние таблиц после операции | SQL-запросы |
| Валидация | Реакция на некорректный ввод | Тестовые наборы данных |

Каждый прогон фиксируется по схеме «действие → ожидание → факт».

### 17. Контроль версий

```bash
git init
git add .
git commit -m "init: project structure"
git remote add origin <url>
git push -u origin main
```

Рекомендуемая конвенция сообщений (Conventional Commits): `feat`, `fix`, `docs`, `refactor`. Это упрощает чтение истории и автоматическую генерацию changelog.

### 18. Документирование

Технический отчёт включает: модель данных, ER-диаграмму, описание REST API (таблица «метод — URL — параметры — ответ»), описание индивидуальной доработки, протоколы тестирования.

---

## Практическая часть

### 1. Окружение разработки

| Компонент | Требование |
|-----------|------------|
| Python | 3.10+ |
| pip | поставляется с Python |
| MySQL / MariaDB | 8.x / 10.x |
| phpMyAdmin | актуальная сборка XAMPP / OpenServer |
| Редактор | VS Code, PyCharm |
| Git | 2.x |
| Браузер | Chrome или Firefox актуальной версии |

Команды проверки:

```bash
python --version
pip --version
mysql --version
git --version
```

---

### 2. Структура проекта

```bash
cd korochki-m1
ls
```

В Windows — `dir`. Ожидаемая структура:

```text
korochki-m1/
├── backend/
│   └── app.py
├── db/
│   └── korochki.sql
└── frontend/
    ├── login.html
    ├── register.html
    ├── applications.html
    ├── create_application.html
    ├── admin.html
    └── styles.css
```

Контроль: каталоги `backend/`, `db/`, `frontend/` присутствуют, дамп БД доступен для чтения.

---

### 3. Анализ предметной области

Сформировать таблицу сущностей в терминах варианта:

| Сущность | Атрибуты | Операции |
|----------|----------|----------|
| Пользователь | login, password_hash, full_name, phone, email, role_id | POST `/api/register`, POST `/api/login` |
| Заявка | id, user_id, наименование услуги, дата, payment_method_id, status_id | POST `/api/applications`, GET `/api/applications/my` |
| Администратор | учётная запись с role_id = admin | GET `/api/admin/applications`, PATCH статуса |
| Отзыв | id, user_id, text, created_at | INSERT в `reviews` |

Перечень пользовательских сценариев:

1. Регистрация гостя — INSERT в `users`, ответ 200.
2. Аутентификация — проверка `password_hash`, возврат `role_id`.
3. Создание заявки — INSERT в `applications` со `status_id = 1`.
4. Получение списка заявок пользователя — SELECT по `user_id`.
5. Изменение статуса администратором — UPDATE `status_id`.

Контроль: таблица и сценарии включены в отчёт с терминологией варианта.

---

### 4. Проектирование ER-диаграммы

Инструменты: phpMyAdmin Designer, MySQL Workbench (`Database → Reverse Engineer`), dbdiagram.io, draw.io.

Состав диаграммы:

- 6 сущностей базового проекта;
- внешние ключи между ними;
- сущности, добавленные индивидуальной доработкой варианта.

Контроль: диаграмма экспортирована в PNG/SVG и приложена к отчёту.

---

### 5. Импорт базы данных

```sql
USE korochki;
SHOW TABLES;
SELECT id, login, role_id FROM users;
```

Порядок развёртывания:

1. Запуск службы MySQL: XAMPP Control Panel → **Start** напротив MySQL.
2. phpMyAdmin: `http://localhost/phpmyadmin`.
3. **Импорт** → выбрать `db/korochki.sql` → **Вперёд**.

Тестовые учётные записи из дампа:

| Логин | Пароль | role_id |
|-------|--------|---------|
| Admin | KorokNET | admin |
| testuser | qazqaz123 | user |

Контроль: база `korochki` существует, выводятся 6 таблиц, тестовые учётные записи присутствуют.

---

### 6. Запуск серверной части

Установка зависимостей:

```bash
pip install flask flask-cors pymysql werkzeug
```

В `backend/app.py` — параметры подключения:

```python
DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "database": "korochki",
    "charset": "utf8mb4",
}
```

Запуск:

```bash
python backend/app.py
```

Открыть: `http://127.0.0.1:5000/login`.

Контроль: страница входа отдаётся; в stdout процесса отсутствуют исключения PyMySQL.

---

### 7. Регистрация пользователя

Тестовый сценарий:

1. Открыть `http://127.0.0.1:5000/register`.
2. Заполнить форму:
   - login: `student01`;
   - password: не короче 8 символов;
   - phone: формат `8(XXX)XXX-XX-XX`;
   - email: валидный.
3. Отправить форму.
4. Проверка INSERT:

```sql
SELECT id, login, full_name, role_id
FROM users
ORDER BY id DESC
LIMIT 1;
```

5. Повторная отправка с тем же логином — ожидается ответ 4xx (нарушение `UNIQUE`).

Контроль: новая запись в `users`; повторная регистрация отклонена.

---

### 8. Аутентификация

| Логин | Пароль | Ожидаемый редирект | HTTP |
|-------|--------|---------------------|------|
| testuser | qazqaz123 | `/applications` | 200 |
| Admin | KorokNET | `/admin` | 200 |
| Admin | qwerty | сообщение об ошибке | 401 |

Маршрутизация после входа определяется значением `role_id`, возвращённым сервером.

Контроль: переходы и коды ответа соответствуют таблице.

---

### 9. Создание заявки

1. Войти как `testuser`.
2. Открыть форму создания заявки.
3. Заполнить поля: наименование, дата начала, способ оплаты.
4. Отправить POST на `/api/applications`.
5. Проверить INSERT:

```sql
SELECT a.id, u.login, a.course_name, a.start_date,
       s.name AS status
FROM applications a
JOIN users u ON u.id = a.user_id
JOIN application_statuses s ON s.id = a.status_id
ORDER BY a.id DESC
LIMIT 1;
```

Контроль: `status_id` соответствует значению `Новая`; `user_id` совпадает с текущим пользователем.

---

### 10. Список заявок пользователя

1. Создать 2–3 заявки от `testuser`.
2. GET `/applications` (страница).
3. Сверить вывод с SQL:

```sql
SELECT id, course_name, start_date, status_id
FROM applications
WHERE user_id = (SELECT id FROM users WHERE login = 'testuser')
ORDER BY id DESC;
```

Контроль: на странице отображаются только записи текущего пользователя; количество и порядок совпадают с результатом SQL.

---

### 11. Административный интерфейс

1. Войти как `Admin`.
2. Открыть `/admin` — выводится полный список заявок без фильтра по `user_id`.
3. PATCH `/api/admin/applications/<id>/status` для двух заявок:
   - первая → `Идёт обучение`;
   - вторая → `Обучение завершено`.
4. Проверить UPDATE:

```sql
SELECT id, user_id, status_id FROM applications;
```

Контроль: значения `status_id` обновлены; данные сохраняются после перезагрузки страницы.

---

### 12. Индивидуальная доработка

Задание варианта — см. страницу [Варианты индивидуальных заданий](variants.md).

Порядок реализации:

1. Спроектировать изменения схемы БД (новые таблицы, поля, ограничения, индексы).
2. Применить миграцию через phpMyAdmin или SQL-файл (`CREATE TABLE`, `ALTER TABLE`).
3. Доработать `app.py`: новые маршруты или модификация существующих, параметризованные запросы, валидация.
4. Обновить HTML-формы и `fetch`-вызовы на клиентской стороне.
5. Воспроизвести сценарий конечного пользователя; зафиксировать результат скриншотами и SQL-выборкой.

Пример миграции (вариант 1, справочник курсов):

```sql
CREATE TABLE courses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(200) NOT NULL UNIQUE,
  hours INT NOT NULL,
  price DECIMAL(8, 2) NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB;

ALTER TABLE applications
  ADD COLUMN course_id INT NULL,
  ADD CONSTRAINT fk_applications_course
    FOREIGN KEY (course_id) REFERENCES courses(id);
```

Контроль: сценарий доработки воспроизводится без ошибок; в отчёте — обоснование изменений (приведение к 3НФ, контроль целостности, бизнес-правило).

---

### 13. Контрольное тестирование

| Сценарий | Ожидаемый результат | Факт |
|----------|---------------------|------|
| POST `/api/register` с валидными данными | INSERT в `users`, HTTP 200 |   |
| POST `/api/register` с login < 6 символов | HTTP 4xx, валидация |   |
| POST `/api/login` с верным паролем | Сессия установлена, HTTP 200 |   |
| POST `/api/login` с неверным паролем | HTTP 401 |   |
| POST `/api/applications` | INSERT в `applications`, `status_id=1` |   |
| GET `/api/applications/my` | Только заявки текущего `user_id` |   |
| GET `/admin` под `role_id=admin` | Полный список заявок |   |
| PATCH `/api/admin/applications/<id>/status` | UPDATE `status_id` в БД |   |
| Сценарий доработки по варианту | Соответствует ТЗ варианта |   |

Контроль: все строки заполнены, расхождения с ожиданием задокументированы в отчёте.

---

### 14. Контроль версий

Инициализация и фиксация начального состояния:

```bash
git init
git add .
git commit -m "init: структура проекта ПМ.05"
```

Основные точки фиксации:

```bash
git commit -m "feat: импорт БД, конфигурация backend"
git commit -m "feat: проверка маршрутов регистрации и аутентификации"
git commit -m "feat(variant-N): <описание индивидуальной доработки>"
```

Публикация в удалённый репозиторий:

```bash
git remote add origin <URL>
git branch -M main
git push -u origin main
```

Контроль: история коммитов содержит минимум 4 точки фиксации; репозиторий доступен по ссылке.

---

## Индивидуальное задание

Реализовать информационную систему по техническому заданию варианта (см. [Варианты индивидуальных заданий](variants.md)) на базе проекта «Корочки.есть».

Система обеспечивает:

- хранение данных в MySQL (таблицы пользователей, ролей, способов оплаты, статусов, заявок, отзывов + сущности доработки);
- регистрацию и аутентификацию с хешированием паролей;
- CRUD-операции с заявками от лица пользователя;
- административный интерфейс с правом изменения статусов;
- индивидуальную доработку из ТЗ варианта;
- терминологию предметной области в отчёте.

Состав сдаваемых материалов:

- ссылка на удалённый Git-репозиторий;
- актуальный SQL-дамп схемы (`korochki.sql`);
- исходный код backend и frontend;
- ER-диаграмма (PNG/SVG);
- технический отчёт по практике.
