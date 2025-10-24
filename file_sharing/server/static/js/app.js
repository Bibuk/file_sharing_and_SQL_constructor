class FileExchange {
    constructor() {
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.progressContainer = document.getElementById('progressContainer');
        this.progressFill = document.getElementById('progressFill');
        this.message = document.getElementById('message');
        this.filesGrid = document.getElementById('filesGrid');
        
        this.initEventListeners();
        this.loadFilesList();
    }

    initEventListeners() {
        this.uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.uploadArea.classList.add('dragover');
        });

        this.uploadArea.addEventListener('dragleave', () => {
            this.uploadArea.classList.remove('dragover');
        });

        this.uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            this.uploadArea.classList.remove('dragover');
            this.uploadFiles(e.dataTransfer.files);
        });

        this.fileInput.addEventListener('change', (e) => {
            this.uploadFiles(e.target.files);
        });
    }

    showMessage(text, type) {
        this.message.textContent = text;
        this.message.className = `message ${type}`;
        this.message.style.display = 'block';
        
        setTimeout(() => {
            this.message.style.display = 'none';
        }, 5000);
    }

    updateProgress(percent) {
        this.progressFill.style.width = percent + '%';
    }

    async uploadFiles(files) {
        if (files.length === 0) return;

        this.progressContainer.style.display = 'block';
        const formData = new FormData();
        
        for (let file of files) {
            formData.append('files', file);
        }

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                const result = await response.json();
                this.showMessage(result.message, 'success');
                this.loadFilesList();
            } else {
                this.showMessage('Ошибка загрузки файлов', 'error');
            }
        } catch (error) {
            this.showMessage('Ошибка соединения с сервером', 'error');
        } finally {
            this.progressContainer.style.display = 'none';
            this.updateProgress(0);
            this.fileInput.value = '';
        }
    }

    async loadFilesList() {
        try {
            const response = await fetch('/files');
            const files = await response.json();
            
            this.renderFilesList(files);
        } catch (error) {
            this.showMessage('Ошибка загрузки списка файлов', 'error');
        }
    }

    renderFilesList(files) {
        this.filesGrid.innerHTML = '';
        
        if (files.length === 0) {
            this.filesGrid.innerHTML = `
                <div class="empty-state">
                    <h3>Файлов пока нет</h3>
                    <p>Загрузите первый файл, чтобы начать</p>
                </div>
            `;
            return;
        }

        files.forEach(file => {
            const fileCard = this.createFileCard(file);
            this.filesGrid.appendChild(fileCard);
        });
    }

    createFileCard(file) {
        const fileCard = document.createElement('div');
        fileCard.className = 'file-card';
        
        const uploadDate = new Date(file.upload_date).toLocaleString('ru-RU');
        const fileSize = this.formatFileSize(file.size);
        
        fileCard.innerHTML = `
            <div class="file-header">
                <div class="file-info">
                    <h4>${file.original_name}</h4>
                    <div class="file-meta">
                        Размер: ${fileSize} • Загружен: ${uploadDate}
                    </div>
                </div>
                <div class="file-actions">
                    <a href="/download/${file.file_id}" class="btn btn-download" download>
                        Скачать
                    </a>
                    <button class="btn btn-delete" onclick="fileExchange.deleteFile('${file.file_id}')">
                        Удалить
                    </button>
                </div>
            </div>
        `;
        
        return fileCard;
    }

    async deleteFile(fileId) {
        if (!confirm('Вы уверены, что хотите удалить этот файл?')) return;

        try {
            const response = await fetch(`/delete/${fileId}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                this.showMessage('Файл успешно удален', 'success');
                this.loadFilesList();
            } else {
                this.showMessage('Ошибка удаления файла', 'error');
            }
        } catch (error) {
            this.showMessage('Ошибка соединения с сервером', 'error');
        }
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Б';
        const k = 1024;
        const sizes = ['Б', 'КБ', 'МБ', 'ГБ'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
}
let fileExchange;
document.addEventListener('DOMContentLoaded', () => {
    fileExchange = new FileExchange();
});