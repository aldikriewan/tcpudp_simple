import socket
import tkinter as tk
from tkinter import messagebox, ttk

# --- KONFIGURASI ---
UDP_IP = "127.0.0.1"
UDP_PORT = 5001

class UDPClientGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("UDP Attendance - Classroom")
        self.root.geometry("400x300")
        self.root.resizable(False, False)

        # Style
        style = ttk.Style()
        style.configure("TButton", padding=5)
        style.configure("TLabel", font=("Arial", 10))

        # Main Frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Judul
        ttk.Label(main_frame, text="Presensi Mahasiswa (UDP)", font=("Arial", 14, "bold")).pack(pady=(0, 20))

        # Username Input
        ttk.Label(main_frame, text="Username:").pack(anchor=tk.W)
        self.username_entry = ttk.Entry(main_frame, width=40)
        self.username_entry.pack(pady=(0, 15))

        # Status Dropdown
        ttk.Label(main_frame, text="Pilih Status Kehadiran:").pack(anchor=tk.W)
        self.status_var = tk.StringVar()
        self.status_combo = ttk.Combobox(main_frame, textvariable=self.status_var, state="readonly", width=37)
        self.status_combo['values'] = ("Hadir", "Izin", "Sakit", "Absen")
        self.status_combo.current(0)
        self.status_combo.pack(pady=(0, 20))

        # Send Button
        self.send_btn = ttk.Button(main_frame, text="Kirim Presensi", command=self.send_data)
        self.send_btn.pack(fill=tk.X)

        # Footer
        ttk.Label(main_frame, text="Status: Ready", font=("Arial", 8), foreground="gray").pack(side=tk.BOTTOM, pady=(10, 0))

    def send_data(self):
        username = self.username_entry.get().strip()
        status = self.status_var.get()

        if not username:
            messagebox.showerror("Error", "Username harus diisi!")
            return

        # Format pesan: username:status
        full_message = f"{username}:{status}"
        
        # Inisialisasi socket dengan timeout pendek untuk deteksi dasar
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(2.0) # Set timeout 2 detik

        try:
            # Karena UDP connectionless, sendto tidak akan error meskipun server mati.
            # Namun, pada beberapa sistem (seperti Windows), jika server di localhost mati,
            # pengiriman berikutnya atau percobaan recv mungkin akan memicu error ICMP.
            sock.sendto(full_message.encode('utf-8'), (UDP_IP, UDP_PORT))
            
            # Opsional: Kita bisa mencoba menerima konfirmasi kecil jika server diatur untuk itu,
            # tapi untuk tugas ini, kita cukup pastikan socket tidak crash dan beri notifikasi.
            messagebox.showinfo("Berhasil", f"Presensi '{status}' telah dikirim ke alamat server.\n\nCatatan: Pastikan Server UDP sudah aktif untuk mencatat data ini.")
            
        except socket.error as e:
            messagebox.showerror("Network Error", f"Gagal menjangkau server: {e}\nPastikan Server UDP sudah dijalankan.")
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
        finally:
            sock.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = UDPClientGUI(root)
    root.mainloop()
