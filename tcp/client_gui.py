import socket
import threading
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from PIL import Image, ImageTk # Membutuhkan: pip install Pillow
import os

# --- KONFIGURASI ---
TCP_IP = "127.0.0.1"
TCP_PORT = 5002

class TCPClientGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Classroom Discussion (TCP)")
        self.root.geometry("600x700")
        self.sock = None
        self.username = ""
        self.images = [] # Untuk mencegah Garbage Collection pada gambar Tkinter

        # UI Setup
        self.setup_login_ui()

    def setup_login_ui(self):
        self.login_frame = ttk.Frame(self.root, padding="20")
        self.login_frame.pack(expand=True)

        ttk.Label(self.login_frame, text="Login Room Diskusi", font=("Arial", 14, "bold")).pack(pady=10)
        
        ttk.Label(self.login_frame, text="Username:").pack(anchor=tk.W)
        self.user_entry = ttk.Entry(self.login_frame, width=30)
        self.user_entry.pack(pady=5)

        ttk.Label(self.login_frame, text="Password:").pack(anchor=tk.W)
        self.pass_entry = ttk.Entry(self.login_frame, width=30, show="*")
        self.pass_entry.pack(pady=5)

        self.login_btn = ttk.Button(self.login_frame, text="Login", command=self.connect_to_server)
        self.login_btn.pack(pady=20, fill=tk.X)

    def setup_chat_ui(self):
        self.login_frame.destroy()
        
        self.chat_frame = ttk.Frame(self.root, padding="10")
        self.chat_frame.pack(fill=tk.BOTH, expand=True)

        # Header: Login as [username]
        header_frame = ttk.Frame(self.chat_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame, text=f"Logged in as: ", font=("Arial", 10)).pack(side=tk.LEFT)
        ttk.Label(header_frame, text=self.username, font=("Arial", 10, "bold"), foreground="blue").pack(side=tk.LEFT)

        # Chat Area
        self.chat_area = tk.Text(self.chat_frame, state='disabled', wrap='word', height=20)
        self.chat_area.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.chat_area, command=self.chat_area.yview)
        self.chat_area['yscrollcommand'] = scrollbar.set

        # Input Area
        input_frame = ttk.Frame(self.chat_frame)
        input_frame.pack(fill=tk.X)

        self.msg_entry = ttk.Entry(input_frame)
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.msg_entry.bind("<Return>", lambda e: self.send_message())

        send_btn = ttk.Button(input_frame, text="Kirim", command=self.send_message)
        send_btn.pack(side=tk.LEFT)

        # Tool Area (File & List)
        tool_frame = ttk.Frame(self.chat_frame, padding="5")
        tool_frame.pack(fill=tk.X)

        ttk.Button(tool_frame, text="Kirim File/Gambar", command=self.upload_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(tool_frame, text="List User", command=lambda: self.sock.send("/list".encode('utf-8'))).pack(side=tk.LEFT, padx=2)
        ttk.Button(tool_frame, text="Help", command=lambda: self.sock.send("/help".encode('utf-8'))).pack(side=tk.LEFT, padx=2)

    def connect_to_server(self):
        user = self.user_entry.get().strip()
        pw = self.pass_entry.get().strip()

        if not user or not pw:
            messagebox.showerror("Error", "Isi username dan password!")
            return

        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((TCP_IP, TCP_PORT))
            
            # Auth Protocol
            resp = self.sock.recv(1024).decode('utf-8')
            if resp == "AUTH_REQ":
                self.sock.send(f"{user}:{pw}".encode('utf-8'))
                auth_status = self.sock.recv(1024).decode('utf-8')
                
                if auth_status == "AUTH_SUCCESS":
                    self.username = user
                    self.setup_chat_ui()
                    threading.Thread(target=self.receive_messages, daemon=True).start()
                else:
                    messagebox.showerror("Error", "Login Gagal! Cek kembali akun Anda.")
                    self.sock.close()
        except Exception as e:
            messagebox.showerror("Error", f"Koneksi Gagal: {e}")

    def display_image(self, filepath):
        """Menampilkan pratinjau gambar di area chat."""
        try:
            img = Image.open(filepath)
            # Resize agar muat di chat (thumbnail)
            img.thumbnail((200, 200))
            photo = ImageTk.PhotoImage(img)
            self.images.append(photo) # Simpan referensi agar tidak hilang

            self.chat_area.configure(state='normal')
            self.chat_area.image_create(tk.END, image=photo)
            self.chat_area.insert(tk.END, "\n")
            self.chat_area.configure(state='disabled')
            self.chat_area.see(tk.END)
        except Exception as e:
            print(f"Gagal menampilkan gambar: {e}")

    def receive_messages(self):
        while True:
            try:
                msg = self.sock.recv(1024).decode('utf-8')
                if not msg: break
                
                self.chat_area.configure(state='normal')
                self.chat_area.insert(tk.END, msg + "\n")
                
                # Jika sistem mendeteksi ada file gambar yang baru saja diunggah
                if "[SYSTEM]" in msg and "mengunggah file:" in msg:
                    filename = msg.split(":")[-1].strip()
                    # Cek apakah file adalah gambar
                    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                        # Tunggu sebentar agar server selesai menulis file
                        # (Dalam sistem nyata, kita butuh sinkronisasi yang lebih baik)
                        filepath = os.path.join("uploads", filename)
                        # Karena ini client, dia mungkin tidak punya akses ke folder uploads server
                        # KECUALI dia dijalankan di mesin yang sama (localhost)
                        if os.path.exists(filepath):
                            self.root.after(500, lambda f=filepath: self.display_image(f))

                self.chat_area.configure(state='disabled')
                self.chat_area.see(tk.END)
            except:
                break

    def send_message(self):
        msg = self.msg_entry.get().strip()
        if msg:
            if msg == "/exit":
                self.root.quit()
            else:
                self.sock.send(msg.encode('utf-8'))
                self.msg_entry.delete(0, tk.END)

    def upload_file(self):
        filepath = filedialog.askopenfilename()
        if not filepath: return
        
        try:
            self.sock.send("/file".encode('utf-8'))
            # Tunggu konfirmasi READY_TO_RECEIVE (sederhana)
            # (Note: Dalam threading, recv harus hati-hati agar tidak rebutan dengan receive_messages)
            
            filename = os.path.basename(filepath)
            filesize = os.path.getsize(filepath)
            self.sock.send(f"{filename}:{filesize}".encode('utf-8'))
            
            with open(filepath, "rb") as f:
                while True:
                    chunk = f.read(4096)
                    if not chunk: break
                    self.sock.sendall(chunk)
            
            messagebox.showinfo("Sukses", f"File {filename} berhasil dikirim!")
            
            # Tampilkan pratinjau lokal untuk pengirim
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                self.display_image(filepath)
                
        except Exception as e:
            messagebox.showerror("Error", f"Gagal kirim file: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = TCPClientGUI(root)
    root.mainloop()
