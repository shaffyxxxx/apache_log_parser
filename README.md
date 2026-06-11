# Агрегатор логов Apache

Веб-приложение на Python (Flask) для сбора, анализа и визуализации логов веб-сервера Apache с сохранением в MySQL.

## Возможности

```
- **Авторизация**: регистрация и вход пользователей.
- **Парсинг логов**:
  - Ручной запуск через веб-интерфейс.
  - Автоматический фоновый сбор (имитация cron).
- **Аналитика**:
  - Просмотр логов с фильтрацией по датам и IP.
  - Группировка данных (по IP, по дате).
- **REST API**: получение данных в формате JSON.
- **Клиент**:
  - Обмен данными в фоновом режиме (Fetch API).
  - Реальное отображение прогресса загрузки.
  - Модальные окна для уведомлений.
  - Интерактивный список URL с просмотром деталей.
```

## Требования

```
- Python 3.9+
- MySQL Server 8.0+
- DBeaver (для управления БД)
```

## Структура проекта
 
```
practice/
── backend/
│   ├── app.py              # точка входа, маршруты API
│   ├── config.py           # конфигурация (БД, пути к логам)
│   ├── models.py           # модели SQLAlchemy (User, LogEntry)
│   ├── parsers.py          # парсер Apache-логов
│   └── requirements.txt    # зависимости Python
├── frontend/
│   ├── css/
│   │   └── style.css       # стили приложения
│   ├── js/
│   │   └── app.js          # клиентская логика (Fetch API)
│   └── index.html          # основной HTML-шаблон
├── logs/
│   └── access.log          # логи Apache для парсинга
├── .gitignore              # файлы для исключения из Git
└── README.md               # документация
```

## Установка

### 1. Клонирование репозитория

```
git clone https://github.com/shaffyxxxx/apache_log_parser.git
cd "путь к корневой папке проекта"
```

### 2. Настройка MySQL

```sql
Установите MySQL Server. Создайте базу данных и пользователя:
CREATE DATABASE apache_logs_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'log_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON apache_logs_db.* TO 'log_user'@'localhost';
FLUSH PRIVILEGES;

```

### 3. Настройка окружения

## Windows

```
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
```

## Linux/Mac

```
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

### 4. Конфигурация

```
Отредактируйте backend/config.py 
В файле config.py укажите ваш пароль от MySQL:
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'your_password')  # замените на ваш пароль
```

### 5. Запуск

```
cd backend
python app.py
Откройте браузер по адресу: http://127.0.0.1:5000
```

## Использование

```
1. Регистрация: при первом входе нажмите «Зарегистрироваться», введите username и password (минимум 3 и 4 символа соответственно).
2. Вход: введите зарегистрированный логин и пароль.
3. Парсинг: нажмите «Распарсить логи» — данные из logs/access.log попадут в БД.
4. Поиск:
Поле «Ключевое слово» — фильтрация по IP или URL.
Поля дат — выбор временного промежутка.
Выпадающий список — группировка по IP.
5. Результаты: таблица с логами отображает время, IP, метод, URL, статус и размер.
6. Выход: кнопка «Выйти» в правом верхнем углу.
```

## API

```
Все endpoints требуют авторизации (кроме `/api/register` и `/api/login`).

МЕТОД URL ОПИСАНИЕ
POST `/api/register` Регистрация нового пользователя
POST `/api/login` Вход, возвращает данные пользователя
POST `/api/logout` Выход из системы
GET `/api/me` Получение данных текущего пользователя
GET `/api/logs` Получение логов (параметры: from, to, ip, keyword)
GET `/api/logs/group-by-ip` Группировка по IP (параметры: from, to)
GET `/api/logs/group-by-date` Группировка по дате (параметры: from, to)
POST `/api/parse` Запуск парсинга вручную
GET `/api/unique-ips` Получение списка уникальных IP
```

## Технологии

```
Backend: Flask, SQLAlchemy, Flask-Login, APScheduler, PyMySQL
Frontend: HTML5, CSS3 (CSS Variables), Vanilla JavaScript (Fetch API)
Database: MySQL 8.0+
Security: Werkzeug password hashing, session-based auth
```