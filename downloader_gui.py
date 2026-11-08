import queue
import shutil
import sys
import threading
from io import BytesIO
from pathlib import Path
from tkinter import filedialog, messagebox
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import customtkinter as ctk
from PIL import Image


QUALITIES = {
    "best": "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b",
    "1080": "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b[height<=1080]",
    "720": "bv*[height<=720][ext=mp4]+ba[ext=m4a]/bv*[height<=720]+ba/b[height<=720]",
    "480": "bv*[height<=480][ext=mp4]+ba[ext=m4a]/bv*[height<=480]+ba/b[height<=480]",
}
QUALITY_LABELS = {
    "ar": {
        "best": "أفضل جودة",
        "1080": "حتى 1080p",
        "720": "حتى 720p",
        "480": "حتى 480p",
    },
    "en": {
        "best": "Best quality",
        "1080": "Up to 1080p",
        "720": "Up to 720p",
        "480": "Up to 480p",
    },
}
THEME_LABELS = {
    "ar": {"system": "إعدادات النظام", "light": "فاتح", "dark": "داكن"},
    "en": {"system": "System", "light": "Light", "dark": "Dark"},
}
TEXTS = {
    "app_subtitle": ("تنزيل الفيديوهات ببساطة", "Download videos with ease"),
    "details": ("تفاصيل التنزيل", "Download details"),
    "url": ("رابط الفيديو أو قائمة التشغيل", "Video or playlist URL"),
    "url_placeholder": (
        "https://...",
        "https://...",
    ),
    "inspect": ("فحص الرابط", "Check link"),
    "checking": ("جاري فحص الرابط...", "Checking link..."),
    "platform": ("المنصة", "Platform"),
    "media_type": ("النوع", "Type"),
    "video": ("فيديو", "Video"),
    "playlist": ("قائمة تشغيل", "Playlist"),
    "detected": ("تم التعرف على {platform} — {kind}", "Detected {platform} — {kind}"),
    "quality_invalid": ("اختر جودة من القائمة.", "Choose a quality from the list."),
    "thumbnail_placeholder": ("ستظهر صورة الغلاف هنا", "Video thumbnail will appear here"),
    "destination": ("مكان الحفظ", "Save location"),
    "browse": ("استعراض", "Browse"),
    "quality": ("جودة الفيديو", "Video quality"),
    "playlist_toggle": ("تنزيل قائمة التشغيل", "Download playlist"),
    "range": ("نطاق أرقام الفيديوهات (اختياري)", "Video number range (optional)"),
    "range_from": ("من رقم", "From number"),
    "range_to": ("إلى رقم", "To number"),
    "download": ("⬇   تنزيل الفيديو", "⬇   Download"),
    "download_playlist": ("⬇   تنزيل قائمة التشغيل", "⬇   Download playlist"),
    "status": ("حالة التنزيل", "Download status"),
    "footnote": (
        "يدعم التطبيق المنصات التي يدعمها yt-dlp. استخدمه لتنزيل المحتوى الذي تملك حق تنزيله.",
        "Supports sites supported by yt-dlp. Only download content you have the right to save.",
    ),
    "initial_status": (
        "أدخل رابط فيديو أو قائمة تشغيل مدعومة.",
        "Enter a supported video or playlist link.",
    ),
    "valid_url": ("أدخل رابطًا صحيحًا يبدأ بـ http أو https.", "Enter a valid http or https URL."),
    "link_required_title": ("الرابط مطلوب", "URL required"),
    "link_required": ("أدخل رابطًا أولاً.", "Enter a URL first."),
    "invalid_link_title": ("الرابط غير صالح", "Invalid URL"),
    "inspect_error_title": ("تعذر فحص الرابط", "Could not check link"),
    "inspect_error": ("تعذر فحص الرابط: {error}", "Could not inspect link: {error}"),
    "unsupported": ("لم يتمكن yt-dlp من التعرف على هذا الرابط أو المنصة.", "yt-dlp could not recognize this URL or site."),
    "thumbnail_error": ("تعذر تحميل صورة الغلاف.", "Could not load the thumbnail."),
    "range_error_title": ("نطاق قائمة التشغيل غير صالح", "Invalid playlist range"),
    "invalid_quality_title": ("الجودة غير صالحة", "Invalid quality"),
    "destination_error_title": ("مجلد الحفظ غير متاح", "Save folder unavailable"),
    "ffmpeg_error_title": ("FFmpeg غير متاح", "FFmpeg unavailable"),
    "ffmpeg_error": ("تعذر العثور على FFmpeg المضمّن أو المثبّت:\n{error}", "Could not find bundled or installed FFmpeg:\n{error}"),
    "starting": ("جاري بدء التنزيل...", "Starting download..."),
    "downloading": ("جاري التنزيل: {percent:.1f}%", "Downloading: {percent:.1f}%"),
    "downloading_speed": ("جاري التنزيل: {percent:.1f}% — {speed:.1f} MB/s", "Downloading: {percent:.1f}% — {speed:.1f} MB/s"),
    "preparing": ("اكتمل التنزيل، جاري تجهيز الملف...", "Download complete, preparing file..."),
    "complete_status": ("اكتمل التنزيل في: {path}", "Download complete: {path}"),
    "complete_title": ("اكتمل التنزيل", "Download complete"),
    "complete_message": ("تم حفظ الفيديو في:\n{path}", "Video saved to:\n{path}"),
    "failed": ("فشل التنزيل.", "Download failed."),
    "download_error_title": ("تعذر تنزيل الفيديو", "Could not download video"),
    "thumbnail_alt": ("صورة الغلاف", "Video thumbnail"),
}
COLORS = {
    "background": ("#F3F5F9", "#0B1020"),
    "surface": ("#FFFFFF", "#121A2B"),
    "surface_light": ("#E7EBF2", "#1A2539"),
    "text": ("#182235", "#F4F7FC"),
    "muted": ("#5D6A7E", "#9BA8BD"),
    "accent": ("#D92F43", "#FF4D5A"),
    "accent_hover": ("#BE2638", "#E63E4B"),
    "border": ("#D4DAE4", "#202B40"),
    "field_label": ("#344054", "#DDE5F2"),
    "entry_bg": ("#F7F8FB", "#0D1423"),
    "entry_border": ("#AAB4C3", "#34425A"),
    "button": ("#E5E9F0", "#202B40"),
    "button_hover": ("#D6DCE6", "#364762"),
    "scrollbar": ("#CFD5DF", "#1A2539"),
    "scrollbar_hover": ("#B8C1CF", "#26344C"),
    "badge_bg": ("#FCE8EB", "#351C2A"),
    "badge_text": ("#B42336", "#FFB2B7"),
    "placeholder": ("#697586", "#718099"),
}


def find_ffmpeg():
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg

    import imageio_ffmpeg

    bundled_ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    if not Path(bundled_ffmpeg).is_file():
        raise FileNotFoundError("FFmpeg executable was not found.")
    return bundled_ffmpeg


def bundled_resource_path(relative_path):
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return root / relative_path


def extract_media_metadata(url):
    import yt_dlp

    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": "in_playlist",
    }
    with yt_dlp.YoutubeDL(options) as downloader:
        info = downloader.extract_info(url, download=False)
    if not isinstance(info, dict):
        raise ValueError("yt-dlp could not recognize this URL or site.")

    platform = info.get("extractor_key") or info.get("extractor") or "Unknown"
    if str(platform).lower().startswith("youtube"):
        platform = "YouTube"
    is_playlist = info.get("_type") in {"playlist", "multi_video"} or (
        info.get("entries") is not None
    )
    thumbnails = info.get("thumbnails") or []
    thumbnail_url = info.get("thumbnail")
    if not thumbnail_url:
        thumbnail_url = next(
            (item.get("url") for item in reversed(thumbnails) if item.get("url")),
            None,
        )
    if not thumbnail_url:
        for entry in info.get("entries") or []:
            if entry:
                thumbnail_url = entry.get("thumbnail")
                if thumbnail_url:
                    break
    return {
        "platform": platform,
        "title": info.get("title") or "",
        "is_playlist": is_playlist,
        "thumbnail_url": thumbnail_url,
    }


def load_thumbnail(url):
    if not url:
        return None
    if urlparse(url).scheme not in {"http", "https"}:
        raise ValueError("Thumbnail URL must use HTTP or HTTPS.")
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=8) as response:
        image_data = response.read(8 * 1024 * 1024 + 1)
    if len(image_data) > 8 * 1024 * 1024:
        raise ValueError("Thumbnail image is too large.")
    image = Image.open(BytesIO(image_data))
    if image.width * image.height > 24000000:
        raise ValueError("Thumbnail dimensions are too large.")
    image = image.convert("RGB")
    image.thumbnail((360, 203))
    return image


def build_download_options(
    destination,
    quality,
    progress_hook,
    ffmpeg_location,
    playlist=False,
    playlist_start=None,
    playlist_end=None,
):
    if not ffmpeg_location:
        raise ValueError("FFmpeg is required to download and merge the best formats.")
    options = {
        "format": QUALITIES[quality],
        "outtmpl": str(Path(destination) / "%(title)s [%(id)s].%(ext)s"),
        "noplaylist": not playlist,
        "progress_hooks": [progress_hook],
        "ffmpeg_location": ffmpeg_location,
    }
    if playlist:
        if playlist_start is not None:
            options["playliststart"] = playlist_start
        if playlist_end is not None:
            options["playlistend"] = playlist_end
    return options


def parse_playlist_range(start, end, language="ar"):
    messages = {
        "ar": {
            "integer": "أدخل أرقامًا صحيحة لنطاق قائمة التشغيل.",
            "start": "رقم البداية يجب أن يكون 1 أو أكبر.",
            "end": "رقم النهاية يجب أن يكون 1 أو أكبر.",
            "order": "رقم البداية يجب ألا يكون أكبر من رقم النهاية.",
        },
        "en": {
            "integer": "Enter whole numbers for the playlist range.",
            "start": "The start number must be 1 or greater.",
            "end": "The end number must be 1 or greater.",
            "order": "The start number must not be greater than the end number.",
        },
    }[language]
    try:
        playlist_start = int(start) if start.strip() else None
        playlist_end = int(end) if end.strip() else None
    except ValueError as error:
        raise ValueError(messages["integer"]) from error

    if playlist_start is not None and playlist_start < 1:
        raise ValueError(messages["start"])
    if playlist_end is not None and playlist_end < 1:
        raise ValueError(messages["end"])
    if (
        playlist_start is not None
        and playlist_end is not None
        and playlist_start > playlist_end
    ):
        raise ValueError(messages["order"])
    return playlist_start, playlist_end


class DownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.events = queue.Queue()

        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("dark-blue")
        self.title("YT_A_TECH | Video Downloader")
        self.geometry("760x760")
        self.minsize(560, 480)
        self.configure(fg_color=COLORS["background"])

        self.language = ctk.StringVar(value="ar")
        self.theme_mode = "system"
        self.url = ctk.StringVar()
        self.destination = ctk.StringVar(value=str(Path.home() / "Downloads"))
        self.quality = ctk.StringVar(value="best")
        self.playlist_enabled = ctk.BooleanVar(value=False)
        self.playlist_start = ctk.StringVar()
        self.playlist_end = ctk.StringVar()
        self.status = ctk.StringVar(value=self._t("initial_status"))
        self.platform = ctk.StringVar(value="")
        self.media_type = ctk.StringVar(value="")
        self.media_title = ctk.StringVar(value="")
        self.metadata = None
        self.preview_image = None
        self.inspect_after_id = None
        self.inspect_generation = 0
        self.is_downloading = False

        self._build_ui()
        self.url.trace_add("write", self._url_changed)
        self.after(100, self._process_events)

    def _t(self, key, **values):
        language_index = 0 if self.language.get() == "ar" else 1
        return TEXTS[key][language_index].format(**values)

    def _quality_labels(self):
        return QUALITY_LABELS[self.language.get()]

    def _theme_labels(self):
        return THEME_LABELS[self.language.get()]

    def _build_ui(self):
        page = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=COLORS["surface_light"],
            scrollbar_button_hover_color=COLORS["scrollbar_hover"],
        )
        page.pack(fill="both", expand=True, padx=34, pady=(28, 22))
        self.page = page
        page.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(page, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 24))
        header.grid_columnconfigure(0, weight=1)
        logo = Image.open(bundled_resource_path("assets/branding/yt-a-tech-logo.png"))
        self.logo_image = ctk.CTkImage(
            light_image=logo,
            dark_image=logo,
            size=(52, 52),
        )
        ctk.CTkLabel(
            header,
            text="YT_A_TECH",
            image=self.logo_image,
            compound="left",
            anchor="w",
            text_color=COLORS["text"],
            font=("Segoe UI", 30, "bold"),
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text=self._t("app_subtitle"),
            text_color=COLORS["muted"],
            font=("Segoe UI", 14),
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))
        preferences = ctk.CTkFrame(header, fg_color="transparent")
        preferences.grid(row=0, column=1, rowspan=2, sticky="e")
        language_labels = {"ar": "العربية", "en": "English"}
        self.language_choice = ctk.StringVar(
            value=language_labels[self.language.get()]
        )
        ctk.CTkOptionMenu(
            preferences,
            variable=self.language_choice,
            values=list(language_labels.values()),
            command=self._change_language,
            width=110,
            height=36,
            fg_color=COLORS["button"],
            button_color=COLORS["surface_light"],
            button_hover_color=COLORS["button_hover"],
            dropdown_fg_color=COLORS["surface"],
            text_color=COLORS["text"],
            font=("Segoe UI", 11),
        ).grid(row=0, column=0, padx=(0, 8))
        self.theme_choice = ctk.StringVar(
            value=self._theme_labels()[self.theme_mode]
        )
        ctk.CTkOptionMenu(
            preferences,
            variable=self.theme_choice,
            values=list(self._theme_labels().values()),
            command=self._change_theme,
            width=125,
            height=36,
            fg_color=COLORS["button"],
            button_color=COLORS["surface_light"],
            button_hover_color=COLORS["button_hover"],
            dropdown_fg_color=COLORS["surface"],
            text_color=COLORS["text"],
            font=("Segoe UI", 11),
        ).grid(row=0, column=1)

        card = ctk.CTkFrame(
            page,
            fg_color=COLORS["surface"],
            corner_radius=18,
            border_width=1,
            border_color=COLORS["border"],
        )
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=self._t("details"),
            text_color=COLORS["text"],
            font=("Segoe UI", 18, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=24, pady=(22, 18))

        ctk.CTkLabel(
            card,
            text=self._t("url"),
            text_color=COLORS["field_label"],
            font=("Segoe UI", 13, "bold"),
        ).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 8))
        url_row = ctk.CTkFrame(card, fg_color="transparent")
        url_row.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 12))
        url_row.grid_columnconfigure(0, weight=1)
        self.url_entry = ctk.CTkEntry(
            url_row,
            textvariable=self.url,
            height=46,
            corner_radius=10,
            border_color=COLORS["entry_border"],
            fg_color=COLORS["entry_bg"],
            text_color=COLORS["text"],
            placeholder_text=self._t("url_placeholder"),
            placeholder_text_color=COLORS["placeholder"],
            font=("Segoe UI", 13),
        )
        self.url_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.inspect_button = ctk.CTkButton(
            url_row,
            text=self._t("inspect"),
            width=105,
            height=46,
            corner_radius=10,
            fg_color=COLORS["button"],
            hover_color=COLORS["button_hover"],
            text_color=COLORS["text"],
            font=("Segoe UI", 12, "bold"),
            command=self._inspect_now,
        )
        self.inspect_button.grid(row=0, column=1)

        preview = ctk.CTkFrame(
            card,
            fg_color=COLORS["entry_bg"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        preview.grid(row=3, column=0, sticky="ew", padx=24, pady=(0, 20))
        preview.grid_columnconfigure(0, weight=1)
        self.thumbnail_label = ctk.CTkLabel(
            preview,
            text=self._t("thumbnail_placeholder"),
            text_color=COLORS["muted"],
            font=("Segoe UI", 12),
            height=170,
        )
        self.thumbnail_label.grid(row=0, column=0, padx=10, pady=(10, 4))
        info_row = ctk.CTkFrame(preview, fg_color="transparent")
        info_row.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 12))
        info_row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            info_row,
            textvariable=self.platform,
            text_color=COLORS["text"],
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=(0, 18))
        ctk.CTkLabel(
            info_row,
            textvariable=self.media_type,
            text_color=COLORS["muted"],
            font=("Segoe UI", 12),
            anchor="e",
        ).grid(row=0, column=1, sticky="e")
        ctk.CTkLabel(
            preview,
            textvariable=self.media_title,
            text_color=COLORS["text"],
            font=("Segoe UI", 12),
            wraplength=600,
        ).grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))

        ctk.CTkLabel(
            card,
            text=self._t("destination"),
            text_color=COLORS["field_label"],
            font=("Segoe UI", 13, "bold"),
        ).grid(row=4, column=0, sticky="w", padx=24, pady=(0, 8))
        folder_row = ctk.CTkFrame(card, fg_color="transparent")
        folder_row.grid(row=5, column=0, sticky="ew", padx=24, pady=(0, 20))
        folder_row.grid_columnconfigure(0, weight=1)
        ctk.CTkEntry(
            folder_row,
            textvariable=self.destination,
            height=44,
            corner_radius=10,
            border_color=COLORS["entry_border"],
            fg_color=COLORS["entry_bg"],
            text_color=COLORS["text"],
            font=("Segoe UI", 12),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ctk.CTkButton(
            folder_row,
            text=self._t("browse"),
            width=100,
            height=44,
            corner_radius=10,
            fg_color=COLORS["surface_light"],
            hover_color=COLORS["button_hover"],
            text_color=COLORS["text"],
            font=("Segoe UI", 12, "bold"),
            command=self._browse,
        ).grid(row=0, column=1)

        ctk.CTkLabel(
            card,
            text=self._t("quality"),
            text_color=COLORS["field_label"],
            font=("Segoe UI", 13, "bold"),
        ).grid(row=6, column=0, sticky="w", padx=24, pady=(0, 8))
        self.quality_choice = ctk.StringVar(
            value=self._quality_labels()[self.quality.get()]
        )
        ctk.CTkOptionMenu(
            card,
            variable=self.quality_choice,
            values=list(self._quality_labels().values()),
            command=self._change_quality,
            height=44,
            corner_radius=10,
            fg_color=COLORS["button"],
            button_color=COLORS["surface_light"],
            button_hover_color=COLORS["button_hover"],
            dropdown_fg_color=COLORS["surface"],
            text_color=COLORS["text"],
            font=("Segoe UI", 12),
            dropdown_font=("Segoe UI", 12),
            anchor="w",
        ).grid(row=7, column=0, sticky="ew", padx=24, pady=(0, 22))

        ctk.CTkCheckBox(
            card,
            text=self._t("playlist_toggle"),
            variable=self.playlist_enabled,
            command=self._toggle_playlist_options,
            text_color=COLORS["field_label"],
            font=("Segoe UI", 13, "bold"),
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            border_color=COLORS["entry_border"],
            checkmark_color="#FFFFFF",
        ).grid(row=8, column=0, sticky="w", padx=24, pady=(0, 12))

        ctk.CTkLabel(
            card,
            text=self._t("range"),
            text_color=COLORS["field_label"],
            font=("Segoe UI", 13, "bold"),
        ).grid(row=9, column=0, sticky="w", padx=24, pady=(0, 8))
        range_row = ctk.CTkFrame(card, fg_color="transparent")
        range_row.grid(row=10, column=0, sticky="ew", padx=24, pady=(0, 18))
        range_row.grid_columnconfigure(0, weight=1)
        range_row.grid_columnconfigure(1, weight=1)
        self.playlist_start_entry = ctk.CTkEntry(
            range_row,
            textvariable=self.playlist_start,
            height=42,
            corner_radius=10,
            border_color=COLORS["entry_border"],
            fg_color=COLORS["entry_bg"],
            text_color=COLORS["text"],
            placeholder_text=self._t("range_from"),
            font=("Segoe UI", 12),
            state="normal" if self.playlist_enabled.get() else "disabled",
        )
        self.playlist_start_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.playlist_end_entry = ctk.CTkEntry(
            range_row,
            textvariable=self.playlist_end,
            height=42,
            corner_radius=10,
            border_color=COLORS["entry_border"],
            fg_color=COLORS["entry_bg"],
            text_color=COLORS["text"],
            placeholder_text=self._t("range_to"),
            font=("Segoe UI", 12),
            state="normal" if self.playlist_enabled.get() else "disabled",
        )
        self.playlist_end_entry.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        self.download_button = ctk.CTkButton(
            card,
            text=self._download_button_text(),
            height=50,
            corner_radius=12,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="#FFFFFF",
            font=("Segoe UI", 15, "bold"),
            command=self._start_download,
        )
        self.download_button.grid(
            row=11, column=0, sticky="ew", padx=24, pady=(0, 22)
        )
        self.download_button.configure(
            state="normal" if self.metadata else "disabled"
        )

        status_card = ctk.CTkFrame(
            page,
            fg_color=COLORS["surface"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["border"],
        )
        status_card.grid(row=2, column=0, sticky="ew", pady=(18, 0))
        status_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            status_card,
            text=self._t("status"),
            text_color=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(15, 8))
        self.progress = ctk.CTkProgressBar(
            status_card,
            height=10,
            corner_radius=5,
            progress_color=COLORS["accent"],
            fg_color=COLORS["surface_light"],
        )
        self.progress.set(0)
        self.progress.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 8))
        ctk.CTkLabel(
            status_card,
            textvariable=self.status,
            text_color=COLORS["muted"],
            font=("Segoe UI", 12),
            anchor="w",
            wraplength=650,
        ).grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 15))

        ctk.CTkLabel(
            page,
            text=self._t("footnote"),
            text_color=COLORS["muted"],
            font=("Segoe UI", 11),
            wraplength=680,
        ).grid(row=3, column=0, sticky="w", pady=(15, 0))
        if self.preview_image:
            self._display_thumbnail(self.preview_image)

    def _download_button_text(self):
        return self._t(
            "download_playlist"
            if self.playlist_enabled.get()
            else "download"
        )

    def _change_quality(self, selected):
        self.quality.set(
            next(
                key
                for key, label in self._quality_labels().items()
                if label == selected
            )
        )

    def _change_language(self, selected):
        self.language.set("ar" if selected == "العربية" else "en")
        self.page.destroy()
        self._build_ui()
        self.status.set(self._t("initial_status"))

    def _change_theme(self, selected):
        self.theme_mode = next(
            key for key, label in self._theme_labels().items() if label == selected
        )
        ctk.set_appearance_mode(self.theme_mode)
        self.configure(fg_color=COLORS["background"])
        self.page.destroy()
        self._build_ui()

    def _url_changed(self, *_):
        self.inspect_generation += 1
        generation = self.inspect_generation
        if self.inspect_after_id:
            self.after_cancel(self.inspect_after_id)
            self.inspect_after_id = None
        self.metadata = None
        self.preview_image = None
        self.platform.set("")
        self.media_type.set("")
        self.media_title.set("")
        self.thumbnail_label.configure(
            image=None, text=self._t("thumbnail_placeholder")
        )
        self._thumbnail_ctk_image = None
        self.download_button.configure(state="disabled")
        if not self.is_downloading:
            self.inspect_button.configure(state="normal")
        url = self.url.get().strip()
        if not url:
            self.status.set(self._t("initial_status"))
            return
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            self.status.set(self._t("valid_url"))
            return
        self.inspect_after_id = self.after(
            650, lambda: self._begin_inspection(url, generation)
        )

    def _inspect_now(self):
        url = self.url.get().strip()
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            self.status.set(self._t("valid_url"))
            messagebox.showwarning(self._t("invalid_link_title"), self._t("valid_url"))
            return
        self.inspect_generation += 1
        if self.inspect_after_id:
            self.after_cancel(self.inspect_after_id)
            self.inspect_after_id = None
        self.metadata = None
        self.download_button.configure(state="disabled")
        self._begin_inspection(url, self.inspect_generation)

    def _begin_inspection(self, url, generation):
        if generation != self.inspect_generation or url != self.url.get().strip():
            return
        self.inspect_after_id = None
        self.status.set(self._t("checking"))
        self.inspect_button.configure(state="disabled")
        threading.Thread(
            target=self._inspect_url,
            args=(url, generation),
            daemon=True,
        ).start()

    def _inspect_url(self, url, generation):
        try:
            import yt_dlp
        except ImportError as error:
            self.events.put(("inspection_error", generation, url, str(error)))
            return
        try:
            metadata = extract_media_metadata(url)
            try:
                thumbnail = load_thumbnail(metadata["thumbnail_url"])
            except (OSError, ValueError):
                thumbnail = None
            self.events.put(("inspection", generation, url, metadata, thumbnail))
        except (OSError, ValueError, yt_dlp.utils.DownloadError) as error:
            self.events.put(("inspection_error", generation, url, str(error)))

    def _display_thumbnail(self, image):
        self._thumbnail_ctk_image = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=(image.width, image.height),
        )
        self.thumbnail_label.configure(
            image=self._thumbnail_ctk_image,
            text="",
        )

    def _toggle_playlist_options(self):
        state = "normal" if self.playlist_enabled.get() else "disabled"
        self.playlist_start_entry.configure(state=state)
        self.playlist_end_entry.configure(state=state)
        self.download_button.configure(text=self._download_button_text())

    def _browse(self):
        folder = filedialog.askdirectory(
            initialdir=self.destination.get() or str(Path.home())
        )
        if folder:
            self.destination.set(folder)

    def _start_download(self):
        url = self.url.get().strip()
        destination = Path(self.destination.get()).expanduser()
        if not url:
            messagebox.showwarning(
                self._t("link_required_title"), self._t("link_required")
            )
            self.url_entry.focus_set()
            return
        if not self.metadata:
            messagebox.showwarning(
                self._t("inspect_error_title"), self._t("checking")
            )
            self._inspect_now()
            return
        if self.quality.get() not in QUALITIES:
            messagebox.showwarning(
                self._t("invalid_quality_title"), self._t("quality_invalid")
            )
            return

        playlist_start = playlist_end = None
        if self.playlist_enabled.get():
            try:
                playlist_start, playlist_end = parse_playlist_range(
                    self.playlist_start.get(),
                    self.playlist_end.get(),
                    self.language.get(),
                )
            except ValueError as error:
                messagebox.showwarning(self._t("range_error_title"), str(error))
                return

        try:
            destination.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            messagebox.showerror(
                self._t("destination_error_title"), str(error)
            )
            return

        try:
            ffmpeg_location = find_ffmpeg()
        except (ImportError, OSError) as error:
            messagebox.showerror(
                self._t("ffmpeg_error_title"),
                self._t("ffmpeg_error", error=error),
            )
            return

        self.is_downloading = True
        self.download_button.configure(state="disabled")
        self.inspect_button.configure(state="disabled")
        self.progress.set(0)
        self.status.set(self._t("starting"))
        threading.Thread(
            target=self._download,
            args=(
                url,
                destination,
                self.quality.get(),
                ffmpeg_location,
                self.playlist_enabled.get(),
                playlist_start,
                playlist_end,
                self.language.get(),
            ),
            daemon=True,
        ).start()

    def _download(
        self, url, destination, quality, ffmpeg_location, playlist,
        playlist_start, playlist_end, language
    ):
        try:
            import yt_dlp
        except ImportError as error:
            self.events.put(("error", str(error)))
            return
        try:
            options = build_download_options(
                destination,
                quality,
                lambda data: self._progress_hook(data, language),
                ffmpeg_location,
                playlist,
                playlist_start,
                playlist_end,
            )
            with yt_dlp.YoutubeDL(options) as downloader:
                downloader.download([url])
        except (OSError, ValueError, yt_dlp.utils.DownloadError) as error:
            self.events.put(("error", str(error)))
        else:
            self.events.put(("complete", str(destination)))

    def _progress_hook(self, data, language):
        if data.get("status") == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            downloaded = data.get("downloaded_bytes", 0)
            percent = downloaded * 100 / total if total else 0
            speed = data.get("speed")
            key = "downloading_speed" if speed else "downloading"
            message = TEXTS[key][0 if language == "ar" else 1].format(
                percent=percent,
                speed=speed / 1024 / 1024 if speed else 0,
            )
            self.events.put(("progress", percent, message))
        elif data.get("status") == "finished":
            message = TEXTS["preparing"][0 if language == "ar" else 1]
            self.events.put(("progress", 100, message))

    def _process_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                if event[0] == "progress":
                    self.progress.set(max(0, min(event[1] / 100, 1)))
                    self.status.set(event[2])
                elif event[0] == "inspection":
                    _, generation, url, metadata, thumbnail = event
                    if (
                        generation != self.inspect_generation
                        or url != self.url.get().strip()
                    ):
                        continue
                    self.metadata = metadata
                    self.platform.set(metadata["platform"])
                    kind_key = "playlist" if metadata["is_playlist"] else "video"
                    self.media_type.set(self._t(kind_key))
                    self.media_title.set(metadata["title"])
                    self.playlist_enabled.set(metadata["is_playlist"])
                    self._toggle_playlist_options()
                    self.preview_image = thumbnail
                    if thumbnail:
                        self._display_thumbnail(thumbnail)
                    else:
                        self.thumbnail_label.configure(
                            text=self._t("thumbnail_error")
                        )
                    self.status.set(
                        self._t(
                            "detected",
                            platform=metadata["platform"],
                            kind=self._t(kind_key),
                        )
                    )
                    self.inspect_button.configure(state="normal")
                    self.download_button.configure(
                        state="normal" if not self.is_downloading else "disabled",
                        text=self._download_button_text(),
                    )
                elif event[0] == "inspection_error":
                    _, generation, url, error = event
                    if (
                        generation != self.inspect_generation
                        or url != self.url.get().strip()
                    ):
                        continue
                    self.metadata = None
                    self.platform.set("")
                    self.media_type.set("")
                    self.media_title.set("")
                    self.status.set(self._t("inspect_error", error=error))
                    self.inspect_button.configure(state="normal")
                    self.download_button.configure(state="disabled")
                elif event[0] == "complete":
                    self.is_downloading = False
                    self.inspect_button.configure(state="normal")
                    self.download_button.configure(
                        state="normal" if self.metadata else "disabled"
                    )
                    self.status.set(self._t("complete_status", path=event[1]))
                    messagebox.showinfo(
                        self._t("complete_title"),
                        self._t("complete_message", path=event[1]),
                    )
                elif event[0] == "error":
                    self.is_downloading = False
                    self.inspect_button.configure(state="normal")
                    self.download_button.configure(
                        state="normal" if self.metadata else "disabled"
                    )
                    self.status.set(self._t("failed"))
                    messagebox.showerror(self._t("download_error_title"), event[1])
        except queue.Empty:
            pass
        self.after(100, self._process_events)


def main():
    app = DownloaderApp()
    app.mainloop()


if __name__ == "__main__":
    main()
