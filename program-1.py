# Program 1: client_position_generator.py
import socket
import json
import random
import time
import threading

def generate_random_tehran_location():
    """Generate a random location within Tehran bounds"""
    # Geographical bounds of Tehran
    tehran_bounds = {
        'min_lat': 35.60,
        'max_lat': 35.80,
        'min_lon': 51.25,
        'max_lon': 51.60
    }
    
    lat = random.uniform(tehran_bounds['min_lat'], tehran_bounds['max_lat'])
    lon = random.uniform(tehran_bounds['min_lon'], tehran_bounds['max_lon'])
    
    return {
        'latitude': round(lat, 6),
        'longitude': round(lon, 6),
        'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
        'source': 'Position Generator'
    }

def send_position(host='localhost', port=1414):
    """Send the position to the server"""
    position = generate_random_tehran_location()
    
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((host, port))
        
        # Send data as JSON
        data = json.dumps(position)
        client_socket.send(data.encode('utf-8'))
        
        # Receive response
        response = client_socket.recv(1024).decode('utf-8')
        print(f"Position sent: {position}")
        print(f"Server response: {response}")
        
        client_socket.close()
        return True
        
    except Exception as e:
        print(f"Error sending: {e}")
        return False

def continuous_position_sender(interval=5):
    """Continuously send position at specified intervals"""
    while True:
        send_position()
        time.sleep(interval)

def manual_position_sender():
    """Manual position sender"""
    print("Random Tehran Position Generator")
    print("=" * 40)
    
    while True:
        command = input("\nCommand (s: send, a: auto send, q: quit): ").lower()
        
        if command == 's':
            send_position()
        elif command == 'a':
            try:
                interval = int(input("Send interval (seconds): "))
                print(f"Starting auto-send every {interval} seconds (press Ctrl+C to stop)")
                continuous_position_sender(interval)
            except KeyboardInterrupt:
                print("Auto-send stopped")
            except ValueError:
                print("Please enter a number")
        elif command == 'q':
            print("Exiting program")
            break
        else:
            print("Invalid command")

if __name__ == "__main__":
    # For quick testing, you can use automatic mode
    # continuous_position_sender(interval=3)
    
    # Or manual mode
    manual_position_sender()