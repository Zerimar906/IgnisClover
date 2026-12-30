import webbrowser, threading, requests
from core import APP_NAME, VER
from modern_ui import messagebox

REPO = "Zerimar906/IgnisClover"

def check_github_updates(app, silent=True):
    def wk():
        try:
            api_url = f"https://github.com{REPO}/releases/latest"
            r = requests.get(api_url, headers={"User-Agent": f"{APP_NAME}/{VER}"}, timeout=10)
            if r.status_code != 200:
                if not silent:
                    app.after(0, lambda: messagebox.showinfo(APP_NAME, f"Ya tienes la última versión instalada (v{VER})."))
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
                    if messagebox.askyesno(APP_NAME, f"¡Nueva versión disponible: v{tag}!\n(Tu versión actual es v{VER})\n\n¿Deseas descargar el nuevo instalador ahora?"):
                        webbrowser.open(dl_url)
                app.after(0, ask_dl)
            elif not silent:
                app.after(0, lambda: messagebox.showinfo(APP_NAME, f"Ya tienes la última versión instalada (v{VER})."))
        except Exception:
            if not silent:
                app.after(0, lambda: messagebox.showinfo(APP_NAME, f"Versión actual: v{VER} (sin conexión a GitHub)."))
    threading.Thread(target=wk, daemon=True).start()
