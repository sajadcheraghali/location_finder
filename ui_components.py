# ui_components.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import random


class LoginPanel:
    def __init__(self, parent, on_login, on_register):
        self.frame = ttk.Frame(parent)
        self.on_login = on_login
        self.on_register = on_register
        
        ttk.Label(self.frame, text="کاربری:").pack(side=tk.LEFT, padx=2)
        self.username_entry = ttk.Entry(self.frame, width=12)
        self.username_entry.pack(side=tk.LEFT, padx=2)
        self.username_entry.insert(0, "admin")
        
        ttk.Label(self.frame, text="رمز:").pack(side=tk.LEFT, padx=2)
        self.password_entry = ttk.Entry(self.frame, width=12, show="*")
        self.password_entry.pack(side=tk.LEFT, padx=2)
        self.password_entry.insert(0, "admin123")
        
        ttk.Button(self.frame, text="ورود", command=self.login, width=8).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.frame, text="ثبت نام", command=on_register, width=8).pack(side=tk.LEFT, padx=2)
    
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        self.on_login(username, password)
    
    def get_widget(self):
        return self.frame

class UserInfoPanel:
    def __init__(self, parent, username, on_logout, on_history):
        self.frame = ttk.LabelFrame(parent, text="👤 اطلاعات کاربر", padding=10)
        
        self.user_label = tk.Label(
            self.frame,
            text=f"کاربر: {username}",
            font=('Tahoma', 10, 'bold'),
            fg='darkgreen'
        )
        self.user_label.pack()
        
        ttk.Button(self.frame, text="خروج", command=on_logout, width=15).pack(pady=5)
        ttk.Button(self.frame, text="تاریخچه", command=on_history, width=15).pack(pady=5)
    
    def get_widget(self):
        return self.frame

class PositionInfoPanel:
    def __init__(self, parent):
        self.frame = ttk.LabelFrame(parent, text="📍 اطلاعات موقعیت", padding=10)
        
        self.position_label = tk.Label(
            self.frame,
            text="در انتظار دریافت موقعیت...",
            font=('Tahoma', 9),
            fg='darkblue',
            justify=tk.LEFT
        )
        self.position_label.pack(anchor=tk.W, pady=2)
        
        self.region_label = tk.Label(
            self.frame,
            text="منطقه: نامشخص",
            font=('Tahoma', 9),
            fg='darkred',
            justify=tk.LEFT
        )
        self.region_label.pack(anchor=tk.W, pady=2)
        
        self.time_label = tk.Label(
            self.frame,
            text="زمان: ---",
            font=('Tahoma', 9),
            fg='purple',
            justify=tk.LEFT
        )
        self.time_label.pack(anchor=tk.W, pady=2)
    
    def update_position(self, lat, lon, region=None):
        self.position_label.config(text=f"📍 عرض: {lat:.6f}, طول: {lon:.6f}")
        self.region_label.config(text=f"منطقه: {region or 'عمومی'}")
        self.time_label.config(text=f"زمان: {datetime.now().strftime('%H:%M:%S')}")
    
    def get_widget(self):
        return self.frame

class SimpleMapCanvas:
    def __init__(self, parent):
        self.canvas = tk.Canvas(parent, bg='#f0f8ff', highlightthickness=1, highlightbackground='gray')
        self.positions = []
        self.regions = []
    
    def draw_map(self):
        """رسم نقشه ساده"""
        self.canvas.delete("all")
        
        width = self.canvas.winfo_width() or 500
        height = self.canvas.winfo_height() or 400
        
        if width < 100 or height < 100:
            width, height = 500, 400
        
        # عنوان
        self.canvas.create_text(
            width/2, 20,
            text="نقشه تهران - سیستم ردیابی",
            font=('Tahoma', 12, 'bold'),
            fill='navy'
        )
        
        if not self.positions:
            # پیام زمانی که موقعیتی نیست
            self.canvas.create_text(
                width/2, height/2,
                text="هنوز موقعیتی دریافت نشده",
                font=('Tahoma', 11),
                fill='gray'
            )
            return
        
        # مختصات تهران
        min_lat, max_lat = 35.60, 35.80
        min_lon, max_lon = 51.25, 51.60
        
        margin = 50
        map_width = width - 2 * margin
        map_height = height - 2 * margin
        
        def convert(lat, lon):
            x = margin + (lon - min_lon) / (max_lon - min_lon) * map_width
            y = margin + (1 - (lat - min_lat) / (max_lat - min_lat)) * map_height
            return x, y
        
        # رسم مسیر (خط سبز)
        if len(self.positions) > 1:
            points = []
            for pos in self.positions:
                x, y = convert(pos[0], pos[1])
                points.extend([x, y])
            
            self.canvas.create_line(
                *points,
                fill='#00ff00',
                width=2,
                dash=(10, 5)
            )
        
        # رسم موقعیت‌ها
        for i, pos in enumerate(self.positions):
            x, y = convert(pos[0], pos[1])
            
            is_last = i == len(self.positions) - 1
            color = 'red' if is_last else 'blue'
            size = 8 if is_last else 6
            
            self.canvas.create_oval(
                x-size, y-size, x+size, y+size,
                fill=color,
                outline='black',
                width=1
            )
    
    def add_position(self, lat, lon, region=None):
        """افزودن موقعیت جدید"""
        self.positions.append((lat, lon, region))
        if len(self.positions) > 10:
            self.positions.pop(0)
        self.draw_map()
    
    def clear_positions(self):
        """پاک کردن همه موقعیت‌ها"""
        self.positions.clear()
        self.draw_map()
    
    def get_widget(self):
        return self.canvas