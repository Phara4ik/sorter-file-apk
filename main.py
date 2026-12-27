import os
import shutil
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.metrics import dp

ROOT = "/storage/emulated/0"
SKIP = {".thumbnails", "cache", ".cache", "LOST.DIR", "Android"}
EXTS = {
    "Все": None,
    "Фото": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"},
    "Видео": {".mp4", ".mkv", ".avi", ".mov", ".3gp"},
    "Музыка": {".mp3", ".wav", ".flac", ".ogg", ".aac"},
    "Документы": {".pdf", ".txt", ".docx", ".xlsx", ".pptx", ".csv"},
    "APK": {".apk"},
}


def hs(n):
    for u in ("Б", "КБ", "МБ", "ГБ", "ТБ"):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} ПБ"


class FileSorterApp(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=dp(8), spacing=dp(6), **kw)
        self.files, self.folders = [], []
        self.mode = "files"
        self.ext_filter = "Все"
        self.query = ""

        self.status = Label(text="Готов", size_hint=(1, None), height=dp(34), font_size="14sp")
        self.add_widget(self.status)

        scan = Button(text="Сканировать", size_hint=(1, None), height=dp(48), font_size="18sp")
        scan.bind(on_press=self.start_scan)
        self.add_widget(scan)

        row = BoxLayout(size_hint=(1, None), height=dp(42), spacing=dp(6))
        self.mode_btn = Button(text="Режим: Файлы", font_size="15sp")
        self.mode_btn.bind(on_press=self.toggle_mode)
        row.add_widget(self.mode_btn)

        self.filter_btn = Button(text="Фильтр: Все", font_size="15sp")
        self.filter_btn.bind(on_press=self.cycle_filter)
        row.add_widget(self.filter_btn)
        self.add_widget(row)

        self.search = TextInput(hint_text="Поиск по имени...", multiline=False,
                                size_hint=(1, None), height=dp(42), font_size="15sp")
        self.search.bind(text=self.on_search)
        self.add_widget(self.search)

        self.scroll = ScrollView()
        self.box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(4))
        self.box.bind(minimum_height=self.box.setter("height"))
        self.scroll.add_widget(self.box)
        self.add_widget(self.scroll)

    def start_scan(self, *a):
        self.status.text = "Сканирование..."
        self.box.clear_widgets()
        Clock.schedule_once(lambda dt: self.scan(), 0.1)

    def scan(self):
        files, fsizes = [], {}
        for d, dirs, names in os.walk(ROOT, onerror=lambda e: None):
            dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
            total = 0
            for n in names:
                p = os.path.join(d, n)
                try:
                    s = os.path.getsize(p)
                    files.append((s, p))
                    total += s
                except OSError:
                    pass
            if total:
                fsizes[d] = total
        files.sort(reverse=True)
        self.files = files
        self.folders = sorted(((s, p) for p, s in fsizes.items()), reverse=True)
        self.refresh()

    def toggle_mode(self, *a):
        self.mode = "folders" if self.mode == "files" else "files"
        self.mode_btn.text = "Режим: Папки" if self.mode == "folders" else "Режим: Файлы"
        self.refresh()

    def cycle_filter(self, *a):
        keys = list(EXTS.keys())
        i = (keys.index(self.ext_filter) + 1) % len(keys)
        self.ext_filter = keys[i]
        self.filter_btn.text = f"Фильтр: {self.ext_filter}"
        self.refresh()

    def on_search(self, inst, val):
        self.query = val.strip().lower()
        self.refresh()

    def refresh(self):
        self.box.clear_widgets()
        exts = EXTS.get(self.ext_filter)
        if self.mode == "files":
            data = [(s, p) for s, p in self.files if self.query in os.path.basename(p).lower()
                    and (exts is None or os.path.splitext(p)[1].lower() in exts)]
        else:
            data = [(s, p) for s, p in self.folders if self.query in os.path.basename(p).lower()]
        self.status.text = f"Показано: {len(data)}"
        for s, p in data[:300]:
            lbl = Label(text=f"{hs(s):>9}  {os.path.basename(p) if self.mode=='files' else p}",
                        size_hint_y=None, height=dp(46), font_size="13sp",
                        halign="left", valign="middle")
            lbl.bind(size=lambda inst, v: setattr(inst, "text_size", (v[0], None)))
            self.box.add_widget(lbl)


class SortApp(App):
    def build(self):
        return FileSorterApp()


if __name__ == "__main__":
    SortApp().run()