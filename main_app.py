# main_app.py
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# add module files path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Database
from map_generator import MapGenerator
from network_server import NetworkServer
from ui_components import LoginPanel, UserInfoPanel, PositionInfoPanel, SimpleMapCanvas

class TehranTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tehran Position Tracking System")
        self.root.geometry("1200x700")
        
        # modules
        self.db = Database()
        self.db.init_default_data()

        self.map_gen = MapGenerator()
        self.network_server = NetworkServer(port=1414, callback=self.on_position_received)
        
        self.current_user = None
        self.positions = []
        
        # UI setup
        self.setup_ui()
        
        # start network server
        self.network_server.start()
        
        # automatic updates
        self.update_display()
    
    def setup_ui(self):
        # main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # toolbar
        toolbar = ttk.Frame(main_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        # title
        title = tk.Label(
            toolbar,
            text="🗺️ Tehran Position Tracking System",
            font=('Tahoma', 14, 'bold'),
            fg='navy'
        )
        title.pack(side=tk.LEFT, padx=10)
        
        # login panel
        self.login_panel = LoginPanel(toolbar, self.login, self.show_register)
        self.login_panel.get_widget().pack(side=tk.RIGHT)
        
        self.user_info_panel = None
        
        # main panes
        paned = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)
        
        # left panel
        left_panel = ttk.Frame(paned, width=300)
        paned.add(left_panel)
        
        # right panel
        right_panel = ttk.Frame(paned)
        paned.add(right_panel)
        
        # build left and right panels
        self.create_left_panel(left_panel)
        self.create_right_panel(right_panel)
    
    def create_left_panel(self, parent):
        # position info panel
        self.position_panel = PositionInfoPanel(parent)
        self.position_panel.get_widget().pack(fill=tk.X, pady=(0, 10))
        
        # controls
        control_frame = ttk.LabelFrame(parent, text="🎮 Controls", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(control_frame, text="🔄 Generate Map in Browser", command=self.create_map, width=20).pack(pady=3)
        ttk.Button(control_frame, text="📍 Test Position", command=self.send_test_position, width=20).pack(pady=3)
        ttk.Button(control_frame, text="🗑️ Clear Positions", command=self.clear_positions, width=20).pack(pady=3)
        
        # stats
        stats_frame = ttk.LabelFrame(parent, text="📊 Statistics", padding=10)
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.stats_label = tk.Label(stats_frame, text="Positions received: 0", font=('Tahoma', 9))
        self.stats_label.pack(anchor=tk.W, pady=2)
        
        # monitored regions
        regions_frame = ttk.LabelFrame(parent, text="🗺️ Monitored Regions", padding=10)
        regions_frame.pack(fill=tk.BOTH, expand=True)
        
        regions_text = tk.Text(regions_frame, height=10, font=('Tahoma', 8))
        regions_text.pack(fill=tk.BOTH, expand=True)
        
        regions = self.db.get_special_regions()
        for region in regions:
            regions_text.insert(tk.END, f"• {region[1]}\n  {region[6]}\n\n")
        
        regions_text.config(state=tk.DISABLED)
    
    def create_right_panel(self, parent):
        # map area
        map_frame = ttk.LabelFrame(parent, text="🌍 Tehran Map", padding=10)
        map_frame.pack(fill=tk.BOTH, expand=True)
        
        self.map_canvas = SimpleMapCanvas(map_frame)
        self.map_canvas.get_widget().pack(fill=tk.BOTH, expand=True)
    
    def login(self, username, password):
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password")
            return
        
        success, result = self.db.authenticate_user(username, password)
        
        if success:
            self.current_user = result
            messagebox.showinfo("Success", f"Welcome {username}!")
            
            # update UI
            if self.user_info_panel:
                self.user_info_panel.get_widget().pack_forget()
            
            self.user_info_panel = UserInfoPanel(
                self.root, 
                username, 
                self.logout, 
                self.show_history
            )
            self.user_info_panel.get_widget().pack(fill=tk.X, padx=10, pady=5)

            self.login_panel.get_widget().pack_forget()
        else:
            messagebox.showerror("Error", result)
            
    
    def logout(self):
        if self.current_user:
            self.current_user = None
            if self.user_info_panel:
                self.user_info_panel.get_widget().pack_forget()
            self.login_panel.get_widget().pack(side=tk.RIGHT)
            messagebox.showinfo("Logged out", "You have been logged out successfully")
    
    def show_register(self):
        win = tk.Toplevel(self.root)
        win.title("Register")
        win.geometry("300x200")
        
        ttk.Label(win, text="Username:").pack(pady=5)
        username_entry = ttk.Entry(win, width=25)
        username_entry.pack(pady=5)
        
        ttk.Label(win, text="Password:").pack(pady=5)
        password_entry = ttk.Entry(win, width=25, show="*")
        password_entry.pack(pady=5)
        
        def register():
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            
            if not username or not password:
                messagebox.showerror("Error", "Please fill in all fields")
                return
            
            if len(username) < 3:
                messagebox.showerror("Error", "Username must be at least 3 characters")
                return
            
            success, message = self.db.register_user(username, password)
            
            if success:
                messagebox.showinfo("Success", message)
                win.destroy()
            else:
                messagebox.showerror("Error", message)
        
        ttk.Button(win, text="Register", command=register).pack(pady=15)
    
    def show_history(self):
        if not self.current_user:
            messagebox.showwarning("Warning", "Please log in first")
            return
        
        win = tk.Toplevel(self.root)
        win.title("Position History")
        win.geometry("700x400")
        
        text = tk.Text(win, font=('Courier', 9))
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        report = "Position History\n"
        report += "=" * 50 + "\n\n"
        
        locations = self.db.get_location_history(self.current_user['id'])
        for loc in locations:
            report += f"📍 Lat: {loc[1]:.6f}, Lon: {loc[2]:.6f}\n"
            report += f"   Region: {loc[3] or 'Public'}\n"
            report += f"   Time: {loc[4]}\n"
            report += "-" * 40 + "\n"
        
        text.insert(1.0, report)
        text.config(state=tk.DISABLED)
    
    def on_position_received(self, lat, lon, data):
        """Callback when a new position is received"""
        # check region
        region_info = self.db.check_region(lat, lon)
        region_name = region_info[0] if region_info else None
        
        # log to database
        if self.current_user and region_name:
            self.db.log_location(self.current_user['id'], lat, lon, region_name)
        
        # update on main thread
        self.root.after(0, self.add_position, lat, lon, region_name)
    
    def add_position(self, lat, lon, region=None):
        """Add a new position"""
        self.positions.append((lat, lon, region))
        if len(self.positions) > 10:
            self.positions.pop(0)
        
        # update displays
        self.position_panel.update_position(lat, lon, region)
        self.map_canvas.add_position(lat, lon, region)
        
        # show alert for special regions
        if region:
            messagebox.showwarning(
                "Monitored Region",
                f"📍 A person was detected in region '{region}'"
            )
    
    def create_map(self):
        """Create HTML map"""
        regions = self.db.get_special_regions()
        success, message = self.map_gen.create_and_open_map(self.positions, regions)
        
        if success:
            messagebox.showinfo("Success", "Map opened in browser")
        else:
            messagebox.showerror("Error", message)
    
    def send_test_position(self):
        """Send a test position"""
        import random
        lat = random.uniform(35.65, 35.75)
        lon = random.uniform(51.35, 51.45)
        
        self.add_position(lat, lon, "Test")
    
    def clear_positions(self):
        """Clear all positions"""
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all positions?"):
            self.positions.clear()
            self.map_canvas.clear_positions()
            messagebox.showinfo("Success", "All positions have been cleared")
    
    def update_display(self):
        """Update display"""
        self.stats_label.config(text=f"Positions received: {len(self.positions)}")
        self.root.after(1000, self.update_display)
    
    def on_closing(self):
        """On application closing"""
        self.network_server.stop()
        self.map_gen.cleanup()
        self.db.close()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = TehranTrackerApp(root)
    
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()