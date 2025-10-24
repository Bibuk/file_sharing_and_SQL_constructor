from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from typing import List

from file_manager import FileManager

app = FastAPI(title="Файлообменник")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

UPLOAD_FOLDER = Path("../uploads")
METADATA_FILE = UPLOAD_FOLDER / "files_metadata.json"
TEMPLATES_DIR = Path("templates")
file_manager = FileManager(UPLOAD_FOLDER, METADATA_FILE)

@app.get("/", response_class=HTMLResponse)
async def root():
    template_path = TEMPLATES_DIR / "index.html"
    if not template_path.exists():
        return HTMLResponse(content="<h1>Ошибка: Шаблон не найден</h1>", status_code=500)
    
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    uploaded_files = []
    metadata = file_manager.load_metadata()
    
    for file in files:
        try:
            file_info = file_manager.save_upload_file(file)
            metadata[file_info["file_id"]] = file_info
            uploaded_files.append(file_info)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Ошибка загрузки файла: {str(e)}")
    
    file_manager.save_metadata(metadata)
    return {"message": f"Успешно загружено {len(uploaded_files)} файл(ов)", "uploaded_files": uploaded_files}

@app.get("/files")
async def list_files():
    return list(file_manager.load_metadata().values())

@app.get("/download/{file_id}")
async def download_file(file_id: str):
    file_info = file_manager.get_file_info(file_id)
    
    if not file_info:
        raise HTTPException(status_code=404, detail="Файл не найден")
    
    file_path = file_manager.get_file_path(file_id)
    
    if not file_path or not file_path.exists():
        raise HTTPException(status_code=404, detail="Файл не найден на диске")
    
    return FileResponse(
        path=file_path, 
        filename=file_info["original_name"],
        media_type=file_info.get("content_type", "application/octet-stream")
    )

@app.delete("/delete/{file_id}")
async def delete_file(file_id: str):
    if not file_manager.delete_file(file_id):
        raise HTTPException(status_code=404, detail="Файл не найден")
    
    return {"message": "Файл успешно удален"}

@app.get("/info/{file_id}")
async def get_file_info(file_id: str):
    file_info = file_manager.get_file_info(file_id)
    
    if not file_info:
        raise HTTPException(status_code=404, detail="Файл не найден")
    
    return file_info

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)