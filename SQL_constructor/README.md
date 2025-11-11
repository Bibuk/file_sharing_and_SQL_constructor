# SQL Constructor - Конструктор SQL запросов

Веб-приложение для визуального построения SQL запросов.

## Скриншоты

![Интерфейс приложения](image/image1.PNG)

![Пример работы](image/image2.PNG)

## Запуск

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Откройте http://localhost:8000

## Возможности

### Типы запросов
- **SELECT** - выборка данных с фильтрами
- **INSERT** - добавление записей  
- **UPDATE** - обновление данных
- **DELETE** - удаление записей

### Функциональность
- Указание таблиц и полей
- WHERE условия
- JOIN операции  
- ORDER BY сортировка
- GROUP BY группировка
- HAVING фильтры
- LIMIT ограничения

## Примеры использования

**SELECT с условием:**
```sql
SELECT name, age FROM users WHERE age > 18 ORDER BY name
```

**INSERT новой записи:**
```sql  
INSERT INTO users (name, email) VALUES ('John', 'john@mail.com')
```

**UPDATE с условием:**
```sql
UPDATE users SET email = 'new@mail.com' WHERE id = 1
```

## Технологический стек
- **Backend:** FastAPI, Python 3.8+
- **Frontend:** HTML, CSS, JavaScript