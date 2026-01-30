"""
Практическая работа №4: GUI приложение для решения задачи о лужах
Использует PostgreSQL для хранения данных и Matplotlib для визуализации
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import psycopg2
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from typing import List, Tuple, Dict
import re


class WaterTrappingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Практическая работа №4: Лужи после дождя")
        self.root.geometry("1200x800")
        
        # Переменные для подключения к БД
        self.db_connection = None
        self.current_data = []
        
        # Создание интерфейса
        self.create_widgets()
        
    def create_widgets(self):
        """Создание виджетов интерфейса"""
        
        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Панель подключения к БД
        self.create_db_panel(main_frame)
        
        # Панель ввода данных
        self.create_input_panel(main_frame)
        
        # Панель результатов
        self.create_results_panel(main_frame)
        
        # Панель визуализации
        self.create_visualization_panel(main_frame)
        
    def create_db_panel(self, parent):
        """Панель подключения к базе данных"""
        db_frame = ttk.LabelFrame(parent, text="Подключение к PostgreSQL", padding="10")
        db_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Параметры подключения
        ttk.Label(db_frame, text="Хост:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.host_entry = ttk.Entry(db_frame, width=15)
        self.host_entry.insert(0, "localhost")
        self.host_entry.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(db_frame, text="Порт:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.port_entry = ttk.Entry(db_frame, width=8)
        self.port_entry.insert(0, "5432")
        self.port_entry.grid(row=0, column=3, padx=(0, 10))
        
        ttk.Label(db_frame, text="База данных:").grid(row=0, column=4, sticky=tk.W, padx=(0, 5))
        self.dbname_entry = ttk.Entry(db_frame, width=15)
        self.dbname_entry.insert(0, "water_trapping")
        self.dbname_entry.grid(row=0, column=5, padx=(0, 10))
        
        ttk.Label(db_frame, text="Пользователь:").grid(row=0, column=6, sticky=tk.W, padx=(0, 5))
        self.user_entry = ttk.Entry(db_frame, width=15)
        self.user_entry.insert(0, "postgres")
        self.user_entry.grid(row=0, column=7, padx=(0, 10))
        
        ttk.Label(db_frame, text="Пароль:").grid(row=0, column=8, sticky=tk.W, padx=(0, 5))
        self.password_entry = ttk.Entry(db_frame, width=15, show="*")
        self.password_entry.grid(row=0, column=9, padx=(0, 10))
        
        # Кнопки подключения
        ttk.Button(db_frame, text="Подключиться", command=self.connect_to_db).grid(row=0, column=10, padx=(0, 5))
        ttk.Button(db_frame, text="Отключиться", command=self.disconnect_from_db).grid(row=0, column=11, padx=(0, 5))
        ttk.Button(db_frame, text="Создать таблицу", command=self.create_table).grid(row=0, column=12)
        
        # Статус подключения
        self.status_label = ttk.Label(db_frame, text="Не подключено", foreground="red")
        self.status_label.grid(row=1, column=0, columnspan=13, sticky=tk.W, pady=(5, 0))
        
    def create_input_panel(self, parent):
        """Панель ввода данных"""
        input_frame = ttk.LabelFrame(parent, text="Ввод данных о высотах", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Текстовое поле для ввода данных
        ttk.Label(input_frame, text="Введите данные в формате: (x, h) или x,h").grid(row=0, column=0, sticky=tk.W)
        
        self.data_text = scrolledtext.ScrolledText(input_frame, width=40, height=10)
        self.data_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 10))
        
        # Пример данных
        example_text = "Пример:\n(-5,1)\n(-3,2)\n(-2,3)\n(-1,1)\n(1,2)"
        ttk.Label(input_frame, text=example_text, foreground="gray").grid(row=2, column=0, sticky=tk.W)
        
        # Кнопки управления данными
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=3, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(button_frame, text="Загрузить пример", command=self.load_example).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(button_frame, text="Очистить", command=self.clear_data).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(button_frame, text="Сохранить в БД", command=self.save_to_db).grid(row=0, column=2, padx=(0, 5))
        ttk.Button(button_frame, text="Загрузить из БД", command=self.load_from_db).grid(row=0, column=3, padx=(0, 5))
        
        # Настройка весов
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(1, weight=1)
        
    def create_results_panel(self, parent):
        """Панель результатов"""
        results_frame = ttk.LabelFrame(parent, text="Результаты", padding="10")
        results_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=(10, 0))
        
        # Кнопка расчета
        ttk.Button(results_frame, text="Рассчитать объем воды", command=self.calculate_water).grid(row=0, column=0, pady=(0, 10))
        
        # Поле для результатов
        self.results_text = scrolledtext.ScrolledText(results_frame, width=40, height=10)
        self.results_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)
        
    def create_visualization_panel(self, parent):
        """Панель визуализации"""
        viz_frame = ttk.LabelFrame(parent, text="Визуализация", padding="10")
        viz_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Создание фигуры matplotlib
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(12, 8))
        self.fig.tight_layout(pad=3.0)
        
        # Внедрение matplotlib в tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=viz_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов
        viz_frame.columnconfigure(0, weight=1)
        viz_frame.rowconfigure(0, weight=1)
        
    def connect_to_db(self):
        """Подключение к базе данных"""
        try:
            self.db_connection = psycopg2.connect(
                host=self.host_entry.get(),
                port=self.port_entry.get(),
                database=self.dbname_entry.get(),
                user=self.user_entry.get(),
                password=self.password_entry.get()
            )
            self.status_label.config(text="Подключено", foreground="green")
            messagebox.showinfo("Успех", "Подключение к базе данных установлено")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось подключиться к базе данных: {e}")
            self.status_label.config(text="Ошибка подключения", foreground="red")
            
    def disconnect_from_db(self):
        """Отключение от базы данных"""
        if self.db_connection:
            self.db_connection.close()
            self.db_connection = None
            self.status_label.config(text="Не подключено", foreground="red")
            messagebox.showinfo("Информация", "Отключено от базы данных")
            
    def create_table(self):
        """Создание таблицы elevation"""
        if not self.db_connection:
            messagebox.showerror("Ошибка", "Сначала подключитесь к базе данных")
            return
            
        try:
            cursor = self.db_connection.cursor()
            
            # Удаление таблицы если существует
            cursor.execute("DROP TABLE IF EXISTS elevation")
            
            # Создание таблицы
            cursor.execute("""
                CREATE TABLE elevation(
                    x integer PRIMARY KEY,
                    h integer CHECK (h BETWEEN 0 AND 10)
                )
            """)
            
            self.db_connection.commit()
            messagebox.showinfo("Успех", "Таблица elevation создана")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать таблицу: {e}")
            
    def parse_data(self, text: str) -> List[Tuple[int, int]]:
        """Парсинг данных из текстового поля"""
        data = []
        lines = text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Поддержка форматов: (x, h) и x,h
            match = re.match(r'[()\s]*(\-?\d+)[,\s]+(\d+)[()\s]*$', line)
            if match:
                x, h = map(int, match.groups())
                if 0 <= h <= 10:  # Проверка ограничения высоты
                    data.append((x, h))
                else:
                    messagebox.showwarning("Предупреждение", f"Высота должна быть от 0 до 10. Пропущена строка: {line}")
            else:
                messagebox.showwarning("Предупреждение", f"Неверный формат данных: {line}")
                
        return sorted(data, key=lambda x: x[0])  # Сортировка по координате x
        
    def load_example(self):
        """Загрузка примера данных"""
        example_data = """(-5,1)
(-3,2)
(-2,3)
(-1,1)
(1,2)"""
        self.data_text.delete(1.0, tk.END)
        self.data_text.insert(1.0, example_data)
        
    def clear_data(self):
        """Очистка данных"""
        self.data_text.delete(1.0, tk.END)
        self.results_text.delete(1.0, tk.END)
        self.current_data = []
        self.clear_visualization()
        
    def save_to_db(self):
        """Сохранение данных в базу данных"""
        if not self.db_connection:
            messagebox.showerror("Ошибка", "Сначала подключитесь к базе данных")
            return
            
        try:
            data = self.parse_data(self.data_text.get(1.0, tk.END))
            if not data:
                messagebox.showwarning("Предупреждение", "Нет данных для сохранения")
                return
                
            cursor = self.db_connection.cursor()
            
            # Очистка таблицы
            cursor.execute("DELETE FROM elevation")
            
            # Вставка данных
            cursor.executemany("INSERT INTO elevation VALUES (%s, %s)", data)
            
            self.db_connection.commit()
            self.current_data = data
            messagebox.showinfo("Успех", f"Сохранено {len(data)} записей")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")
            
    def load_from_db(self):
        """Загрузка данных из базы данных"""
        if not self.db_connection:
            messagebox.showerror("Ошибка", "Сначала подключитесь к базе данных")
            return
            
        try:
            cursor = self.db_connection.cursor()
            cursor.execute("SELECT x, h FROM elevation ORDER BY x")
            data = cursor.fetchall()
            
            if not data:
                messagebox.showinfo("Информация", "В базе данных нет записей")
                return
                
            # Форматирование данных для отображения
            text_data = '\n'.join([f"({x},{h})" for x, h in data])
            self.data_text.delete(1.0, tk.END)
            self.data_text.insert(1.0, text_data)
            
            self.current_data = data
            messagebox.showinfo("Успех", f"Загружено {len(data)} записей")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")
            
    def calculate_water(self):
        """Расчет объема воды"""
        try:
            # Получение данных
            if self.current_data:
                data = self.current_data
            else:
                data = self.parse_data(self.data_text.get(1.0, tk.END))
                
            if not data:
                messagebox.showwarning("Предупреждение", "Нет данных для расчета")
                return
                
            # Расчет объема воды
            water_volume, water_details = self.trap_water(data)
            
            # Отображение результатов
            self.display_results(data, water_volume, water_details)
            
            # Визуализация
            self.visualize_landscape(data, water_details)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при расчете: {e}")
            
    def trap_water(self, elevation_data: List[Tuple[int, int]]) -> Tuple[int, Dict]:
        """Алгоритм расчета объема воды"""
        if not elevation_data:
            return 0, {}
            
        # Создание полного ландшафта с пропущенными координатами
        min_x = min(x for x, h in elevation_data)
        max_x = max(x for x, h in elevation_data)
        
        # Создание словаря высот
        heights = {x: h for x, h in elevation_data}
        
        # Заполнение всех координат от min_x до max_x
        x_coords = list(range(min_x, max_x + 1))
        landscape = [heights.get(x, 0) for x in x_coords]
        
        # Алгоритм двух указателей для расчета воды
        left, right = 0, len(landscape) - 1
        left_max, right_max = landscape[left], landscape[right]
        water_volume = 0
        water_levels = [0] * len(landscape)
        
        while left < right:
            if landscape[left] < landscape[right]:
                left += 1
                left_max = max(left_max, landscape[left])
                water_at_left = max(0, left_max - landscape[left])
                water_volume += water_at_left
                water_levels[left] = water_at_left
            else:
                right -= 1
                right_max = max(right_max, landscape[right])
                water_at_right = max(0, right_max - landscape[right])
                water_volume += water_at_right
                water_levels[right] = water_at_right
                
        # Создание детальной информации
        water_details = {
            'landscape': landscape,
            'water_levels': water_levels,
            'x_coordinates': x_coords,
            'min_x': min_x,
            'max_x': max_x
        }
        
        return water_volume, water_details
        
    def display_results(self, data: List[Tuple[int, int]], water_volume: int, water_details: Dict):
        """Отображение результатов расчета"""
        self.results_text.delete(1.0, tk.END)
        
        result_text = f"РЕЗУЛЬТАТЫ РАСЧЕТА\n{'='*40}\n\n"
        result_text += f"Входные данные ({len(data)} точек):\n"
        result_text += '\n'.join([f"  x={x:3d}, h={h}" for x, h in data])
        result_text += f"\n\nОбщий объем воды: {water_volume}\n"
        
        if water_volume > 0:
            result_text += f"\nДетализация по координатам:\n"
            landscape = water_details['landscape']
            water_levels = water_details['water_levels']
            x_coords = water_details['x_coordinates']
            
            for i, (x, h, w) in enumerate(zip(x_coords, landscape, water_levels)):
                if w > 0:
                    result_text += f"  x={x:3d}: высота={h}, вода={w}\n"
        else:
            result_text += "\nВода не задерживается - луж не образуется\n"
            
        self.results_text.insert(1.0, result_text)
        
    def visualize_landscape(self, data: List[Tuple[int, int]], water_details: Dict):
        """Визуализация ландшафта и воды"""
        # Очистка графиков
        self.ax1.clear()
        self.ax2.clear()
        
        landscape = water_details['landscape']
        water_levels = water_details['water_levels']
        x_coords = water_details['x_coordinates']
        
        # График 1: Ландшафт с водой
        self.ax1.fill_between(x_coords, 0, landscape, alpha=0.3, color='brown', label='Земля')
        self.ax1.fill_between(x_coords, landscape, 
                             [h + w for h, w in zip(landscape, water_levels)], 
                             alpha=0.5, color='blue', label='Вода')
        self.ax1.plot(x_coords, landscape, 'k-', linewidth=2, label='Поверхность')
        self.ax1.plot(x_coords, [h + w for h, w in zip(landscape, water_levels)], 
                     'b--', linewidth=1, label='Уровень воды')
        
        self.ax1.set_xlabel('Координата X')
        self.ax1.set_ylabel('Высота')
        self.ax1.set_title('Ландшафт с водой')
        self.ax1.grid(True, alpha=0.3)
        self.ax1.legend()
        
        # График 2: Только профиль ландшафта
        self.ax2.bar(x_coords, landscape, alpha=0.7, color='brown', label='Высота')
        if any(w > 0 for w in water_levels):
            self.ax2.bar(x_coords, water_levels, alpha=0.5, color='blue', label='Вода', bottom=landscape)
            
        self.ax2.set_xlabel('Координата X')
        self.ax2.set_ylabel('Высота')
        self.ax2.set_title('Профиль ландшафта')
        self.ax2.grid(True, alpha=0.3)
        self.ax2.legend()
        
        # Обновление canvas
        self.canvas.draw()
        
    def clear_visualization(self):
        """Очистка визуализации"""
        self.ax1.clear()
        self.ax2.clear()
        self.canvas.draw()


def main():
    """Главная функция"""
    root = tk.Tk()
    app = WaterTrappingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
