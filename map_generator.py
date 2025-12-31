# map_generator.py
import json
import os
import webbrowser

class MapGenerator:
    def __init__(self):
        self.map_files = []
    
    def create_simple_live_map(self, positions, regions):
        """ایجاد نقشه ساده با کادرهای منطقه و مسیر حرکت"""
        
        html = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>نقشه زنده تهران</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        * { margin: 0; padding: 0; }
        body { font-family: Tahoma, Arial; }
        #map { width: 100vw; height: 100vh; }
        .region-box { 
            position: absolute; 
            border: 3px solid; 
            pointer-events: none; 
            z-index: 500;
            background: transparent;
        }
        .region-label {
            position: absolute;
            background: rgba(0,0,0,0.7);
            color: white;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            pointer-events: none;
            z-index: 501;
        }
        .info-panel {
            position: absolute;
            top: 10px;
            right: 10px;
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            z-index: 1000;
            max-width: 300px;
        }
    </style>
</head>
<body>
    <div id="map"></div>
    
    <div class="info-panel">
        <h3 style="margin-bottom: 10px; color: #2c3e50;">📍 نقشه زنده تهران</h3>
        <div id="current-info">
            <p>در انتظار دریافت موقعیت...</p>
        </div>
        <div style="margin-top: 10px; font-size: 12px; color: #666;">
            <p>🔴 موقعیت فعلی</p>
            <p>🔵 موقعیت‌های قبلی</p>
            <p>🟢 مسیر حرکت</p>
            <p>🟡 مناطق تحت نظارت</p>
        </div>
    </div>

    <script>
        // داده‌های نقشه
        const mapData = {
            positions: ''' + json.dumps([{"lat": p[0], "lon": p[1], "region": p[2] if len(p) > 2 else None} for p in positions], ensure_ascii=False) + ''',
            regions: ''' + json.dumps([{
                "name": r[1],
                "min_lat": r[2],
                "max_lat": r[3],
                "min_lon": r[4],
                "max_lon": r[5],
                "desc": r[6]
            } for r in regions], ensure_ascii=False) + '''
        };

        // ایجاد نقشه
        const map = L.map('map').setView([35.6892, 51.3890], 12);
        
        // اضافه کردن لایه نقشه
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap',
            maxZoom: 18
        }).addTo(map);

        // رنگ‌های مناطق
        const regionColors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6'];

        // اضافه کردن مناطق
        mapData.regions.forEach((region, index) => {
            // کادر منطقه
            const bounds = [[region.min_lat, region.min_lon], [region.max_lat, region.max_lon]];
            const color = regionColors[index % regionColors.length];
            
            L.rectangle(bounds, {
                color: color,
                fillColor: color,
                fillOpacity: 0.1,
                weight: 3,
                dashArray: '5, 5'
            }).addTo(map).bindPopup(`<b>${region.name}</b><br>${region.desc}`);

            // برچسب منطقه
            const centerLat = (region.min_lat + region.max_lat) / 2;
            const centerLon = (region.min_lon + region.max_lon) / 2;
            
            L.marker([centerLat, centerLon], {
                icon: L.divIcon({
                    html: `<div style="
                        background: ${color};
                        color: white;
                        padding: 4px 8px;
                        border-radius: 12px;
                        font-size: 11px;
                        font-weight: bold;
                        border: 2px solid white;
                    ">${region.name}</div>`,
                    iconSize: [100, 30]
                })
            }).addTo(map);
        });

        // اضافه کردن موقعیت‌ها
        let currentMarker = null;
        let pathLine = null;
        
        if (mapData.positions.length > 0) {
            // ایجاد خط مسیر (سبز)
            const latLngs = mapData.positions.map(p => [p.lat, p.lon]);
            pathLine = L.polyline(latLngs, {
                color: '#27ae60',
                weight: 4,
                opacity: 0.8
            }).addTo(map);

            // اضافه کردن مارکرها
            mapData.positions.forEach((pos, index) => {
                const isCurrent = index === mapData.positions.length - 1;
                const color = isCurrent ? '#e74c3c' : '#3498db';
                const iconSize = isCurrent ? [20, 20] : [15, 15];
                
                const marker = L.circleMarker([pos.lat, pos.lon], {
                    radius: isCurrent ? 10 : 6,
                    fillColor: color,
                    color: '#fff',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.8
                }).addTo(map);
                
                marker.bindPopup(`
                    <div style="padding: 10px;">
                        <strong>${isCurrent ? '📍 موقعیت فعلی' : `📍 موقعیت ${index + 1}`}</strong><br>
                        عرض: ${pos.lat.toFixed(6)}<br>
                        طول: ${pos.lon.toFixed(6)}<br>
                        منطقه: ${pos.region || 'عمومی'}
                    </div>
                `);

                if (isCurrent) {
                    currentMarker = marker;
                    marker.openPopup();
                    map.setView([pos.lat, pos.lon], 14);
                    
                    // به‌روزرسانی اطلاعات فعلی
                    document.getElementById('current-info').innerHTML = `
                        <p><strong>موقعیت فعلی:</strong></p>
                        <p>عرض: ${pos.lat.toFixed(6)}</p>
                        <p>طول: ${pos.lon.toFixed(6)}</p>
                        <p>منطقه: ${pos.region || 'عمومی'}</p>
                    `;
                }
            });
        }

        // تابع WebSocket برای دریافت موقعیت‌های جدید
        function setupWebSocket() {
            // در اینجا می‌توانید WebSocket را برای دریافت زنده موقعیت‌ها پیاده‌سازی کنید
            console.log('WebSocket آماده است برای دریافت موقعیت‌های جدید');
            
            // شبیه‌سازی دریافت موقعیت جدید
            setTimeout(() => {
                // این کد فقط برای نمایش است
                // در حالت واقعی باید از WebSocket استفاده کنید
                console.log('منتظر دریافت موقعیت جدید...');
            }, 1000);
        }

        // راه‌اندازی WebSocket
        setupWebSocket();

        // به‌روزرسانی اندازه نقشه
        window.addEventListener('resize', () => {
            map.invalidateSize();
        });
    </script>
</body>
</html>'''
        
        return html
    
    def create_and_open_map(self, positions, regions, filename='tehran_map.html'):
        """ایجاد و باز کردن نقشه در مرورگر"""
        try:
            # حذف فایل‌های قبلی
            for file_path in self.map_files:
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except:
                    pass
            
            # ایجاد محتوای HTML
            html_content = self.create_simple_live_map(positions, regions)
            
            # ذخیره فایل
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            map_path = os.path.abspath(filename)
            self.map_files.append(map_path)
            
            # باز کردن در مرورگر
            webbrowser.open(f'file://{map_path}')
            
            return True, f"نقشه در {map_path} ایجاد شد"
        
        except Exception as e:
            return False, f"خطا: {str(e)}"
    
    def update_map(self, positions, regions, filename='tehran_map.html'):
        """به‌روزرسانی نقشه با داده‌های جدید"""
        return self.create_and_open_map(positions, regions, filename)
    
    def cleanup(self):
        """پاک کردن فایل‌های موقتی"""
        for file_path in self.map_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
        self.map_files = []