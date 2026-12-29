import os, webbrowser, threading, requests
from core import APP_NAME, VER
from modern_ui import messagebox

REPO = "Zerimar906/IgnisClover"

def check_github_updates(app, silent=True):
    def wk():
        try:
            r = requests.get(f"https://github.com{REPO}/releases/latest", timeout=10)
            if r.status_code != 200:
                if not silent:
                    app.after(0, lambda: messagebox.showinfo(APP_NAME, f"Ya tienes la \u00faltima versi\u00f3n instalada (v{VER})."))
                return
            data = r.json()
            tag = data.get("tag_name", "").lstrip("vV").strip()
            if tag and tag != VER:
                dl_url = data.get("html_url", f"https://github.com{REPO}/releases/latest")
                for a in data.get("assets", []):
                    if a.get("name", "").lower().endswith(".exe"):
                        dl_url = a.get("browser_download_url", dl_url)
                        break
                def ask_dl():
                    if messagebox.askyesno(APP_NAME, f"\u00a1Nueva versi\u00f3n disponible: v{tag}!\n(Tu versi\u00f3n actual es v{VER})\n\n\u00bfDeseas descargar el nuevo instalador ahora?"):
                        webbrowser.open(dl_url)
                app.after(0, ask_dl)
            elif not silent:
                app.after(0, lambda: messagebox.showinfo(APP_NAME, f"Ya tienes la \u00faltima versi\u00f3n instalada (v{VER})."))
        except Exception:
            if not silent:
                app.after(0, lambda: messagebox.showinfo(APP_NAME, f"Versi\u00f3n actual: v{VER} (sin conexi\u00f3n a GitHub)."))
    threading.Thread(target=wk, daemon=True).start()
