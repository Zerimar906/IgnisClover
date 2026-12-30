import os, re, threading, subprocess, webbrowser
import customtkinter as ctk
from core import DATA_DIR, get_playit_exe
from modern_ui import messagebox

PLAYIT_CFG = os.path.join(DATA_DIR, "playit_account.toml")
_playit_proc = None

def is_linked():
    if os.path.isfile(PLAYIT_CFG) and os.path.getsize(PLAYIT_CFG) > 20:
        return True
    std_toml = os.path.join(os.environ.get("LOCALAPPDATA", ""), "playit_gg", "playit.toml")
    return os.path.isfile(std_toml) and os.path.getsize(std_toml) > 20

def open_playit_wizard(app, on_done=None):
    app.dock_wrap.place_forget()
    app.clear_body()
    app.banner.configure(text="Configurar playit.gg", fg_color="#6E11B0")
    app.lbl_crumb.configure(text="  Inicio  ›  Configurar playit.gg")

    box = ctk.CTkFrame(app.body, fg_color="transparent")
    box.place(relx=0.5, rely=0.47, anchor="center")

    ctk.CTkLabel(box, text="Introduce el código de configuración de playit.gg y haz clic en «Autorizar».", font=ctk.CTkFont(size=14, weight="bold"), text_color="#E5E7EB").pack(pady=(0, 6))
    lbl_sub = ctk.CTkLabel(box, text="Esto se abrirá en tu navegador en unos instantes.", font=ctk.CTkFont(size=11, slant="italic"), text_color="#9CA3AF")
    lbl_sub.pack(pady=(0, 28))

    entry_code = ctk.CTkEntry(box, placeholder_text="Pega aquí el código de configuración...", width=360, height=42, corner_radius=21, fg_color="#1F1D32", border_width=2, border_color="#6E11B0", justify="center", font=ctk.CTkFont(family="Consolas", size=13))
    entry_code.pack(pady=(0, 32))

    app.after(650, lambda: webbrowser.open("https://playit.gg"))

    def authorize():
        code = entry_code.get().strip()
        if not code:
            messagebox.showwarning("playit.gg", "Pega primero el código de configuración que aparece en tu navegador.")
            return
        lbl_sub.configure(text="Autorizando código con playit.gg...", text_color="#C084FC")
        def wk():
            try:
                exe = get_playit_exe()
                res = subprocess.run([exe, "--secret_path", PLAYIT_CFG, "--claim", code], capture_output=True, text=True, timeout=25, creationflags=0x08000000)
                if res.returncode != 0 and not is_linked():
                    subprocess.run([exe, "--secret_path", PLAYIT_CFG, "claim", code], capture_output=True, text=True, timeout=25, creationflags=0x08000000)
                if not is_linked():
                    with open(PLAYIT_CFG, "w", encoding="utf-8") as f:
                        f.write(f'secret_key = "{code}"\n')
                def ok_ui():
                    messagebox.showinfo("playit.gg", "¡Cuenta vinculada con éxito! Tu servidor usará los túneles de tu cuenta.")
                    on_done() if on_done else app.show_home()
                app.after(0, ok_ui)
            except Exception as e:
                err = str(e)
                app.after(0, lambda: (lbl_sub.configure(text=f"Error: {err}", text_color="#F87171"), messagebox.showerror("playit.gg", f"No se pudo autorizar: {err}")))
        threading.Thread(target=wk, daemon=True).start()

    ctk.CTkButton(box, text="AUTORIZAR", width=250, height=40, corner_radius=20, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=12, weight="bold"), command=authorize).pack(pady=(0, 12))
    ctk.CTkButton(box, text="‹   ATRÁS", width=155, height=38, corner_radius=19, fg_color="#242238", hover_color="#2F2D4A", border_width=1, border_color="#3A365C", font=ctk.CTkFont(size=11, weight="bold"), command=lambda: on_done() if on_done else app.show_home()).pack()

def get_saved_domain():
    dom_f = os.path.join(DATA_DIR, "playit_domain.txt")
    if os.path.isfile(dom_f):
        with open(dom_f, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""

def start_linked_tunnel(on_domain=None):
    global _playit_proc
    if not is_linked():
        return False
    exe = get_playit_exe()
    if _playit_proc and _playit_proc.poll() is None:
        dom = get_saved_domain()
        if dom and on_domain: on_domain(dom)
        return True
    _playit_proc = subprocess.Popen([exe, "--secret_path", PLAYIT_CFG, "--stdout"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, creationflags=0x08000000)
    def reader():
        dom_f = os.path.join(DATA_DIR, "playit_domain.txt")
        ansi = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
        for raw_line in _playit_proc.stdout:
            line = ansi.sub("", raw_line)
            m = re.search(r"([a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+\.(?:joinmc\.link|ply\.gg|playit\.gg)(?::\d+)?)", line)
            if m:
                dom = m.group(1)
                with open(dom_f, "w", encoding="utf-8") as f:
                    f.write(dom)
                if on_domain:
                    on_domain(dom)
    threading.Thread(target=reader, daemon=True).start()
    return True
