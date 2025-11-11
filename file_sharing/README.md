# File Sharing - Файлообменник

Веб-сервис для обмена файлами с десктопным клиентом.

![Веб и десктоп- интерфейс](image/image1.PNG)

## Запуск

### Сервер
```bash
cd ./server
pip install -r requirements.txt
uvicorn main:app --reload
```

### Десктопный клиент
```bash
cd ./desktop_client  
pip install -r requirements.txt
python client.py
```

## Функциональность

### Веб-интерфейс (http://localhost:8000)

![Интерфейс загрузки файлов](image/image2.PNG)

- Загрузка файлов 
- Просмотр списка файлов
- Скачивание файлов
- Удаление файлов

### Десктопный клиент

![Десктопный клиент](image/image3.PNG)

- GUI на Tkinter
- Загрузка файлов
- Скачивание в указанную папку
- Автообновление списка
- Прогресс-бар загрузки

## Конфигурация

Файл `config.json`:
```json
{
    "server": {
        "host": "127.0.0.1",
        "port": 8000,
        "max_file_size_mb": 100
    },
    "client": {
        "default_server_url": "http://127.0.0.1:8000",
        "download_folder": "путь/к/папке",
        "auto_refresh_interval": 30
    }
}
```

## Технологический стек
- **Backend:** FastAPI, Python 3.8+
- **Frontend:** HTML, CSS, JavaScript
- **Desktop:** Tkinter, Requests
- **Хранение:** JSON метаданные + файловая система