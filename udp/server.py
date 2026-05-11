import socket
import datetime
import os

# --- KONFIGURASI SERVER ---
UDP_IP = "127.0.0.1"
UDP_PORT = 5001
LOG_FILE = "attendance.log"

def start_server():
    """
    Menjalankan server UDP untuk menerima absensi atau jawaban poll.
    Fitur: Multi-client (stateless), Logging ke file, Validasi input.
    """
    # Inisialisasi socket UDP (SOCK_DGRAM)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    try:
        sock.bind((UDP_IP, UDP_PORT))
    except Exception as e:
        print(f"[ERROR] Gagal melakukan bind: {e}")
        return
    
    print(f"=== UDP CLASSROOM SERVER ===")
    print(f"Berjalan di {UDP_IP}:{UDP_PORT}")
    print("Menunggu absensi/poll dari mahasiswa...")
    print("Tekan Ctrl+C untuk berhenti.\n")

    while True:
        try:
            # Menerima data dari client (buffer size 1024 bytes)
            data, addr = sock.recvfrom(1024)
            message = data.decode('utf-8')

            # --- VALIDASI INPUT ---
            # Format yang diharapkan: "username:pesan"
            if ":" not in message:
                print(f"[WARN] Format pesan tidak valid dari {addr}: {message}")
                continue

            username, response = message.split(":", 1)
            username = username.strip()
            response = response.strip()

            if not username or not response:
                print(f"[WARN] Data kosong diterima dari {addr}")
                continue

            # --- LOGGING KE FILE ---
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{timestamp}] {username}: {response} (IP: {addr[0]})\n"
            
            try:
                with open(LOG_FILE, "a") as f:
                    f.write(log_entry)
            except IOError as e:
                print(f"[ERROR] Gagal menulis ke log: {e}")

            # Output informatif di CLI
            print(f"[LOG] {username} -> {response}")

        except KeyboardInterrupt:
            print("\n[INFO] Server dimatikan oleh admin.")
            break
        except Exception as e:
            print(f"[ERROR] Terjadi kesalahan: {e}")

if __name__ == "__main__":
    start_server()
