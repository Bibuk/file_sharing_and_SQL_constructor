import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import requests
import os
from pathlib import Path
import threading
from datetime import datetime
import json

class FileClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Файлообменник - Десктопный клиент")
        self.root.geometry("800x600")
        
        self.config = self.load_config()
        self.server_url = self.config.get("client", {}).get("default_server_url", "http://127.0.0.1:8000")
        self.default_download_folder = self.config.get("client", {}).get("download_folder", "")
        
        if not self.default_download_folder:
            self.default_download_folder = str(Path.home() / "Downloads")
        
        self.setup_ui()
        self.refresh_files_list()
    
    def load_config(self):
        config_path = Path("../config.json")
        try:
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return {}
    
    def setup_ui(self):
        self.root.configure(bg='#0f172a')
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Dark.TFrame', background='#0f172a')
        style.configure('Dark.TLabel', background='#0f172a', foreground='#f1f5f9', font=('Segoe UI', 9))
        style.configure('Dark.TLabelframe', background='#1e293b', relief='flat', borderwidth=0)
        style.configure('Dark.TLabelframe.Label', background='#1e293b', foreground='#f8fafc', font=('Segoe UI', 9, 'bold'))
        style.configure('Dark.TButton', background='#374151', foreground='white', font=('Segoe UI', 9), relief='flat', borderwidth=0)
        style.configure('Dark.TEntry', background='#1e293b', foreground='#000000', borderwidth=0, relief='flat')
        
        style.configure('Dark.Treeview', background='#1e293b', foreground='#f1f5f9', fieldbackground='#1e293b', borderwidth=0)
        style.configure('Dark.Treeview.Heading', background='#374151', foreground='#f8fafc', font=('Segoe UI', 9, 'bold'), relief='flat')
        style.configure('Dark.Horizontal.TProgressbar', background='#374151', troughcolor='#1e293b', borderwidth=0, lightcolor='#374151', darkcolor='#374151')
        
        main_frame = ttk.Frame(self.root, style='Dark.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title_frame = tk.Frame(main_frame, bg='#0f172a', height=60)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="Файлообменник", 
                              bg='#0f172a', fg='#f8fafc', 
                              font=('Segoe UI', 18, 'bold'))
        title_label.pack(expand=True)
        
        settings_frame = ttk.LabelFrame(main_frame, text="Настройки", style='Dark.TLabelframe')
        settings_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(settings_frame, text="Сервер:", style='Dark.TLabel').grid(row=0, column=0, sticky=tk.W, padx=8, pady=8)
        self.server_url_var = tk.StringVar(value=self.server_url)
        server_entry = ttk.Entry(settings_frame, textvariable=self.server_url_var, width=40, style='Dark.TEntry')
        server_entry.grid(row=0, column=1, padx=8, pady=8)
        
        ttk.Button(settings_frame, text="Проверить соединение", 
                   command=self.check_connection, style='Dark.TButton').grid(row=0, column=2, padx=8, pady=8)
        
        ttk.Label(settings_frame, text="Папка загрузок:", style='Dark.TLabel').grid(row=1, column=0, sticky=tk.W, padx=8, pady=8)
        self.download_folder_var = tk.StringVar(value=self.default_download_folder)
        download_entry = ttk.Entry(settings_frame, textvariable=self.download_folder_var, width=40, style='Dark.TEntry')
        download_entry.grid(row=1, column=1, padx=8, pady=8)
        
        ttk.Button(settings_frame, text="Выбрать папку", 
                   command=self.choose_download_folder, style='Dark.TButton').grid(row=1, column=2, padx=8, pady=8)
        
        control_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        control_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Button(control_frame, text="Загрузить файлы", 
                   command=self.upload_files, style='Dark.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(control_frame, text="Обновить список", 
                   command=self.refresh_files_list, style='Dark.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(control_frame, text="Быстрое скачивание", 
                   command=self.quick_download, style='Dark.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(control_frame, text="Скачать как...", 
                   command=self.download_file, style='Dark.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(control_frame, text="Удалить файл", 
                   command=self.delete_file, style='Dark.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        files_frame = ttk.LabelFrame(main_frame, text="Файлы на сервере", style='Dark.TLabelframe')
        files_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        columns = ("Имя файла", "Размер", "Дата загрузки")
        self.files_tree = ttk.Treeview(files_frame, columns=columns, show="headings", height=14, style='Dark.Treeview')
        
        for col in columns:
            self.files_tree.heading(col, text=col)
            self.files_tree.column(col, width=180)
        
        scrollbar = ttk.Scrollbar(files_frame, orient=tk.VERTICAL, command=self.files_tree.yview)
        self.files_tree.configure(yscrollcommand=scrollbar.set)
        
        self.files_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(12, 0), pady=12)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 12), pady=12)
        
        status_frame = tk.Frame(main_frame, bg='#1e293b', height=40)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        status_frame.pack_propagate(False)
        
        self.status_var = tk.StringVar(value="Готов")
        status_label = tk.Label(status_frame, textvariable=self.status_var, 
                               bg='#1e293b', fg='#f1f5f9', font=('Segoe UI', 9))
        status_label.pack(side=tk.LEFT, padx=(12, 0), expand=True, anchor='w')
        
        self.progress_var = tk.IntVar()
        progress_frame = tk.Frame(status_frame, bg='#1e293b')
        progress_frame.pack(side=tk.RIGHT, padx=(0, 12), expand=True, fill=tk.X)
        
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100, style='Dark.Horizontal.TProgressbar')
        self.progress_bar.pack(fill=tk.X, pady=8)
    
    def update_server_url(self):
        self.server_url = self.server_url_var.get().rstrip('/')
    
    def update_download_folder(self):
        self.default_download_folder = self.download_folder_var.get()
    
    def choose_download_folder(self):
        folder = filedialog.askdirectory(initialdir=self.default_download_folder)
        if folder:
            self.download_folder_var.set(folder)
            self.update_download_folder()
    
    def check_connection(self):
        self.update_server_url()
        
        def check():
            try:
                response = requests.get(f"{self.server_url}/files", timeout=5)
                if response.status_code == 200:
                    self.status_var.set("Connected to server")
                    messagebox.showinfo("Success", "Connected!")
                else:
                    self.status_var.set("Connection error")
                    messagebox.showerror("Error", f"Server error: {response.status_code}")
            except:
                self.status_var.set("No connection")
                messagebox.showerror("Error", "Cannot connect to server")
        
        threading.Thread(target=check, daemon=True).start()
    
    def refresh_files_list(self):
        def refresh():
            try:
                self.update_server_url()
                self.status_var.set("Получение списка файлов...")
                response = requests.get(f"{self.server_url}/files")
                
                if response.status_code == 200:
                    files = response.json()
                    
                    for item in self.files_tree.get_children():
                        self.files_tree.delete(item)
                    
                    for file_info in files:
                        size = self.format_file_size(file_info['size'])
                        date = file_info['upload_date'][:19].replace('T', ' ')
                        
                        self.files_tree.insert("", tk.END, values=(
                            file_info['original_name'],
                            size,
                            date
                        ), tags=(file_info['file_id'],))
                    
                    self.status_var.set(f"Найдено {len(files)} файл(ов)")
                else:
                    self.status_var.set("Ошибка получения списка")
                    messagebox.showerror("Ошибка", "Не удалось получить список файлов")
            except Exception as e:
                self.status_var.set("Ошибка соединения")
                messagebox.showerror("Ошибка", f"Ошибка соединения: {str(e)}")
        
        threading.Thread(target=refresh, daemon=True).start()
    
    def upload_files(self):
        files = filedialog.askopenfilenames(
            title="Выберите файлы для загрузки",
            filetypes=[("Все файлы", "*.*")]
        )
        
        if not files:
            return
        
        def upload():
            try:
                self.update_server_url()
                self.status_var.set("Загрузка файлов...")
                self.progress_var.set(0)
                
                uploaded_count = 0
                total_files = len(files)
                
                for i, file_path in enumerate(files):
                    file_path_obj = Path(file_path)
                    
                    with open(file_path, 'rb') as f:
                        files_data = {'files': (file_path_obj.name, f, 'application/octet-stream')}
                        response = requests.post(f"{self.server_url}/upload", files=files_data)
                    
                    if response.status_code == 200:
                        uploaded_count += 1
                    
                    progress = int((i + 1) * 100 / total_files)
                    self.progress_var.set(progress)
                
                if uploaded_count == total_files:
                    self.status_var.set(f"Загружено {uploaded_count} файл(ов)")
                    messagebox.showinfo("Успех", f"Успешно загружено {uploaded_count} файл(ов)")
                else:
                    self.status_var.set(f"Загружено {uploaded_count} из {total_files} файлов")
                    messagebox.showwarning("Предупреждение", f"Загружено только {uploaded_count} из {total_files} файлов")
                
                self.refresh_files_list()
                
            except Exception as e:
                self.status_var.set("Ошибка загрузки")
                messagebox.showerror("Ошибка", f"Ошибка загрузки: {str(e)}")
            finally:
                self.progress_var.set(0)
        
        threading.Thread(target=upload, daemon=True).start()
    
    def quick_download(self):
        selection = self.files_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите файл для скачивания")
            return
        
        self.update_download_folder()
        download_dir = Path(self.default_download_folder)
        
        if not download_dir.exists():
            try:
                download_dir.mkdir(parents=True)
            except:
                messagebox.showerror("Ошибка", f"Не удалось создать папку: {download_dir}")
                return
        
        item = selection[0]
        file_id = self.files_tree.item(item)['tags'][0]
        file_name = self.files_tree.item(item)['values'][0]
        
        save_path = download_dir / file_name
        
        counter = 1
        while save_path.exists():
            name_parts = Path(file_name).stem, Path(file_name).suffix
            new_name = f"{name_parts[0]}_{counter}{name_parts[1]}"
            save_path = download_dir / new_name
            counter += 1
        
        self.download_file_to_path(file_id, file_name, save_path)
    
    def download_file(self):
        selection = self.files_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите файл для скачивания")
            return
        
        item = selection[0]
        file_id = self.files_tree.item(item)['tags'][0]
        file_name = self.files_tree.item(item)['values'][0]
        
        self.update_download_folder()
        
        save_path = filedialog.asksaveasfilename(
            title="Сохранить файл как...",
            initialdir=self.default_download_folder,
            initialfile=file_name
        )
        
        if not save_path:
            return
        
        self.download_file_to_path(file_id, file_name, save_path)
    
    def download_file_to_path(self, file_id, file_name, save_path):
        def download():
            try:
                self.status_var.set("Скачивание файла...")
                self.progress_var.set(0)
                
                response = requests.get(f"{self.server_url}/download/{file_id}", stream=True)
                
                if response.status_code == 200:
                    total_length = response.headers.get('content-length')
                    
                    with open(save_path, 'wb') as f:
                        if total_length is None:
                            f.write(response.content)
                            self.progress_var.set(100)
                        else:
                            dl = 0
                            total_length = int(total_length)
                            for data in response.iter_content(chunk_size=4096):
                                dl += len(data)
                                f.write(data)
                                progress = int(50 * dl / total_length)
                                self.progress_var.set(progress * 2)
                    
                    self.status_var.set(f"Файл сохранен: {save_path}")
                    self.progress_var.set(0)
                    messagebox.showinfo("Успех", f"Файл '{file_name}' успешно скачан!")
                else:
                    self.status_var.set("Ошибка скачивания")
                    messagebox.showerror("Ошибка", f"Ошибка скачивания: {response.status_code}")
                    
            except Exception as e:
                self.status_var.set("Ошибка скачивания")
                messagebox.showerror("Ошибка", f"Ошибка скачивания: {str(e)}")
            finally:
                self.progress_var.set(0)
        
        threading.Thread(target=download, daemon=True).start()
    
    def delete_file(self):
        selection = self.files_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите файл для удаления")
            return
        
        item = selection[0]
        file_name = self.files_tree.item(item)['values'][0]
        
        if not messagebox.askyesno("Подтверждение", f"Удалить файл '{file_name}'?"):
            return
        
        file_id = self.files_tree.item(item)['tags'][0]
        
        try:
            response = requests.delete(f"{self.server_url}/delete/{file_id}")
            
            if response.status_code == 200:
                self.files_tree.delete(item)
                self.status_var.set(f"Файл '{file_name}' удален")
                messagebox.showinfo("Успех", f"Файл '{file_name}' успешно удален!")
            else:
                messagebox.showerror("Ошибка", f"Ошибка удаления: {response.status_code}")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка удаления: {str(e)}")
    
    def format_file_size(self, bytes_size):
        if bytes_size == 0:
            return "0 Б"
        
        sizes = ["Б", "КБ", "МБ", "ГБ", "ТБ"]
        i = 0
        while bytes_size >= 1024 and i < len(sizes) - 1:
            bytes_size /= 1024.0
            i += 1
        
        return f"{bytes_size:.1f} {sizes[i]}"

if __name__ == "__main__":
    root = tk.Tk()
    app = FileClient(root)
    root.mainloop()