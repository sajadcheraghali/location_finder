# network_server.py
import socket
import threading
import json
from datetime import datetime


class NetworkServer:
    def __init__(self, port=1414, callback=None):
        self.port = port
        self.callback = callback
        self.server_socket = None
        self.running = False
        self.server_thread = None
    
    def start(self):
        """Start the server"""
        self.running = True
        self.server_thread = threading.Thread(target=self._run_server, daemon=True)
        self.server_thread.start()
        return True
    
    def _run_server(self):
        """Run the server in a separate thread"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind(('0.0.0.0', self.port))
            self.server_socket.listen(5)
            print(f"✅ TCP server started on port {self.port}")
            
            while self.running:
                client_socket, addr = self.server_socket.accept()
                print(f"🔗 New connection from {addr}")
                
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_socket, addr),
                    daemon=True
                )
                client_thread.start()
                
        except Exception as e:
            print(f"❌ Server error: {e}")
    
    def _handle_client(self, client_socket, addr):
        """Handle a connected client"""
        try:
            data = client_socket.recv(1024).decode('utf-8')
            if data:
                print(f"📩 Received data from {addr}: {data[:50]}...")
                
                try:
                    position_data = json.loads(data)
                    lat = position_data.get('latitude')
                    lon = position_data.get('longitude')
                    
                    if lat is not None and lon is not None:
                        # invoke the callback with the position data
                        if self.callback:
                            self.callback(lat, lon, position_data)
                        
                        response = {
                            'status': 'success',
                            'message': 'Position received',
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                    else:
                        response = {'status': 'error', 'message': 'Invalid data'}
                    
                    client_socket.send(json.dumps(response).encode('utf-8'))
                    
                except json.JSONDecodeError:
                    response = {'status': 'error', 'message': 'Invalid JSON format'}
                    client_socket.send(json.dumps(response).encode('utf-8'))
                
        except Exception as e:
            print(f"❌ Error processing client {addr}: {e}")
        finally:
            client_socket.close()
    
    def stop(self):
        """Stop the server"""
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        print("TCP server stopped")