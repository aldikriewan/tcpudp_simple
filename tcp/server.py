import socket
import threading
import os

# --- KONFIGURASI SERVER ---
TCP_IP = "127.0.0.1"
TCP_PORT = 5002
UPLOAD_DIR = "uploads"

# Database user sederhana (username: password)
USERS = {
    "admin": "admin123",
    "mahasiswa1": "lulus2026",
    "mahasiswa2": "semangat"
}

# Menyimpan koneksi client yang aktif {username: socket_connection}
clients = {}

def handle_client(conn, addr):
    """
    Menangani komunikasi individu dengan client.
    Meliputi proses autentikasi, chat, dan penanganan perintah.
    """
    print(f"[+] Koneksi baru dari {addr}")
    username = None
    
    try:
        # --- PROSES AUTENTIKASI ---
        conn.send("AUTH_REQ".encode('utf-8'))
        auth_data = conn.recv(1024).decode('utf-8')
        
        if ":" in auth_data:
            u, p = auth_data.split(":", 1)
            if USERS.get(u) == p:
                username = u
                clients[username] = conn
                conn.send("AUTH_SUCCESS".encode('utf-8'))
                broadcast(f"[SYSTEM] {username} bergabung ke kelas.")
            else:
                conn.send("AUTH_FAIL".encode('utf-8'))
                conn.close()
                return
        else:
            conn.close()
            return

        # --- LOOP KOMUNIKASI UTAMA ---
        while True:
            try:
                data = conn.recv(1024)
                if not data: break
                
                msg = data.decode('utf-8')

                # Cek jika pesan adalah perintah (dimulai dengan '/')
                if msg.startswith("/"):
                    handle_command(username, conn, msg)
                else:
                    broadcast(f"{username}: {msg}")
            except ConnectionResetError:
                break

    except Exception as e:
        print(f"[!] Error handling client {addr}: {e}")
    finally:
        # Cleanup saat client disconnect
        if username and username in clients:
            del clients[username]
            broadcast(f"[SYSTEM] {username} meninggalkan kelas.")
        conn.close()
        print(f"[-] Koneksi ditutup untuk {addr}")

def handle_command(username, conn, msg):
    """
    Memproses perintah khusus dari client (Command-based system).
    """
    parts = msg.split(" ", 1)
    cmd = parts[0].lower()

    if cmd == "/list":
        # Menampilkan daftar user online
        user_list = ", ".join(clients.keys())
        conn.send(f"[SYSTEM] User aktif: {user_list}".encode('utf-8'))
    
    elif cmd == "/file":
        # Protokol sederhana pengiriman file
        try:
            conn.send("READY_TO_RECEIVE".encode('utf-8'))
            file_info = conn.recv(1024).decode('utf-8')
            
            if ":" not in file_info: return
            
            filename, filesize = file_info.split(":")
            filesize = int(filesize)
            
            filepath = os.path.join(UPLOAD_DIR, filename)
            
            # Menerima stream file byte demi byte
            with open(filepath, "wb") as f:
                remaining = filesize
                while remaining > 0:
                    chunk = conn.recv(min(remaining, 4096))
                    if not chunk: break
                    f.write(chunk)
                    remaining -= len(chunk)
            
            broadcast(f"[SYSTEM] {username} mengunggah file: {filename}")
            conn.send("UPLOAD_COMPLETE".encode('utf-8'))
        except Exception as e:
            conn.send(f"[ERROR] Gagal mengirim file: {e}".encode('utf-8'))
    
    elif cmd == "/help":
        help_text = "[SYSTEM] Command: /list (daftar user), /file (kirim file), /exit"
        conn.send(help_text.encode('utf-8'))

def broadcast(message):
    """
    Mengirim pesan ke semua client yang sedang terhubung.
    """
    print(message)
    # Gunakan list keys untuk menghindari error jika dictionary berubah saat iterasi
    for user in list(clients.keys()):
        try:
            clients[user].send(message.encode('utf-8'))
        except:
            # Jika gagal kirim, mungkin client sudah disconnect
            pass

def start_server():
    """
    Inisialisasi server TCP dan mendengarkan koneksi masuk.
    """
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

    # Inisialisasi socket TCP (SOCK_STREAM)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Mengizinkan bind ulang port yang sama jika server restart cepat
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((TCP_IP, TCP_PORT))
    except Exception as e:
        print(f"[ERROR] Bind gagal: {e}")
        return

    server.listen(5)
    print(f"=== TCP DISCUSSION SERVER ===")
    print(f"Berjalan di {TCP_IP}:{TCP_PORT}")
    print("Menunggu koneksi...\n")
    
    try:
        while True:
            conn, addr = server.accept()
            # Setiap client ditangani oleh thread baru agar tidak blocking
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.daemon = True # Thread akan berhenti jika main program berhenti
            thread.start()
    except KeyboardInterrupt:
        print("\n[INFO] Server dimatikan.")
    finally:
        server.close()

if __name__ == "__main__":
    start_server()
