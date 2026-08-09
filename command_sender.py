import socket
import time
import urllib.request

class CommandSender:
    """
    Wi-Fi Communication interface for sending ASCII control commands
    to an ESP32 / ESP8266 / Raspberry Pi robot car over Wi-Fi (UDP / TCP / HTTP).
    
    Includes automatic fallback to Simulation Mode if the Wi-Fi IP is unreachable.
    """
    def __init__(self, host="192.168.4.1", port=8888, protocol="UDP"):
        """
        :param host: IP address of the Car's Wi-Fi module
        :param port: Target network port
        :param protocol: "UDP" , "TCP", or "HTTP"
        """
        self.host = host
        self.port = port
        self.protocol = protocol.upper()
        self.sock = None
        self.is_connected = False
        self.last_cmd = None

        self.connect()

    def connect(self):
        """Initializes Wi-Fi socket connection or verifies target host availability."""
        print(f"Connecting to Car Wi-Fi ({self.protocol}) at {self.host}:{self.port}...")

        if self.protocol == "UDP":
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self.sock.settimeout(1.0)
                # Send test handshake ping byte
                self.sock.sendto(b'S', (self.host, self.port))
                self.is_connected = True
                print(f"SUCCESS: UDP Socket target set to {self.host}:{self.port}")
            except Exception as e:
                print(f"Wi-Fi UDP connection warning: {e}")
                self.is_connected = False

        elif self.protocol == "TCP":
            try:    
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.settimeout(2.0)
                self.sock.connect((self.host, self.port))
                self.is_connected = True
                print(f"SUCCESS: Connected to Car TCP Server at {self.host}:{self.port}")
            except Exception as e:
                print(f"Wi-Fi TCP connection failed: {e}")
                self.is_connected = False

        elif self.protocol == "HTTP":
            try:
                url = f"http://{self.host}/control?cmd=S"
                req = urllib.request.Request(url, method='GET')
                with urllib.request.urlopen(req, timeout=2) as response:
                    if response.status == 200:
                        self.is_connected = True
                        print(f"SUCCESS: Connected to Car HTTP Server at {self.host}")
            except Exception as e:
                print(f"Wi-Fi HTTP connection failed: {e}")
                self.is_connected = False

        if not self.is_connected:
            print("--------------------------------------------------")
            print("WARNING: Car Wi-Fi module unreachable!")
            print(f"Target: {self.host}:{self.port} ({self.protocol})")
            print("Running software in SIMULATION MODE.")
            print("--------------------------------------------------")

    def send_command(self, cmd_char):
        """
        Sends single ASCII character command ('F', 'B', 'L', 'R', 'S') over Wi-Fi.
        """
        if cmd_char == self.last_cmd:
            return 

        self.last_cmd = cmd_char

        if self.is_connected and self.sock:
            try:
                if self.protocol == "UDP":
                    self.sock.sendto(cmd_char.encode('utf-8'), (self.host, self.port))
                    print(f"[WI-FI UDP SENT] -> '{cmd_char}' to {self.host}:{self.port}")

                elif self.protocol == "TCP":
                    self.sock.sendall(cmd_char.encode('utf-8'))
                    print(f"[WI-FI TCP SENT] -> '{cmd_char}' to {self.host}:{self.port}")

                elif self.protocol == "HTTP":
                    url = f"http://{self.host}/control?cmd={cmd_char}"
                    req = urllib.request.Request(url, method='GET')
                    urllib.request.urlopen(req, timeout=0.5)
                    print(f"[WI-FI HTTP SENT] -> '{cmd_char}' to {url}")

            except Exception as e:
                print(f"Wi-Fi transmission error: {e}. Falling back to simulation.")
                self.is_connected = False
        else:
            print(f"[SIMULATION MODE COMMAND] -> '{cmd_char}'")

    def close(self):
        """Safely sends STOP command and closes Wi-Fi sockets."""
        if self.is_connected:
            try:
                self.send_command('S')
                if self.sock:
                    self.sock.close()
                print("Wi-Fi connection closed cleanly.")
            except Exception as e:
                print(f"Error closing socket: {e}")
