# UI Connect Keeper

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)

Aplikasi desktop sederhana untuk menjaga koneksi internet di jaringan WiFi HotSpot Universitas Indonesia (UI) agar tetap stabil dengan melakukan login ulang ke SSO UI secara otomatis.



## 🎯 Latar Belakang

Sesi login pada jaringan HotSpot UI seringkali terputus (timeout), terutama saat komputer diakses dari jarak jauh (misalnya, melalui AnyDesk). UI Connect Keeper dibuat untuk mengatasi masalah ini dengan memantau koneksi secara aktif dan melakukan login ulang secara otomatis di latar belakang.

## ✨ Fitur Utama

-   **Auto Login**: Secara otomatis melakukan login ulang jika koneksi terputus.
-   **Antarmuka Grafis (GUI)**: Dilengkapi dengan GUI sederhana untuk memasukkan kredensial serta tombol Start/Stop.
-   **Dukungan Multi-Browser**: Dapat berjalan menggunakan Chrome atau Edge.
-   **Log Aktivitas**: Menampilkan semua proses yang berjalan secara real-time.
-   **Aman**: Tidak menyimpan username atau password. Kredensial hanya digunakan di memori selama aplikasi berjalan.
-   **Standalone**: Dibuat sebagai satu file `.exe` yang portabel.

## 🛠️ Cara Penggunaan

1.  **Unduh Rilis Terbaru**: Ambil file `UI_Connect_Keeper.exe` dari halaman **Releases** di repositori ini.
2.  **Jalankan Aplikasi**: Cukup jalankan file `.exe` tersebut. Tidak perlu instalasi.
3.  **Pilih Browser** dan masukkan **Username** serta **Password** SSO UI Anda.
4.  Klik **Start**.

### Catatan Penting Mengenai WebDriver

Aplikasi `.exe` ini sudah menyertakan WebDriver berikut:
-   **ChromeDriver:** `140.0.7339.207` (untuk Windows 64-bit)
-   **MSEdgeDriver:** `140.0.3485.94` (untuk Windows x64)

Jika versi browser di komputer Anda berbeda, Anda mungkin akan mengalami error.

**Solusi:**
1.  Periksa versi browser Anda (Chrome/Edge).
2.  Unduh WebDriver yang versinya **sama persis** dari situs resminya:
    -   [ChromeDriver Downloads](https://googlechromelabs.github.io/chrome-for-testing/)
    -   [Microsoft Edge Driver Downloads](https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/)
3.  **Ganti file yang ada**: Letakkan `chromedriver.exe` atau `msedgedriver.exe` yang baru Anda unduh di **folder yang sama** dengan `UI_Connect_Keeper.exe` untuk menggantikan file yang lama.

## 📄 Lisensi

Proyek ini dilisensikan di bawah **MIT License**.

---
Dibuat oleh **Fauzan**. Sebagian besar kode dan logika aplikasi ini dikembangkan dengan bantuan AI (Google Gemini).
