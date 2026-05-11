# 🎓 Classroom Interactive Board (Socket Programming)

Aplikasi **Classroom Interactive Board** adalah sistem interaksi kelas berbasis jaringan yang mengimplementasikan protokol **UDP** (untuk presensi cepat) dan **TCP** (untuk diskusi real-time & transfer file). Proyek ini dirancang untuk mensimulasikan lingkungan kelas digital yang interaktif dengan antarmuka grafis (GUI).

---

## 📁 Struktur Proyek
```text
tugas/
├── tcp/
│   ├── server.py       # Server Diskusi (Multi-threaded TCP)
│   ├── client_gui.py   # Client Chat & File Transfer (GUI)
│   └── uploads/        # Folder penyimpanan file kiriman (Gambar & Dokumen)
├── udp/
│   ├── server.py       # Server Presensi (UDP)
│   ├── client_gui.py   # Client Presensi Dropdown (GUI)
│   └── attendance.log  # Log hasil presensi otomatis
├── .venv/              # Python Virtual Environment
└── README.md           # Dokumentasi Proyek
```

---

## 🛠️ Persiapan Lingkungan (Setup)

Proyek ini memerlukan **Python 3.10+** dan library **Pillow** untuk fitur preview gambar pada TCP Chat.

1. **Aktifkan Virtual Environment:**
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`

2. **Instal Dependensi (jika belum):**
   ```bash
   pip install Pillow
   ```

---

## 🚀 1. Fitur UDP: Sistem Presensi Mahasiswa
Digunakan untuk pengiriman data presensi secara cepat tanpa memerlukan koneksi tetap (*connectionless*).

*   **Fitur Utama:**
    *   **Dropdown Status:** Pilih Hadir, Izin, Sakit, atau Absen.
    *   **Logging:** Server menyimpan data secara otomatis ke `udp/attendance.log`.
    *   **Multi-Client:** Mendukung pengiriman dari banyak client secara bersamaan.
*   **Cara Menjalankan:**
    1. Jalankan Server: `python udp/server.py`
    2. Jalankan Client: `python udp/client_gui.py`

---

## 💬 2. Fitur TCP: Ruang Diskusi & Berbagi File
Menggunakan protokol *connection-oriented* untuk menjamin pengiriman pesan dan file yang andal.

*   **Fitur Utama:**
    *   **Sistem Autentikasi:** Login menggunakan username & password yang terdaftar di server.
        *   *Admin:* `admin` | `admin123`
        *   *Mahasiswa:* `mahasiswa1` | `lulus2026`
    *   **Chat Real-time:** Broadcast pesan ke seluruh user yang aktif.
    *   **File Transfer:** Mengirim file melalui file explorer.
    *   **Image Preview:** Gambar (.png, .jpg, .gif) yang dikirim akan muncul sebagai thumbnail di jendela chat.
*   **Cara Menjalankan:**
    1. Jalankan Server: `python tcp/server.py`
    2. Jalankan Client: `python tcp/client_gui.py`

---

## 📝 Detail Akun Terdaftar
| Username | Password | Role |
| :--- | :--- | :--- |
| `admin` | `admin123` | Administrator |
| `mahasiswa1` | `lulus2026` | Student |
| `mahasiswa2` | `semangat` | Student |

---

## ✅ Status Proyek
- [x] **UDP:** Server stateless, file logging, validasi input.
- [x] **TCP:** Multi-threading, sistem login, broadcast chat, transfer file, thumbnail gambar.
- [x] **GUI:** Menggunakan `tkinter` untuk pengalaman pengguna yang lebih baik.

---
**Developed by: Muhammad Fadhil Alwan Dikrie**  
