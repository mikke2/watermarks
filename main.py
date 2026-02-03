import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageEnhance
import os

class WatermarkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Watermark App")
        self.root.geometry("800x600")
        
        # Переменные приложения
        self.original_image = None
        self.watermarked_image = None
        self.watermark_path = None
        self.watermark_alpha = 128  # Значение по умолчанию для прозрачности (0-255)
        
        # Создание интерфейса
        self.create_widgets()
        
    def create_widgets(self):
        # Верхнее меню
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Settings", menu=settings_menu)
        settings_menu.add_command(label="Select Watermark", command=self.select_watermark)
        settings_menu.add_command(label="Watermark Settings", command=self.open_settings)
        
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Кнопки управления
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        self.load_button = ttk.Button(button_frame, text="Load Image", command=self.load_image)
        self.load_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.save_button = ttk.Button(button_frame, text="Save Result", command=self.save_result, state=tk.DISABLED)
        self.save_button.pack(side=tk.LEFT, padx=(5, 0))
        
        # Canvas для отображения изображений
        self.canvas = tk.Canvas(main_frame, bg='white', width=780, height=500)
        self.canvas.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Привязка событий изменения размера
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Установка ватермарки по умолчанию
        self.setup_default_watermark()
    
    def setup_default_watermark(self):
        """Создает папку assets и добавляет туда стандартный ватермарк"""
        if not os.path.exists('assets'):
            os.makedirs('assets')
            
        # Создадим простой ватермарк как PNG файл с прозрачностью
        watermark_img = Image.new('RGBA', (200, 100), (255, 255, 255, 0))  # Прозрачный фон
        # Добавим текст на ватермарк
        try:
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(watermark_img)
            # Попробуем использовать стандартный шрифт
            try:
                font = ImageFont.truetype("arial.ttf", 36)
            except:
                font = ImageFont.load_default()
                
            draw.text((10, 30), "WATERMARK", fill=(255, 255, 255, 128), font=font)
        except ImportError:
            pass  # Если PIL не поддерживает шрифты, оставим пустой ватермарк
            
        self.watermark_path = 'assets/default_watermark.png'
        watermark_img.save(self.watermark_path)
    
    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.original_image = Image.open(file_path)
                self.apply_watermark()
                self.display_image()
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image: {str(e)}")
    
    def select_watermark(self):
        file_path = filedialog.askopenfilename(
            title="Select watermark image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Проверяем, что это действительно изображение
                img = Image.open(file_path)
                img.verify()  # Проверяет целостность изображения
                
                # Открываем снова, так как verify() закрывает файл
                self.watermark_path = file_path
                if self.original_image:
                    self.apply_watermark()
                    self.display_image()
                    
                messagebox.showinfo("Success", "Watermark selected successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Invalid image file: {str(e)}")
    
    def open_settings(self):
        """Открывает окно настроек ватермарки"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Watermark Settings")
        settings_window.geometry("300x150")
        settings_window.resizable(False, False)
        
        # Центрируем окно
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        main_frame = ttk.Frame(settings_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Ползунок прозрачности
        ttk.Label(main_frame, text="Watermark Opacity:").pack(anchor=tk.W, pady=(0, 5))
        
        alpha_scale = tk.Scale(
            main_frame, 
            from_=0, 
            to=255, 
            orient=tk.HORIZONTAL,
            variable=tk.IntVar(value=self.watermark_alpha),
            command=lambda val: setattr(self, 'watermark_alpha', int(val))
        )
        alpha_scale.set(self.watermark_alpha)
        alpha_scale.pack(fill=tk.X, pady=(0, 15))
        
        # Текст с текущим значением
        alpha_label = ttk.Label(main_frame, text=f"Current: {self.watermark_alpha}/255")
        alpha_label.pack(anchor=tk.W)
        
        def update_alpha_label(val):
            alpha_label.config(text=f"Current: {int(val)}/255")
            self.watermark_alpha = int(val)
            if self.original_image:
                self.apply_watermark()
                self.display_image()
        
        alpha_scale.config(command=update_alpha_label)
        
        # Кнопка OK
        ok_button = ttk.Button(main_frame, text="OK", command=settings_window.destroy)
        ok_button.pack(pady=(10, 0))
    
    def apply_watermark(self):
        """Применяет ватермарк к оригинальному изображению"""
        if not self.original_image or not self.watermark_path:
            return
        
        try:
            # Открываем изображение и ватермарк
            img = self.original_image.copy()
            
            # Проверяем, что ватермарк существует
            if not os.path.exists(self.watermark_path):
                messagebox.showerror("Error", "Watermark file not found!")
                return
                
            watermark = Image.open(self.watermark_path)
            
            # Конвертируем изображения в RGBA если нужно
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
                
            if watermark.mode != 'RGBA':
                watermark = watermark.convert('RGBA')
            
            # Изменяем размер ватермарка относительно оригинального изображения
            max_watermark_size = min(img.size[0], img.size[1]) // 4  # Ватермарк занимает примерно 1/4 от меньшей стороны
            watermark_ratio = watermark.width / watermark.height
            if watermark.width > watermark.height:
                new_width = min(max_watermark_size, watermark.width)
                new_height = int(new_width / watermark_ratio)
            else:
                new_height = min(max_watermark_size, watermark.height)
                new_width = int(new_height * watermark_ratio)
                
            watermark = watermark.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Регулируем прозрачность ватермарка
            alpha = watermark.split()[-1]  # Получаем канал альфа
            alpha = ImageEnhance.Brightness(alpha).enhance(self.watermark_alpha/255.0)
            watermark.putalpha(alpha)
            
            # Позиционируем ватермарк в правом нижнем углу
            position = (img.width - watermark.width - 20, img.height - watermark.height - 20)
            
            # Накладываем ватермарк
            img.paste(watermark, position, watermark)
            
            self.watermarked_image = img
            
            # Активируем кнопку сохранения
            self.save_button.config(state=tk.NORMAL)
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not apply watermark: {str(e)}")
    
    def display_image(self):
        """Отображает изображение на canvas"""
        if not self.watermarked_image:
            return
            
        # Масштабируем изображение для отображения
        display_img = self.watermarked_image.copy()
        
        # Ограничиваем размер для отображения
        max_width = 760
        max_height = 480
        ratio = min(max_width/display_img.width, max_height/display_img.height)
        
        if ratio < 1:
            new_width = int(display_img.width * ratio)
            new_height = int(display_img.height * ratio)
            display_img = display_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Преобразуем в формат, подходящий для Tkinter
        photo = ImageTk.PhotoImage(display_img)
        
        # Очищаем canvas и отображаем изображение
        self.canvas.delete("all")
        self.canvas.create_image(
            self.canvas.winfo_width()//2, 
            self.canvas.winfo_height()//2, 
            anchor=tk.CENTER, 
            image=photo
        )
        
        # Сохраняем ссылку на изображение, чтобы избежать удаления сборщиком мусора
        self.canvas.image = photo
    
    def save_result(self):
        if not self.watermarked_image:
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Save watermarked image",
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Если сохраняем в JPEG, конвертируем из RGBA в RGB
                if file_path.lower().endswith(('.jpg', '.jpeg')):
                    rgb_image = self.watermarked_image.convert('RGB')
                    rgb_image.save(file_path, "JPEG", quality=95)
                else:
                    self.watermarked_image.save(file_path, "PNG")
                    
                messagebox.showinfo("Success", "Image saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save image: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = WatermarkApp(root)
    root.mainloop()