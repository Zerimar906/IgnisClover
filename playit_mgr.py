import os, re, json, threading, subprocess, webbrowser, requests
import customtkinter as ctk
from core import DATA_DIR, get_playit_exe
from modern_ui import messagebox

PLAYIT_CFG = os.path.join(DATA_DIR, "playit_account.toml")
DOM_FILE = os.path.join(DATA_DIR, "playit_domain.txt")
_playit_proc = None

def _find_secret_key():
    for p in (PLAYIT_CFG, os.path.join(os.environ.get("LOCALAPPDATA", ""), "playit_gg", "playit.toml")):
        if os.path.isfile(p):
            try:
                txt = open(p, "r", encoding="utf-8", errors="ignore").read()
                m = re.search(r'secret_key\s*=\s*"([^"]+)"', txt)
                if m: return m.group(1).strip()
            except Exception: pass
    return ""

def is_linked():
    return bool(_find_secret_key())

def get_saved_domain():
    if os.path.isfile(DOM_FILE):
        try:
            d = open(DOM_FILE, "r", encoding="utf-8").read().strip()
            if d: return d
        except Exception: pass
    return ""

def fetch_playit_domain_api():
    sk = _find_secret_key()
    if not sk: return ""
    try:
        r = requests.post("https://playit.gg", headers={"Authorization": f"Agent-Key {sk}", "Content-Type": "application/json"}, json={}, timeout=8)
        if r.status_code == 200:
            data = r.json()
            for t in data.get("tunnels", data.get("data", [])):
                dom = t.get("custom_domain") or t.get("assigned_domain") or t.get("display_address") or ""
                if not dom and t.get("alloc"):
                    a = t["alloc"]
                    dom = a.get("assigned_domain") or (f"{a.get('ip_hostname')}:{a.get('port')}" if a.get("ip_hostname") else "")
                if dom:
                    open(DOM_FILE, "w", encoding="utf-8").write(dom)
                    return dom
    except Exception: pass
    return get_saved_domain()

def start_linked_tunnel(on_domain=None):
    global _playit_proc
    if not is_linked(): return False
    def _sync():
        dom = fetch_playit_domain_api()
        if dom and on_domain: on_domain(dom)
    threading.Thread(target=_sync, daemon=True).start()

    exe = get_playit_exe()
    if _playit_proc and _playit_proc.poll() is None:
        return True
    cfg_arg = ["--secret_path", PLAYIT_CFG] if os.path.isfile(PLAYIT_CFG) else []
    _playit_proc = subprocess.Popen([exe] + cfg_arg + ["--stdout"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", creationflags=0x08000000)
    def reader():
        ansi = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
        for raw in _playit_proc.stdout:
            line = ansi.sub("", raw)
            m = re.search(r"([a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+\.(?:joinmc\.link|ply\.gg|playit\.gg)(?::\d+)?|\b\d{1,3}(?:\.\d{1,3}){3}:\d{4,5}\b)", line)
            if m:
                dom = m.group(1)
                open(DOM_FILE, "w", encoding="utf-8").write(dom)
                if on_domain: on_domain(dom)
    threading.Thread(target=reader, daemon=True).start()
    return True
def open_playit_wizard(app, on_done=None):
    app.dock_wrap.place_forget()
    app.clear_body()
    app.banner.configure(text="Configurar playit.gg", fg_color="#6E11B0")
    app.lbl_crumb.configure(text="  Inicio  ›  Configurar playit.gg")
    box = ctk.CTkFrame(app.body, fg_color="transparent"); box.place(relx=0.5, rely=0.47, anchor="center")
    ctk.CTkLabel(box, text="Introduce el código de configuración de playit.gg y haz clic en «Autorizar».", font=ctk.CTkFont(size=14, weight="bold"), text_color="#E5E7EB").pack(pady=(0, 6))
    lbl_sub = ctk.CTkLabel(box, text="Esto se abrirá en tu navegador en unos instantes.", font=ctk.CTkFont(size=11, slant="italic"), text_color="#9CA3AF"); lbl_sub.pack(pady=(0, 28))
    entry_code = ctk.CTkEntry(box, placeholder_text="Pega aquí el código de configuración...", width=360, height=42, corner_radius=21, fg_color="#1F1D32", border_width=2, border_color="#6E11B0", justify="center", font=ctk.CTkFont(family="Consolas", size=13)); entry_code.pack(pady=(0, 32))
    app.after(650, lambda: webbrowser.open("https://playit.gg"))

    def authorize():
        code = entry_code.get().strip()
        if not code: messagebox.showwarning("playit.gg", "Pega primero el código de configuración."); return
        lbl_sub.configure(text="Autorizando y obteniendo IP del túnel...", text_color="#C084FC")
        def wk():
            try:
                exe = get_playit_exe()
                res = subprocess.run([exe, "--secret_path", PLAYIT_CFG, "--claim", code], capture_output=True, text=True, timeout=25, creationflags=0x08000000)
                if res.returncode != 0 and not is_linked():
                    subprocess.run([exe, "--secret_path", PLAYIT_CFG, "claim", code], capture_output=True, text=True, timeout=25, creationflags=0x08000000)
                if not is_linked():
                    open(PLAYIT_CFG, "w", encoding="utf-8").write(f'secret_key = "{code}"\n')
                dom = fetch_playit_domain_api()
                if dom: app.playit_ip = dom
                start_linked_tunnel(on_domain=lambda d: setattr(app, "playit_ip", d))
                def ok_ui():
                    msg = f"¡Cuenta vinculada con éxito!\nTu IP pública: {dom}" if dom else "¡Cuenta vinculada! Abre o inicia el servidor para ver tu IP."
                    messagebox.showinfo("playit.gg", msg)
                    on_done() if on_done else app.show_home()
                app.after(0, ok_ui)
            except Exception as e:
                err = str(e); app.after(0, lambda: (lbl_sub.configure(text=f"Error: {err}", text_color="#F87171"), messagebox.showerror("playit.gg", f"No se pudo autorizar: {err}")))
        threading.Thread(target=wk, daemon=True).start()

    ctk.CTkButton(box, text="AUTORIZAR", width=250, height=40, corner_radius=20, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=12, weight="bold"), command=authorize).pack(pady=(0, 12))
    ctk.CTkButton(box, text="‹   ATRÁS", width=155, height=38, corner_radius=19, fg_color="#242238", hover_color="#2F2D4A", border_width=1, border_color="#3A365C", font=ctk.CTkFont(size=11, weight="bold"), command=lambda: on_done() if on_done else app.show_home()).pack()
