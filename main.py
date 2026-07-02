"""
Video Downloader — стильный GUI на CustomTkinter, с выбором языка интерфейса
(English / Русский / Українська / Polski). Скачивает видео (в т.ч. HLS/m3u8) через yt-dlp.

Установка зависимостей:
    pip install customtkinter yt-dlp

Также требуется ffmpeg, установленный в системе (для склейки HLS-сегментов).
"""

import customtkinter as ctk
import threading
import os
import re
from datetime import datetime

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

# ---------- Внешний вид ----------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

ACCENT = "#7C5CFF"
ACCENT_HOVER = "#6A4AE8"
BG_CARD = "#1A1A24"
BG_ROOT = "#101018"
TEXT_MUTED = "#8A8A9A"
SUCCESS = "#3DDC97"
ERROR = "#FF5C7C"

# ---------- Локализация ----------
LANGUAGES = {
    "English": "en",
    "Русский": "ru",
    "Українська": "uk",
    "Polski": "pl",
    "Français": "fr",
    "日本語": "ja",
}

TRANSLATIONS = {
    "en": {
        "window_title": "StreamGrab — Video Downloader",
        "app_title": "⚡ StreamGrab",
        "subtitle": "Download videos and HLS streams (.m3u8) in a couple of clicks",
        "language_label": "Language",
        "url_label": "Video URL / .m3u8 link",
        "url_placeholder": "https://example.com/video.m3u8",
        "headers_label": "Request headers (optional)",
        "referer_placeholder": "Referer: https://site.example/",
        "ua_placeholder": "User-Agent (default — standard browser one)",
        "output_folder_label": "Save folder",
        "browse_btn": "Browse",
        "filename_label": "File name (without extension)",
        "filename_placeholder": "movie_2026",
        "status_ready": "Ready to download",
        "download_btn": "⬇  Download",
        "cancel_btn": "Cancel",
        "footer": "Only download content you have the rights to.",
        "status_preparing": "Preparing...",
        "status_no_ytdlp": "Error: yt-dlp package is not installed (pip install yt-dlp)",
        "status_no_url": "Please enter a video URL",
        "status_cancelling": "Cancelling download...",
        "status_downloading": "Downloading... {pct:.1f}%  •  {speed}  •  ETA {eta}",
        "status_muxing": "Processing file (muxing)...",
        "status_success": "✓ Done! File saved.",
        "status_error": "✗ Error: {msg}",
        "cancelled_msg": "Cancelled by user",
    },
    "ru": {
        "window_title": "StreamGrab — Загрузчик видео",
        "app_title": "⚡ StreamGrab",
        "subtitle": "Скачивай видео и HLS-потоки (.m3u8) в пару кликов",
        "language_label": "Язык",
        "url_label": "Ссылка на видео / .m3u8",
        "url_placeholder": "https://example.com/video.m3u8",
        "headers_label": "Заголовки запроса (необязательно)",
        "referer_placeholder": "Referer: https://site.example/",
        "ua_placeholder": "User-Agent (по умолчанию — стандартный браузерный)",
        "output_folder_label": "Папка сохранения",
        "browse_btn": "Выбрать",
        "filename_label": "Имя файла (без расширения)",
        "filename_placeholder": "movie_2026",
        "status_ready": "Готов к загрузке",
        "download_btn": "⬇  Скачать",
        "cancel_btn": "Отмена",
        "footer": "Скачивай только контент, на который у тебя есть права.",
        "status_preparing": "Подготовка...",
        "status_no_ytdlp": "Ошибка: не установлен пакет yt-dlp (pip install yt-dlp)",
        "status_no_url": "Введите ссылку на видео",
        "status_cancelling": "Отмена загрузки...",
        "status_downloading": "Загрузка... {pct:.1f}%  •  {speed}  •  осталось {eta}",
        "status_muxing": "Обработка файла (муксинг)...",
        "status_success": "✓ Готово! Файл сохранён.",
        "status_error": "✗ Ошибка: {msg}",
        "cancelled_msg": "Отменено пользователем",
    },
    "uk": {
        "window_title": "StreamGrab — Завантажувач відео",
        "app_title": "⚡ StreamGrab",
        "subtitle": "Завантажуй відео та HLS-потоки (.m3u8) за пару кліків",
        "language_label": "Мова",
        "url_label": "Посилання на відео / .m3u8",
        "url_placeholder": "https://example.com/video.m3u8",
        "headers_label": "Заголовки запиту (необов'язково)",
        "referer_placeholder": "Referer: https://site.example/",
        "ua_placeholder": "User-Agent (за замовчуванням — стандартний браузерний)",
        "output_folder_label": "Папка збереження",
        "browse_btn": "Обрати",
        "filename_label": "Ім'я файлу (без розширення)",
        "filename_placeholder": "movie_2026",
        "status_ready": "Готовий до завантаження",
        "download_btn": "⬇  Завантажити",
        "cancel_btn": "Скасувати",
        "footer": "Завантажуй лише контент, на який маєш права.",
        "status_preparing": "Підготовка...",
        "status_no_ytdlp": "Помилка: не встановлено пакет yt-dlp (pip install yt-dlp)",
        "status_no_url": "Введіть посилання на відео",
        "status_cancelling": "Скасування завантаження...",
        "status_downloading": "Завантаження... {pct:.1f}%  •  {speed}  •  залишилось {eta}",
        "status_muxing": "Обробка файлу (муксинг)...",
        "status_success": "✓ Готово! Файл збережено.",
        "status_error": "✗ Помилка: {msg}",
        "cancelled_msg": "Скасовано користувачем",
    },
    "pl": {
        "window_title": "StreamGrab — Pobieranie wideo",
        "app_title": "⚡ StreamGrab",
        "subtitle": "Pobieraj filmy i strumienie HLS (.m3u8) w kilka kliknięć",
        "language_label": "Język",
        "url_label": "Link do wideo / .m3u8",
        "url_placeholder": "https://example.com/video.m3u8",
        "headers_label": "Nagłówki żądania (opcjonalnie)",
        "referer_placeholder": "Referer: https://site.example/",
        "ua_placeholder": "User-Agent (domyślnie — standardowy przeglądarkowy)",
        "output_folder_label": "Folder zapisu",
        "browse_btn": "Wybierz",
        "filename_label": "Nazwa pliku (bez rozszerzenia)",
        "filename_placeholder": "movie_2026",
        "status_ready": "Gotowy do pobrania",
        "download_btn": "⬇  Pobierz",
        "cancel_btn": "Anuluj",
        "footer": "Pobieraj tylko treści, do których masz prawa.",
        "status_preparing": "Przygotowywanie...",
        "status_no_ytdlp": "Błąd: pakiet yt-dlp nie jest zainstalowany (pip install yt-dlp)",
        "status_no_url": "Wprowadź link do wideo",
        "status_cancelling": "Anulowanie pobierania...",
        "status_downloading": "Pobieranie... {pct:.1f}%  •  {speed}  •  pozostało {eta}",
        "status_muxing": "Przetwarzanie pliku (muxing)...",
        "status_success": "✓ Gotowe! Plik zapisany.",
        "status_error": "✗ Błąd: {msg}",
        "cancelled_msg": "Anulowane przez użytkownika",
    },
    "fr": {
        "window_title": "StreamGrab — Téléchargeur vidéo",
        "app_title": "⚡ StreamGrab",
        "subtitle": "Téléchargez des vidéos et flux HLS (.m3u8) en quelques clics",
        "language_label": "Langue",
        "url_label": "Lien vidéo / .m3u8",
        "url_placeholder": "https://example.com/video.m3u8",
        "headers_label": "En-têtes de requête (facultatif)",
        "referer_placeholder": "Referer: https://site.example/",
        "ua_placeholder": "User-Agent (par défaut — navigateur standard)",
        "output_folder_label": "Dossier de sauvegarde",
        "browse_btn": "Parcourir",
        "filename_label": "Nom du fichier (sans extension)",
        "filename_placeholder": "movie_2026",
        "status_ready": "Prêt à télécharger",
        "download_btn": "⬇  Télécharger",
        "cancel_btn": "Annuler",
        "footer": "Ne téléchargez que le contenu sur lequel vous avez des droits.",
        "status_preparing": "Préparation...",
        "status_no_ytdlp": "Erreur : le paquet yt-dlp n'est pas installé (pip install yt-dlp)",
        "status_no_url": "Veuillez saisir un lien vidéo",
        "status_cancelling": "Annulation du téléchargement...",
        "status_downloading": "Téléchargement... {pct:.1f}%  •  {speed}  •  restant {eta}",
        "status_muxing": "Traitement du fichier (muxing)...",
        "status_success": "✓ Terminé ! Fichier enregistré.",
        "status_error": "✗ Erreur : {msg}",
        "cancelled_msg": "Annulé par l'utilisateur",
    },
    "ja": {
        "window_title": "StreamGrab — 動画ダウンローダー",
        "app_title": "⚡ StreamGrab",
        "subtitle": "動画やHLSストリーム（.m3u8）を数クリックでダウンロード",
        "language_label": "言語",
        "url_label": "動画URL / .m3u8リンク",
        "url_placeholder": "https://example.com/video.m3u8",
        "headers_label": "リクエストヘッダー（任意）",
        "referer_placeholder": "Referer: https://site.example/",
        "ua_placeholder": "User-Agent（デフォルトは標準ブラウザ）",
        "output_folder_label": "保存フォルダ",
        "browse_btn": "参照",
        "filename_label": "ファイル名（拡張子なし）",
        "filename_placeholder": "movie_2026",
        "status_ready": "ダウンロード準備完了",
        "download_btn": "⬇  ダウンロード",
        "cancel_btn": "キャンセル",
        "footer": "権利を有するコンテンツのみダウンロードしてください。",
        "status_preparing": "準備中...",
        "status_no_ytdlp": "エラー：yt-dlpパッケージがインストールされていません（pip install yt-dlp）",
        "status_no_url": "動画のURLを入力してください",
        "status_cancelling": "ダウンロードをキャンセル中...",
        "status_downloading": "ダウンロード中... {pct:.1f}%  •  {speed}  •  残り {eta}",
        "status_muxing": "ファイル処理中（マキシング）...",
        "status_success": "✓ 完了！ファイルが保存されました。",
        "status_error": "✗ エラー：{msg}",
        "cancelled_msg": "ユーザーによりキャンセルされました",
    },
}


class VideoDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.lang_code = "en"  # английский по умолчанию

        self.geometry("620x800")
        self.minsize(560, 660)
        self.configure(fg_color=BG_ROOT)
        self.resizable(False, False)
        self.iconbitmap("icon.ico")

        self.download_thread = None
        self.cancel_flag = False
        self._current_status_key = "status_ready"
        self._current_status_kwargs = {}
        self._current_status_color = None

        self._build_ui()
        self._apply_language()

    # ---------------------------------------------------------------
    def t(self, key, **kwargs):
        text = TRANSLATIONS[self.lang_code].get(key, key)
        if kwargs:
            text = text.format(**kwargs)
        return text

    # ---------------------------------------------------------------
    def _build_ui(self):
        # ---- Header + language switcher ----
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(24, 10))

        top_row = ctk.CTkFrame(header, fg_color="transparent")
        top_row.pack(fill="x")

        self.title_label = ctk.CTkLabel(
            top_row,
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="white",
        )
        self.title_label.pack(side="left", anchor="w")

        lang_frame = ctk.CTkFrame(top_row, fg_color="transparent")
        lang_frame.pack(side="right", anchor="e")

        self.lang_menu = ctk.CTkOptionMenu(
            lang_frame,
            values=list(LANGUAGES.keys()),
            width=140,
            height=34,
            corner_radius=10,
            fg_color="#2A2A3A",
            button_color="#35354A",
            button_hover_color=ACCENT,
            dropdown_fg_color="#1A1A24",
            dropdown_hover_color=ACCENT,
            font=ctk.CTkFont(size=12),
            command=self._on_language_change,
        )
        self.lang_menu.set("English")
        self.lang_menu.pack(side="right")

        self.subtitle_label = ctk.CTkLabel(
            header,
            font=ctk.CTkFont(size=13),
            text_color=TEXT_MUTED,
        )
        self.subtitle_label.pack(anchor="w", pady=(2, 0))

        # ---- Card: URL input ----
        card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16)
        card.pack(fill="x", padx=28, pady=12)

        self.url_label = ctk.CTkLabel(
            card, font=ctk.CTkFont(size=13, weight="bold"), text_color="white"
        )
        self.url_label.pack(anchor="w", padx=20, pady=(18, 6))

        self.url_entry = ctk.CTkEntry(
            card,
            height=42,
            corner_radius=10,
            fg_color="#0F0F17",
            border_color="#2A2A3A",
            border_width=1,
            font=ctk.CTkFont(size=13),
        )
        self.url_entry.pack(fill="x", padx=20, pady=(0, 16))

        self.headers_label = ctk.CTkLabel(
            card, font=ctk.CTkFont(size=12, weight="bold"), text_color=TEXT_MUTED
        )
        self.headers_label.pack(anchor="w", padx=20, pady=(0, 6))

        self.referer_entry = ctk.CTkEntry(
            card,
            height=36,
            corner_radius=10,
            fg_color="#0F0F17",
            border_color="#2A2A3A",
            border_width=1,
            font=ctk.CTkFont(size=12),
        )
        self.referer_entry.pack(fill="x", padx=20, pady=(0, 8))

        self.ua_entry = ctk.CTkEntry(
            card,
            height=36,
            corner_radius=10,
            fg_color="#0F0F17",
            border_color="#2A2A3A",
            border_width=1,
            font=ctk.CTkFont(size=12),
        )
        self.ua_entry.pack(fill="x", padx=20, pady=(0, 18))

        # ---- Card: output settings ----
        card2 = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16)
        card2.pack(fill="x", padx=28, pady=12)

        self.out_label = ctk.CTkLabel(
            card2, font=ctk.CTkFont(size=13, weight="bold"), text_color="white"
        )
        self.out_label.pack(anchor="w", padx=20, pady=(18, 6))

        path_row = ctk.CTkFrame(card2, fg_color="transparent")
        path_row.pack(fill="x", padx=20, pady=(0, 18))

        self.path_entry = ctk.CTkEntry(
            path_row,
            height=40,
            corner_radius=10,
            fg_color="#0F0F17",
            border_color="#2A2A3A",
            border_width=1,
        )
        self.path_entry.insert(0, os.path.join(os.path.expanduser("~"), "Downloads"))
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.browse_btn = ctk.CTkButton(
            path_row, width=90, height=40,
            corner_radius=10, fg_color="#2A2A3A", hover_color="#35354A",
            command=self._browse_folder,
        )
        self.browse_btn.pack(side="left")

        self.fname_label = ctk.CTkLabel(
            card2, font=ctk.CTkFont(size=12), text_color=TEXT_MUTED
        )
        self.fname_label.pack(anchor="w", padx=20, pady=(0, 6))

        self.fname_entry = ctk.CTkEntry(
            card2,
            height=36,
            corner_radius=10,
            fg_color="#0F0F17",
            border_color="#2A2A3A",
            border_width=1,
        )
        self.fname_entry.pack(fill="x", padx=20, pady=(0, 18))

        # ---- Progress ----
        prog_frame = ctk.CTkFrame(self, fg_color="transparent")
        prog_frame.pack(fill="x", padx=28, pady=(6, 4))

        self.progress_bar = ctk.CTkProgressBar(
            prog_frame, height=14, corner_radius=8,
            progress_color=ACCENT, fg_color="#22222E"
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            prog_frame, font=ctk.CTkFont(size=12), text_color=TEXT_MUTED
        )
        self.status_label.pack(anchor="w", pady=(8, 0))

        # ---- Buttons ----
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=28, pady=(16, 20))

        self.download_btn = ctk.CTkButton(
            btn_row, height=46,
            corner_radius=12, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._start_download,
        )
        self.download_btn.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.cancel_btn = ctk.CTkButton(
            btn_row, height=46, width=110,
            corner_radius=12, fg_color="#2A2A3A", hover_color="#3A2A3A",
            font=ctk.CTkFont(size=14),
            command=self._cancel_download,
            state="disabled",
        )
        self.cancel_btn.pack(side="left")

        # ---- Footer ----
        self.footer_label = ctk.CTkLabel(
            self,
            font=ctk.CTkFont(size=11),
            text_color="#55556A",
        )
        self.footer_label.pack(side="bottom", pady=(0, 14))

    # ---------------------------------------------------------------
    def _on_language_change(self, choice):
        self.lang_code = LANGUAGES.get(choice, "en")
        self._apply_language()

    def _apply_language(self):
        t = self.t
        self.title(t("window_title"))
        self.title_label.configure(text=t("app_title"))
        self.subtitle_label.configure(text=t("subtitle"))
        self.url_label.configure(text=t("url_label"))
        self.url_entry.configure(placeholder_text=t("url_placeholder"))
        self.headers_label.configure(text=t("headers_label"))
        self.referer_entry.configure(placeholder_text=t("referer_placeholder"))
        self.ua_entry.configure(placeholder_text=t("ua_placeholder"))
        self.out_label.configure(text=t("output_folder_label"))
        self.browse_btn.configure(text=t("browse_btn"))
        self.fname_label.configure(text=t("filename_label"))
        self.fname_entry.configure(placeholder_text=t("filename_placeholder"))
        self.download_btn.configure(text=t("download_btn"))
        self.cancel_btn.configure(text=t("cancel_btn"))
        self.footer_label.configure(text=t("footer"))

        # Обновляем статус-строку в текущем состоянии, если нет активной загрузки
        if not (self.download_thread and self.download_thread.is_alive()):
            self._set_status(self.t("status_ready"))
        else:
            self._set_status(
                self.t(self._current_status_key, **self._current_status_kwargs),
                self._current_status_color,
            )

    # ---------------------------------------------------------------
    def _browse_folder(self):
        folder = ctk.filedialog.askdirectory()
        if folder:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, folder)

    # ---------------------------------------------------------------
    def _set_status(self, text, color=None):
        self.status_label.configure(text=text, text_color=color or TEXT_MUTED)

    def _set_status_key(self, key, color=None, **kwargs):
        self._current_status_key = key
        self._current_status_kwargs = kwargs
        self._current_status_color = color
        self._set_status(self.t(key, **kwargs), color)

    def _sanitize_filename(self, name: str) -> str:
        name = name.strip()
        if not name:
            name = f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        return re.sub(r'[\\/:*?"<>|]', "_", name)

    # ---------------------------------------------------------------
    def _start_download(self):
        if yt_dlp is None:
            self._set_status_key("status_no_ytdlp", ERROR)
            return

        url = self.url_entry.get().strip()
        if not url:
            self._set_status_key("status_no_url", ERROR)
            return

        out_dir = self.path_entry.get().strip() or "."
        os.makedirs(out_dir, exist_ok=True)

        filename = self._sanitize_filename(self.fname_entry.get())
        out_template = os.path.join(out_dir, filename + ".%(ext)s")

        headers = {}
        referer = self.referer_entry.get().strip()
        ua = self.ua_entry.get().strip()
        if referer:
            headers["Referer"] = referer
        if ua:
            headers["User-Agent"] = ua

        self.cancel_flag = False
        self.download_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.progress_bar.set(0)
        self._set_status_key("status_preparing", ACCENT)

        self.download_thread = threading.Thread(
            target=self._run_download, args=(url, out_template, headers), daemon=True
        )
        self.download_thread.start()

    def _cancel_download(self):
        self.cancel_flag = True
        self._set_status_key("status_cancelling", ERROR)

    # ---------------------------------------------------------------
    def _progress_hook(self, d):
        if self.cancel_flag:
            raise yt_dlp.utils.DownloadError(self.t("cancelled_msg"))

        if d["status"] == "downloading":
            pct_str = d.get("_percent_str", "0%").strip().replace("%", "")
            try:
                pct = float(re.sub(r"[^\d.]", "", pct_str))
            except ValueError:
                pct = 0
            speed = d.get("_speed_str", "").strip()
            eta = d.get("_eta_str", "").strip()
            self.after(0, self.progress_bar.set, pct / 100)
            self.after(
                0, self._set_status_key,
                "status_downloading", ACCENT,
            )
            # обновляем сохранённые kwargs отдельно, чтобы форматирование сработало
            self._current_status_key = "status_downloading"
            self._current_status_kwargs = {"pct": pct, "speed": speed, "eta": eta}
            self._current_status_color = ACCENT
            self.after(0, self._set_status, self.t("status_downloading", pct=pct, speed=speed, eta=eta), ACCENT)
        elif d["status"] == "finished":
            self.after(0, self.progress_bar.set, 1.0)
            self.after(0, self._set_status_key, "status_muxing", ACCENT)

    def _run_download(self, url, out_template, headers):
        ydl_opts = {
            "outtmpl": out_template,
            "progress_hooks": [self._progress_hook],
            "quiet": True,
            "no_warnings": True,
        }
        if headers:
            ydl_opts["http_headers"] = headers

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            self.after(0, self._on_success)
        except Exception as e:
            self.after(0, self._on_error, str(e))

    def _on_success(self):
        self.progress_bar.set(1.0)
        self._set_status_key("status_success", SUCCESS)
        self.download_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")

    def _on_error(self, msg):
        self.progress_bar.set(0)
        self._set_status_key("status_error", ERROR, msg=msg[:120])
        self.download_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")


if __name__ == "__main__":
    app = VideoDownloaderApp()
    app.mainloop()