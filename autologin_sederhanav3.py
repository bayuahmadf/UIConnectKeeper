import sys
import os
import time
import threading
import traceback
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

# --- FUNGSI BANTUAN ---
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- Import Selenium ---
try:
    from selenium import webdriver
    from selenium.common.exceptions import WebDriverException, NoSuchElementException, TimeoutException
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.edge.service import Service as EdgeService
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
except ImportError:
    messagebox.showerror("Error", "Library Selenium tidak ditemukan. Harap instal dengan 'pip install selenium'")
    exit()

# --- KONFIGURASI ---
CHROME_DRIVER_PATH = resource_path("chromedriver.exe")
EDGE_DRIVER_PATH = resource_path("msedgedriver.exe")
LOGIN_URL = "https://sso.ui.ac.id/cas/login"
CHECK_URL = "https://gw-hotspot.ui.ac.id/cas/gateway.php" # URL untuk tes koneksi
USERNAME_FIELD_ID = "username"
PASSWORD_FIELD_ID = "password"
LOGIN_BUTTON_XPATH = "//button[@type='submit']"
CHECK_INTERVAL = 1800 # 5 menit
# --- AKHIR KONFIGURASI ---

class AutoLoginThread(threading.Thread):
    def __init__(self, username, password, browser_choice, log_callback):
        super().__init__()
        self.username = username
        self.password = password
        self.browser_choice = browser_choice
        self.log = log_callback
        self.stop_event = threading.Event()
        self.driver = None

    def run(self):
        try:
            self.log(f"Mencoba inisialisasi browser {self.browser_choice}...")
            if self.browser_choice == "Chrome":
                options = webdriver.ChromeOptions()
                #ptions.add_argument("--headless")
                service = ChromeService(CHROME_DRIVER_PATH)
                self.driver = webdriver.Chrome(service=service, options=options)
            elif self.browser_choice == "Edge":
                options = webdriver.EdgeOptions()
                #options.add_argument("--headless")
                service = EdgeService(EDGE_DRIVER_PATH)
                self.driver = webdriver.Edge(service=service, options=options)
            
            self.log("Browser siap. Memulai siklus pemantauan.")

            while not self.stop_event.is_set():
                try:
                    # --- LOGIKA BARU: CEK KONEKSI DULU ---
                    self.log(f"Mengecek koneksi dengan mengakses {CHECK_URL}...")
                    self.driver.get(CHECK_URL)
                    self.stop_event.wait(5)
                    if self.stop_event.is_set(): break

                    # Jika dialihkan ke halaman login, baru lakukan login
                    if LOGIN_URL in self.driver.current_url:
                        self.log("Koneksi terputus. Mencoba login ulang...")
                        # Kembali ke halaman login untuk memastikan
                        self.driver.get(LOGIN_URL)
                        
                        self.log("Menunggu elemen login muncul...")
                        wait = WebDriverWait(self.driver, 20)
                        
                        username_field = wait.until(EC.presence_of_element_located((By.ID, USERNAME_FIELD_ID)))
                        password_field = wait.until(EC.presence_of_element_located((By.ID, PASSWORD_FIELD_ID)))
                        login_button = wait.until(EC.element_to_be_clickable((By.XPATH, LOGIN_BUTTON_XPATH)))

                        self.log("Mengisi username dan password...")
                        username_field.clear(); username_field.send_keys(self.username)
                        password_field.clear(); password_field.send_keys(self.password)
                        
                        self.log("Mengklik tombol login...")
                        login_button.click()
                        self.log("Login berhasil dikirim.")
                    else:
                        self.log("Koneksi internet aktif. Standby...")

                except TimeoutException:
                    self.log("Error: Timeout! Halaman lambat merespon atau elemen login tidak ditemukan.")
                except WebDriverException as e:
                    self.log(f"Error WebDriver: {str(e).splitlines()[0]}")

                self.log(f"Siklus selesai. Menunggu {CHECK_INTERVAL // 60} menit...")
                self.stop_event.wait(CHECK_INTERVAL)

        except Exception:
            error_details = traceback.format_exc()
            self.log("--- ERROR FATAL ---")
            self.log(error_details)
        finally:
            if self.driver:
                self.driver.quit()
            if not self.stop_event.is_set():
                self.log_callback.__self__.reset_ui_on_error()

    def stop(self):
        self.log("Sinyal stop diterima...")
        self.stop_event.set()

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("UI Connect Keeper")
        self.root.geometry("550x580")
        self.root.minsize(500, 550)

        self.login_thread = None
        
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=5, pady=5)
        main_tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(main_tab, text='Utama')
        help_tab = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(help_tab, text='Tentang & Bantuan')
        author_label = tk.Label(root, text="By Fauzan", fg="grey")
        author_label.pack(side=tk.RIGHT, padx=10, anchor='se')

        self.create_main_tab_widgets(main_tab)
        self.create_help_tab_widgets(help_tab)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_main_tab_widgets(self, parent_frame):
        deskripsi = ("Aplikasi ini menjaga koneksi internet dengan melakukan login ulang otomatis ke SSO UI secara berkala.")
        desc_label = tk.Label(parent_frame, text=deskripsi, wraplength=480, justify=tk.LEFT, fg="#333")
        desc_label.pack(anchor='w', fill=tk.X, pady=(0, 15))

        controls_frame = ttk.LabelFrame(parent_frame, text=" Kontrol Login ", padding=(10, 10))
        controls_frame.pack(fill=tk.X)

        tk.Label(controls_frame, text="Pilih Browser:").pack(anchor='w')
        self.browser_var = tk.StringVar(value="Chrome")
        browser_menu = ttk.Combobox(controls_frame, textvariable=self.browser_var, values=["Chrome", "Edge"], state="readonly")
        browser_menu.pack(fill=tk.X, pady=(2, 8))

        tk.Label(controls_frame, text="Username SSO:").pack(anchor='w')
        self.username_entry = ttk.Entry(controls_frame)
        self.username_entry.pack(fill=tk.X, pady=(2, 8))

        tk.Label(controls_frame, text="Password SSO:").pack(anchor='w')
        self.password_entry = ttk.Entry(controls_frame, show="*")
        self.password_entry.pack(fill=tk.X, pady=(2, 10))

        button_frame = tk.Frame(controls_frame)
        button_frame.pack(fill=tk.X)
        
        self.start_button = ttk.Button(button_frame, text="Start", command=self.start_login)
        self.start_button.pack(side=tk.LEFT, expand=True, fill=tk.X, ipady=4)
        self.stop_button = ttk.Button(button_frame, text="Stop", command=self.stop_login, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5, ipady=4)
        self.copy_button = ttk.Button(button_frame, text="Copy Log", command=self.copy_log_to_clipboard)
        self.copy_button.pack(side=tk.LEFT, expand=True, fill=tk.X, ipady=4)

        log_label = tk.Label(parent_frame, text="Activity Log:")
        log_label.pack(anchor='w', pady=(15, 5))
        self.log_widget = scrolledtext.ScrolledText(parent_frame, height=10, wrap=tk.WORD, state=tk.DISABLED, bg="#f0f0f0")
        self.log_widget.pack(fill=tk.BOTH, expand=True)
        
        self.status_label = tk.Label(parent_frame, text="Status: Belum dimulai", fg="blue", anchor='w')
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X, pady=(5,0))

    def create_help_tab_widgets(self, parent_frame):
        how_to_use_header = tk.Label(parent_frame, text="Cara Penggunaan", font=("Segoe UI", 12, "bold"))
        how_to_use_header.pack(anchor='w', pady=(0, 5))
        how_to_use_text = (
            "1.  Pilih browser yang terinstal di komputer (Chrome/Edge).\n\n"
            "2.  Pastikan file driver yang sesuai (`chromedriver.exe` atau `msedgedriver.exe`) berada di folder yang sama dengan aplikasi.\n\n"
            "3.  Masukkan Username dan Password SSO UI Anda.\n\n"
            "4.  Klik tombol 'Start' untuk memulai siklus login otomatis."
        )
        how_to_use_label = tk.Label(parent_frame, text=how_to_use_text, justify=tk.LEFT, wraplength=450, anchor='w')
        how_to_use_label.pack(anchor='w', fill=tk.X, pady=(0, 20))
        disclaimer_header = tk.Label(parent_frame, text="Disclaimer & Keamanan", font=("Segoe UI", 12, "bold"))
        disclaimer_header.pack(anchor='w', pady=(0, 5))
        disclaimer_text = (
            "Aplikasi ini TIDAK MENYIMPAN data akun SSO Anda. Kredensial Anda hanya digunakan saat "
            "proses login otomatis berjalan di memori komputer dan akan hilang saat aplikasi ditutup."
        )
        disclaimer_label = tk.Label(parent_frame, text=disclaimer_text, justify=tk.LEFT, wraplength=450, fg="darkred")
        disclaimer_label.pack(anchor='w', fill=tk.X)


    def log_message(self, message):
        def _update():
            timestamp = time.strftime("%H:%M:%S")
            full_message = f"[{timestamp}] {message}"
            self.status_label.config(text=f"Status: {message}")
            self.log_widget.config(state=tk.NORMAL)
            self.log_widget.insert(tk.END, full_message + "\n")
            self.log_widget.see(tk.END)
            self.log_widget.config(state=tk.DISABLED)
        self.root.after(0, _update)

    def start_login(self):
        self.log_widget.config(state=tk.NORMAL)
        self.log_widget.delete('1.0', tk.END)
        self.log_widget.config(state=tk.DISABLED)
        username = self.username_entry.get()
        password = self.password_entry.get()
        browser = self.browser_var.get()
        if not username or not password:
            messagebox.showerror("Error", "Username dan Password tidak boleh kosong!")
            return
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.login_thread = AutoLoginThread(username, password, browser, self.log_message)
        self.login_thread.start()

    def stop_login(self):
        if self.login_thread and self.login_thread.is_alive():
            self.login_thread.stop()
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)

    def reset_ui_on_error(self):
        self.root.after(0, self.stop_login)

    def copy_log_to_clipboard(self):
        log_content = self.log_widget.get('1.0', tk.END)
        self.root.clipboard_clear()
        self.root.clipboard_append(log_content)
        self.log_message("Log disalin ke clipboard!")

    def on_closing(self):
        if self.login_thread and self.login_thread.is_alive():
            if messagebox.askokcancel("Keluar", "Proses auto login berjalan. Hentikan dan keluar?"):
                self.stop_login()
                self.root.destroy()
        else:
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()