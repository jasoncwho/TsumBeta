import socket
import time
import subprocess

class SwipeExecutor:
    def __init__(self, serial, port=1080):
        self.adb_path = r"C:\LDPlayer\LDPlayer9\adb.exe"
        self.serial = serial
        self.port = port
        self.socket = None
        self._setup_monkey()

    def _setup_monkey(self):
        print(f"🧹 [Executor] Setting up Monkey for {self.serial}...")
        subprocess.run([self.adb_path, "-s", self.serial, "shell", "pkill", "-9", "monkey"], capture_output=True)
        subprocess.run([self.adb_path, "-s", self.serial, "forward", "--remove", f"tcp:{self.port}"], capture_output=True)
        subprocess.run([self.adb_path, "-s", self.serial, "forward", f"tcp:{self.port}", f"tcp:{self.port}"], check=True)
        subprocess.Popen([self.adb_path, "-s", self.serial, "shell", "monkey", "--port", str(self.port), "1"], 
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect(("127.0.0.1", self.port))
            print("✨ [Executor] Connection established.")
        except Exception as e:
            print(f"❌ [Executor] Connection failed: {e}")
            
    def tap(self, x, y):
        """Basic tap command."""
        self._send(f"tap {int(x)} {int(y)}")

    def fast_swipe(self, chain, tsum_name="Unknown"):
        if not self.socket: return
        try:
            self.socket.send(f"touch down {int(chain[0][0])} {int(chain[0][1])}\n".encode())
            for x, y in chain[1:]:
                self.socket.send(f"touch move {int(x)} {int(y)}\n".encode())
                time.sleep(0.008) # 放慢一點避免 10053 錯誤
            self.socket.send(f"touch up {int(chain[-1][0])} {int(chain[-1][1])}\n".encode())
            print(f"⚡ [Executor] Swiped {len(chain)} Tsums ({tsum_name})")
        except Exception as e:
            print(f"❌ [Executor] Swipe error: {e}")
            self._setup_monkey()
    
    def _send(self, msg):
        if self.socket:
            try:
                self.socket.send(f"{msg}\n".encode('utf-8'))
                # If a timeout happens here, the VM is busy processing
                return self.socket.recv(128) 
            except socket.timeout:
                print(f"⏳ VM is busy... waiting for response to '{msg}'")
                # Try one more receive before giving up
                try:
                    return self.socket.recv(128)
                except:
                    return None
            except Exception as e:
                print(f"⚠️ Communication Error: {e}")
                self.socket = None