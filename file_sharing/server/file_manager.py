import json
import uuid
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from fastapi import UploadFile, HTTPException


class FileManager:
    def __init__(self, upload_folder: Path, metadata_file: Path):
        self.upload_folder = upload_folder
        self.metadata_file = metadata_file
        
        self.upload_folder.mkdir(exist_ok=True)
    
    def load_metadata(self) -> Dict:
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def save_metadata(self, metadata: Dict) -> None:
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    def save_upload_file(self, file: UploadFile) -> Dict:
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        stored_filename = f"{file_id}{file_extension}"
        file_path = self.upload_folder / stored_filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_info = {
            "file_id": file_id,
            "original_name": file.filename,
            "stored_name": stored_filename,
            "size": file_path.stat().st_size,
            "upload_date": datetime.now().isoformat(),
            "content_type": file.content_type
        }
        
        return file_info
    
    def delete_file(self, file_id: str) -> bool:
        metadata = self.load_metadata()
        
        if file_id not in metadata:
            return False
        
        file_info = metadata[file_id]
        file_path = self.upload_folder / file_info["stored_name"]
        
        if file_path.exists():
            file_path.unlink()
        
        del metadata[file_id]
        self.save_metadata(metadata)
        
        return True
    
    def get_file_info(self, file_id: str) -> Dict:
        metadata = self.load_metadata()
        return metadata.get(file_id)
    
    def get_file_path(self, file_id: str) -> Path:
        file_info = self.get_file_info(file_id)
        if not file_info:
            return None
        return self.upload_folder / file_info["stored_name"]