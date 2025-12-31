# run.py
#!/usr/bin/env python3
"""
برنامه اصلی سیستم ردیابی موقعیت تهران
"""

import sys
import os

# بررسی وجود کتابخانه‌ها
try:
    import tkinter
    import folium
except ImportError as e:
    print(f"❌ کتابخانه مورد نیاز نصب نیست: {e}")
    print("لطفاً با دستور زیر نصب کنید:")
    print("pip install folium")
    input("برای خروج Enter را فشار دهید...")
    sys.exit(1)

# اجرای برنامه اصلی
if __name__ == "__main__":
    from main_app import main
    main()