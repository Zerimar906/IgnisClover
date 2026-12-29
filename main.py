import os, sys
if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(sys.executable))
from playit_mgr import open_playit_wizard, is_linked, start_linked_tunnel, get_saved_domain, get_saved_domain
from modern_ui import ModernDropdown
from audio_fx import SFX

import customtkinter as ctk
_orig_ctk_btn_init = ctk.CTkButton.__init__
def _sfx_ctk_btn_init(self, *args, **kwargs):
    _orig_ctk_btn_init(self, *args, **kwargs)
    try:
        self.bind("<Enter>", lambda e: SFX.play_ui("hov"), add="+")
        self.bind("<Button-1>", lambda e: SFX.play_ui("clk"), add="+")
    except Exception:
        pass
ctk.CTkButton.__init__ = _sfx_ctk_btn_init

def _inherit_parent_bg(args, kwargs):
    if "bg_color" not in kwargs:
        try:
            parent = args[0] if args else kwargs.get("master")
            while parent is not None and hasattr(parent, "cget"):
                p_fg = parent.cget("fg_color")
                if p_fg and p_fg != "transparent":
                    kwargs["bg_color"] = p_fg
                    break
                parent = getattr(parent, "master", None)
        except Exception:
            pass

for _cls in (ctk.CTkButton, ctk.CTkEntry, ctk.CTkSwitch, ctk.CTkFrame):
    _orig_init = _cls.__init__
    def _make_patched(orig, cls_ref):
        def _patched(self, *args, **kwargs):
            if cls_ref is not ctk.CTkFrame and "corner_radius" not in kwargs:
                kwargs["corner_radius"] = 18
            _inherit_parent_bg(args, kwargs)
            orig(self, *args, **kwargs)
        return _patched
    _cls.__init__ = _make_patched(_orig_init, _cls)


import os, sys
if hasattr(sys, "_MEIPASS"): os.chdir(sys._MEIPASS)
import os, sys
_BASE = getattr(sys, '_MEIPASS', os.path.abspath('.'))
def _asset(p): return os.path.join(_BASE, p)
import sys
BASE_DIR = getattr(sys, '_MEIPASS', os.path.abspath('.'))
def asset(rel): return os.path.join(BASE_DIR, rel)
from wizard_ui import run_wizard_home
import os, re, json, time, shutil, zipfile, threading, subprocess, webbrowser, ctypes
from datetime import datetime
from tkinter import filedialog
from modern_ui import messagebox
from PIL import Image, ImageTk
import customtkinter as ctk
import psutil
from core import APP_NAME, AUTHOR, DATA_DIR, ANSI_RE, load_servers, save_servers, get_uuid, install_core, get_playit_exe
from views_extra import AddonsIntegratedView, CoreSwitchDialog
from features_v10 import read_prop, write_prop, ConfigFilesDialog, WorldManagerDialog, ScriptsView, render_global_settings

try: ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception: pass

ctk.set_appearance_mode("dark")
ctk.set_widget_scaling(1.30)
ctk.set_window_scaling(1.0)
VER = "11.0.0"
P = {"bg": "#171624", "card": "#212033", "elev": "#2B2942", "bdr": "#383654", "red": "#9F0712", "red_l": "#DC2626", "purp": "#6E11B0", "purp_l": "#9333EA", "txt": "#F8FAFC", "mut": "#9CA3AF"}

class IgnisClover(ctk.CTk):
    def __init__(self):
        super().__init__()
        pass
        self.title(f"{APP_NAME} v{VER} - Created by {AUTHOR}")
        self.geometry("1220x770"); self.minsize(1040, 690); self.configure(fg_color="#141322")
        try: self.iconbitmap("assets/clover.ico"); self.wm_iconphoto(True, ImageTk.PhotoImage(file="assets/app_icon.png"))
        except Exception: pass
        self.servers = load_servers(); self.srv = None
        self.proc = None; self.ps = None; self.playit = None; self.playit_ip = None; self.playit_claim = None
        self.running = False; self.t0 = None; self.acl_mode = "OPERADORES"; self.logs_cache = []
        names = ["home","back","console","backups","acl","addons","plugins","settings","play","restart","stop","folder","download","import","trash"]
        self.ico = {n: ctk.CTkImage(Image.open(f"assets/{n}.png"), size=(20, 20)) for n in names}
        self.ico_big = {n: ctk.CTkImage(Image.open(f"assets/{n}.png"), size=(25, 25)) for n in names}
        self.clover_frames = [ctk.CTkImage(Image.open(f"assets/clover_{i}.png"), size=(62, 62)) for i in range(28)]

        self.banner = ctk.CTkLabel(self, text=f"{APP_NAME}  •  Created by {AUTHOR}", height=28, fg_color=P["red"], text_color="#FFFFFF", font=ctk.CTkFont(size=13, weight="bold"))
        self.banner.pack(fill="x")
        self.body = ctk.CTkFrame(self, fg_color="#141322", bg_color="#141322"); self.body.pack(fill="both", expand=True)

        self.dock_wrap = ctk.CTkFrame(self, fg_color="transparent")
        self.dock = ctk.CTkFrame(self.dock_wrap, fg_color="#11101B", corner_radius=24, border_width=1, border_color=P["bdr"]); self.dock.pack(pady=4)
        self.dock_btns = {}
        for key, ic in [("home","back"), ("console","console"), ("backups","backups"), ("acl","acl"), ("addons","addons"), ("plugins","plugins"), ("scripts","folder"), ("settings","settings")]:
            b = ctk.CTkButton(self.dock, text="", image=self.ico[ic], width=42, height=36, corner_radius=18, fg_color="transparent", hover_color=P["elev"], command=lambda k=key: self.nav(k))
            b.pack(side="left", padx=4, pady=4); self.dock_btns[key] = b; self.bind_zoom(b)

        self.footer = ctk.CTkFrame(self, fg_color="transparent", height=30); self.footer.pack(fill="x", padx=20, pady=(0, 8))
        self.lbl_crumb = ctk.CTkButton(self.footer, text="  Inicio", image=self.ico["home"], compound="left", height=28, corner_radius=14, fg_color="transparent", hover_color=P["elev"], text_color=P["mut"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: self.nav("home"))
        self.lbl_crumb.pack(side="left", pady=(22, 0))
        ctk.CTkLabel(self.footer, text=f"{APP_NAME} v{VER}  •  {AUTHOR}", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(side="right")

        self.after(1200, self.tick); self.show_home(); self.protocol("WM_DELETE_WINDOW", self.on_close)

    def bind_zoom(self, btn):
        ico = btn.cget("image")
        key = next((k for k, v in self.ico.items() if v == ico), None)
        base_col = btn.cget("fg_color")
        def on_in(e):
            if not btn.winfo_exists(): return
            if key: btn.configure(image=self.ico_big[key])
            if base_col != "transparent": btn.configure(fg_color=P["red_l"] if base_col==P["red"] else P["purp_l"])
        def on_out(e):
            if not btn.winfo_exists(): return
            if key: btn.configure(image=self.ico[key])
            if base_col != "transparent": btn.configure(fg_color=base_col)
        btn.bind("<Enter>", on_in); btn.bind("<Leave>", on_out)
    def animate_ui(self):
        if self._anim < len(self.clover_frames):
            if hasattr(self, "lbl_logo") and self.lbl_logo.winfo_exists():
                self.lbl_logo.configure(image=self.clover_frames[self._anim])
            self._anim += 1
            self.after(65, self.animate_ui)

    def clear_body(self):
        for w in self.body.winfo_children(): w.destroy()

    def animate_clover(self, step=0):
        if step < len(self.clover_frames) and hasattr(self, "clover_lbl") and self.clover_lbl.winfo_exists():
            self.clover_lbl.configure(image=self.clover_frames[step])
            self.after(45, lambda: self.animate_clover(step + 1))

    def show_home(self):
        self.srv = None
        self.dock_wrap.place_forget()
        self.clear_body()
        self.banner.configure(text=f"{APP_NAME}  •  Created by {AUTHOR}", fg_color=P["purp"])
        self.lbl_crumb.configure(text="  Inicio")

        # Capa de sombra profunda detras de la ventana flotante
        float_win = ctk.CTkFrame(self.body, fg_color="#161524", bg_color=P["bg"], corner_radius=28, border_width=2, border_color="#6E11B0")
        float_win.place(relx=0.5, rely=0.5, anchor="center")

        box = ctk.CTkFrame(float_win, fg_color="transparent")
        box.pack(padx=44, pady=28)

        trow = ctk.CTkFrame(box, fg_color="transparent")
        trow.pack(pady=(0, 4))

        ico_path = "assets/app_icon_shadow.png" if os.path.isfile("assets/app_icon_shadow.png") else "assets/app_icon.png"
        self.clover_lbl = ctk.CTkLabel(trow, text="", image=ctk.CTkImage(Image.open(ico_path), size=(86, 86)))
        self.clover_lbl.pack(side="left", padx=(0, 14))
        self.animate_clover()

        tcol = ctk.CTkFrame(trow, fg_color="transparent")
        tcol.pack(side="left")
        r1 = ctk.CTkFrame(tcol, fg_color="transparent")
        r1.pack(anchor="w")
        ctk.CTkLabel(r1, text="ignis", font=ctk.CTkFont(size=46, weight="bold"), text_color="#E11D48").pack(side="left")
        ctk.CTkLabel(r1, text="-clover", font=ctk.CTkFont(size=46, weight="bold"), text_color="#A855F7").pack(side="left")
        ctk.CTkLabel(r1, text=f"  v{VER}", font=ctk.CTkFont(size=12, weight="bold"), text_color=P["mut"]).pack(side="left", pady=(18, 0))
        ctk.CTkLabel(tcol, text="«Forge & Paper unidos bajo el trébol de fuego»", font=ctk.CTkFont(size=12, slant="italic"), text_color="#C4B5FD").pack(anchor="w")

        ctk.CTkFrame(box, height=1, width=420, fg_color="#2D2B45").pack(pady=(12, 14))

        for txt, ic, col, cmd in [
            ("   CREAR UN NUEVO SERVIDOR", "addons", P["purp"], lambda: run_wizard_home(self)),
            ("   IMPORTAR SERVIDOR EXISTENTE", "folder", "#212033", self.import_srv),
            ("   CONFIGURACIÓN GLOBAL", "settings", "#212033", lambda: render_global_settings(self)),
            ("   SALIR", "stop", P["red"], self.on_close)
        ]:
            ctk.CTkButton(
                box, text=txt, image=self.ico[ic], compound="left",
                width=430, height=48, corner_radius=24,
                fg_color=col, hover_color=P["purp_l"] if col != P["red"] else P["red_l"],
                border_width=1, border_color="#3E3B5E",
                font=ctk.CTkFont(size=13, weight="bold"), command=cmd
            ).pack(pady=5)

        if self.servers:
            ctk.CTkLabel(box, text="GESTIONAR SERVIDORES", font=ctk.CTkFont(size=11, weight="bold"), text_color=P["mut"]).pack(pady=(12, 4))
            if len(self.servers) <= 3:
                sc = ctk.CTkFrame(box, fg_color="transparent")
                sc.pack()
            else:
                sc = ctk.CTkScrollableFrame(box, width=430, height=150, fg_color="transparent", scrollbar_button_color="#2D2B45", scrollbar_button_hover_color="#6E11B0")
                sc.pack()
            for srv in self.servers:
                ctk.CTkButton(
                    sc, text=f"  {srv['name']}   •   {srv['type']} {srv.get('mc_version', '1.20.1')}",
                    width=410, height=42, corner_radius=21,
                    fg_color="#212033", hover_color=P["purp"],
                    border_width=1, border_color="#3E3B5E",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    command=lambda x=srv: self.open_srv(x)
                ).pack(pady=3)

    def import_srv(self):
        fld = filedialog.askdirectory(title="Selecciona la carpeta de tu servidor")
        if not fld: return
        jars = [f for f in os.listdir(fld) if f.endswith(".jar")]
        dj = "server.jar" if "server.jar" in jars else (jars[0] if jars else "server.jar")
        tp = "Arclight" if (os.path.exists(os.path.join(fld, "arclight.conf")) or "arclight" in dj.lower()) else ("Forge" if os.path.exists(os.path.join(fld, "mods")) else "Paper")
        j17 = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "java", "oracle-java17", "bin", "java.exe")
        ns = {"id": str(int(time.time()*1000)), "name": os.path.basename(fld), "path": fld, "type": tp, "mc_version": "1.20.1", "jar": dj, "java": j17 if os.path.isfile(j17) else "java", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
        self.servers.append(ns); save_servers(self.servers); self.open_srv(ns)

    def open_srv(self, srv):
        if self.running and self.srv and self.srv["id"] != srv["id"]: messagebox.showwarning(APP_NAME, "Deten el servidor actual antes de cambiar."); return
        self.srv = srv; self.logs_cache = []; self.dock_wrap.pack(before=self.footer, pady=(2, 4)); self.nav("console")
        if srv.get("auto_start") and not self.running: self.after(400, self.start_srv)

    def nav(self, key):
        if getattr(self, 'console_expanded', False):
            self.console_expanded = False
            self.banner.pack(side='top', fill='x', before=self.body)
        if key == "home":
            if self.running: messagebox.showwarning(APP_NAME, "Deten el servidor antes de volver al inicio."); return
            self.show_home(); return
        for k, b in self.dock_btns.items():
            b.configure(fg_color=(P["purp"] if k in ["acl","addons","plugins","scripts"] else P["red"]) if k == key else "transparent")
        if key == "console": self.view_console()
        elif key == "backups": self.view_backups()
        elif key == "acl": self.view_acl()
        elif key == "addons": AddonsIntegratedView(self, "mods", "Gestor de mods")
        elif key == "plugins": AddonsIntegratedView(self, "plugins", "Gestor de plugins")
        elif key == "scripts": ScriptsView(self)
        elif key == "settings": self.view_settings()
    def view_console(self):
        self.clear_body()
        s = self.srv
        self.banner.configure(text=f"Consola en vivo: '{s['name']}'", fg_color=P["purp"])
        self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Consola")

        if not hasattr(self, "console_logs"):
            self.console_logs = []
        if not hasattr(self, "console_filter"):
            self.console_filter = "ALL"
        self.console_expanded = False

        top = ctk.CTkFrame(self.body, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=(8, 4))

        pill = ctk.CTkFrame(top, fg_color=P["card"], corner_radius=22, border_width=1, border_color=P["bdr"])
        pill.pack(side="left")
        ctk.CTkLabel(pill, text=f"  {s['name']}", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, padx=(16, 18), pady=(6, 0), sticky="w")
        self.btn_ip = ctk.CTkButton(pill, text=f"> {(self.playit_ip or get_saved_domain() or 'localhost:25565')}", height=20, fg_color="transparent", hover_color=P["elev"], text_color="#C084FC", font=ctk.CTkFont(size=11, weight="bold"), command=self.copy_ip)
        self.btn_ip.grid(row=1, column=0, padx=(12, 18), pady=(0, 6), sticky="w")
        ctk.CTkLabel(pill, text=f"{s['type'].lower()}\n{s.get('mc_version','1.20.1')}", text_color=P["mut"], font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=1, rowspan=2, padx=(10, 16))

        # Unica caja de texto de consola
        self.txt_console = ctk.CTkTextbox(
            self.body, fg_color="#11101B", corner_radius=20, border_width=1, border_color=P["bdr"],
            font=ctk.CTkFont(family="Consolas", size=12), wrap="word"
        )
        self.txt_console.pack(fill="both", expand=True, padx=24, pady=(4, 4))
        self.txt_console.tag_config("TEXT", foreground="#FFFFFF")
        self.txt_console.tag_config("PREF_INFO", foreground="#38BDF8")
        self.txt_console.tag_config("PREF_WARN", foreground="#FB923C")
        self.txt_console.tag_config("PREF_ERROR", foreground="#F87171")
        self.txt_console.configure(state="disabled")

        # Fila inferior 1: Entrada de comandos + Iniciar/Reiniciar/Detener
        cmd_row = ctk.CTkFrame(self.body, fg_color="transparent")
        cmd_row.pack(fill="x", padx=24, pady=(2, 4))

        self.ent_cmd = ctk.CTkEntry(cmd_row, placeholder_text="Escribe un comando (ej: op usuario, say Hola, gamemode creative)...", height=38, corner_radius=19, fg_color=P["card"], border_width=1, border_color=P["bdr"])
        self.ent_cmd.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.ent_cmd.bind("<Return>", lambda e: self.send_cmd())

        ctk.CTkButton(cmd_row, text="ENVIAR", width=90, height=38, corner_radius=19, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=self.send_cmd).pack(side="left", padx=(0, 6))
        ctk.CTkButton(cmd_row, text="INICIAR", image=self.ico["play"], compound="left", width=110, height=38, corner_radius=19, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=12, weight="bold"), command=self.start_srv).pack(side="left", padx=3)
        ctk.CTkButton(cmd_row, text="REINICIAR", image=self.ico["restart"], compound="left", width=120, height=38, corner_radius=19, fg_color=P["elev"], hover_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=self.restart_srv).pack(side="left", padx=3)
        ctk.CTkButton(cmd_row, text="DETENER", image=self.ico["stop"], compound="left", width=110, height=38, corner_radius=19, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(size=12, weight="bold"), command=self.stop_srv).pack(side="left", padx=(3, 0))

        # Fila inferior 2: Unica barra de filtros + Limpiar + Expandir
        flt_bar = ctk.CTkFrame(self.body, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
        flt_bar.pack(pady=(2, 4))

        self._flt_btns = {}
        filters = [
            ("ALL", "TODOS", "#6E11B0"),
            ("INFO", "INFO", "#3B82F6"),
            ("WARN", "WARN", "#EA580C"),
            ("ERROR", "ERROR", "#DC2626"),
        ]

        def apply_filter(mode):
            self.console_filter = mode
            for k, b in self._flt_btns.items():
                col_on = dict((x[0], x[2]) for x in filters)[k]
                b.configure(fg_color=col_on if k == mode else "transparent")
            self._render_console_buffer()

        for idx_f, (code, label, col_active) in enumerate(filters):
            btn_f = ctk.CTkButton(
                flt_bar, text=label, width=96, height=30, corner_radius=15,
                fg_color=col_active if self.console_filter == code else "transparent",
                hover_color=col_active, font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda m=code: apply_filter(m)
            )
            btn_f.pack(side="left", padx=(12 if idx_f == 0 else 4, 4), pady=5)
            self._flt_btns[code] = btn_f

        def clear_console():
            self.console_logs.clear()
            self._render_console_buffer()

        ctk.CTkButton(
            flt_bar, text="LIMPIAR", width=84, height=30, corner_radius=15,
            fg_color="#212033", hover_color="#9F0712", font=ctk.CTkFont(size=11, weight="bold"),
            command=clear_console
        ).pack(side="left", padx=4, pady=5)

        def toggle_expand():
            self.console_expanded = not self.console_expanded
            if self.console_expanded:
                top.pack_forget()
                self.banner.pack_forget()
                btn_exp.configure(text="CONTRAER", fg_color="#6E11B0")
            else:
                self.banner.pack(side="top", fill="x", before=self.body)
                top.pack(fill="x", padx=24, pady=(8, 4), before=self.txt_console)
                btn_exp.configure(text="EXPANDIR", fg_color="#212033")

        btn_exp = ctk.CTkButton(
            flt_bar, text="CONTRAER" if self.console_expanded else "EXPANDIR",
            width=94, height=30, corner_radius=15,
            fg_color="#6E11B0" if self.console_expanded else "#212033",
            hover_color="#9333EA", font=ctk.CTkFont(size=11, weight="bold"),
            command=toggle_expand
        )
        btn_exp.pack(side="left", padx=(4, 12), pady=5)

        self._render_console_buffer()

    def _classify_log(self, line):
        low = line.lower()
        if any(k in low for k in (" error]", "/error]", "[error]", "exception", "fatal", "caused by:", "traceback", "failed to", "stderr")):
            return "ERROR"
        if any(k in low for k in (" warn]", "/warn]", "[warn]", "warning", "deprecated", "mismatch", "can't keep up")):
            return "WARN"
        return "INFO"

    def _insert_colored_line(self, lvl, clean):
        pref_tag = f"PREF_{lvl}"
        # Caso Arclight/Forge: [03:49:41 INFO] [mixin]: mensaje -> [03:49:41 blanco, INFO] [mixin]: color, mensaje blanco
        m = re.match(r"^(\[\d{2}:\d{2}:\d{2}\s+)((?:INFO|WARN|ERROR|FATAL)\](?:\s*\[[^\]]+\])*:?\s*)(.*)$", clean)
        if m:
            self.txt_console.insert("end", m.group(1), "TEXT")
            self.txt_console.insert("end", m.group(2), pref_tag)
            self.txt_console.insert("end", m.group(3) + "\n", "TEXT")
            return
        # Caso Paper/Spigot/IgnisClover: [IgnisClover] mensaje
        m2 = re.match(r"^(\[[^\]]+\]:?\s*)(.*)$", clean)
        if m2:
            self.txt_console.insert("end", m2.group(1), pref_tag)
            self.txt_console.insert("end", m2.group(2) + "\n", "TEXT")
            return
        self.txt_console.insert("end", clean + "\n", "TEXT")

    def _render_console_buffer(self):
        if not hasattr(self, "txt_console") or not self.txt_console.winfo_exists():
            return
        flt = getattr(self, "console_filter", "ALL")
        self.txt_console.configure(state="normal")
        self.txt_console.delete("1.0", "end")
        for lvl, text_line in getattr(self, "console_logs", []):
            if flt == "ALL" or flt == lvl:
                self._insert_colored_line(lvl, text_line)
        self.txt_console.see("end")
        self.txt_console.configure(state="disabled")

    def copy_ip(self):
        ip = (self.playit_ip or get_saved_domain() or "localhost:25565")
        self.clipboard_clear()
        self.clipboard_append(ip)
        self.btn_ip.configure(text=f"> Copiado: {ip}")
        self.after(2000, lambda: self.btn_ip.configure(text=f"> {(self.playit_ip or get_saved_domain() or 'localhost:25565')}"))

    def log(self, line):
        clean = re.sub(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])", "", str(line)).rstrip("\r\n")
        if not clean:
            return
        if not hasattr(self, "console_logs"):
            self.console_logs = []
        lvl = self._classify_log(clean)
        self.console_logs.append((lvl, clean))
        if len(self.console_logs) > 1500:
            self.console_logs = self.console_logs[-1200:]
        flt = getattr(self, "console_filter", "ALL")
        if hasattr(self, "txt_console") and self.txt_console.winfo_exists():
            if flt == "ALL" or flt == lvl:
                self.txt_console.configure(state="normal")
                self._insert_colored_line(lvl, clean)
                self.txt_console.see("end")
                self.txt_console.configure(state="disabled")

    def tick(self):
        if getattr(self, "running", False) and getattr(self, "srv", None) and self.srv.get("auto_bkp"):
            iv = self.srv.get("auto_bkp_interval", "Cada 1 hora")
            mins_map = {"Cada 30 minutos": 30, "Cada 1 hora": 60, "Cada 3 horas": 180, "Cada 6 horas": 360}
            if iv in mins_map:
                now_ts = time.time()
                last_ts = getattr(self, "_last_auto_bkp", 0.0)
                if last_ts == 0.0:
                    self._last_auto_bkp = now_ts
                elif (now_ts - last_ts) >= mins_map[iv] * 60:
                    self._last_auto_bkp = now_ts
                    self.mk_bkp(silent=True)
        self.after(1200, self.tick)

    def send_raw(self, cmd):
        if getattr(self, "proc", None) and self.proc.poll() is None and self.proc.stdin:
            try:
                self.proc.stdin.write(cmd + "\n")
                self.proc.stdin.flush()
            except Exception:
                pass

    def send_cmd(self, fixed=None):
        cmd = fixed if fixed is not None else (self.ent_cmd.get().strip() if hasattr(self, "ent_cmd") else "")
        if not cmd:
            return
        if fixed is None and hasattr(self, "ent_cmd"):
            self.ent_cmd.delete(0, "end")
        self.log(f"> {cmd}")
        self.send_raw(cmd)

    def start_srv(self):
        if getattr(self, "running", False) or not getattr(self, "srv", None):
            return
        s = self.srv
        jar = os.path.join(s["path"], s.get("jar", "server.jar"))
        if not os.path.isfile(jar):
            messagebox.showerror(APP_NAME, f"No se encontró el archivo {s.get('jar', 'server.jar')}.")
            return
        open(os.path.join(s["path"], "eula.txt"), "w", encoding="utf-8").write("eula=true\n")
        ram = int(s.get("ram", 4)) or 4
        flags = [x for x in s.get("flags", "").split() if x]
        java_bin = s.get("java", "java") or "java"
        cmd = [java_bin, f"-Xmx{ram}G", f"-Xms{max(1, ram//2)}G"] + flags + ["-jar", os.path.basename(jar), "nogui"]

        self.running = True
        self._last_auto_bkp = time.time()
        self.log(f"[IgnisClover] Iniciando servidor '{s['name']}' ({ram} GB RAM)...")

        if is_linked():
            def _set_dom(d):
                self.playit_ip = d
                self.after(0, lambda: self.btn_ip.configure(text=f"> {d}") if hasattr(self, "btn_ip") and self.btn_ip.winfo_exists() else None)
            start_linked_tunnel(on_domain=_set_dom)

        def reader():
            try:
                self.proc = subprocess.Popen(
                    cmd, cwd=s["path"], stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace",
                    creationflags=0x08000000
                )
                for line in self.proc.stdout:
                    self.after(0, lambda l=line: self.log(l))
                self.proc.wait()
            except Exception as e:
                err = str(e)
                self.after(0, lambda: self.log(f"[ERROR] No se pudo iniciar Java: {err}"))
            finally:
                self.running = False
                self.after(0, lambda: self.log("[IgnisClover] Servidor detenido."))

        threading.Thread(target=reader, daemon=True).start()

    def stop_srv(self):
        if getattr(self, "srv", None) and self.srv.get("auto_bkp") and self.srv.get("auto_bkp_interval") == "Al detener el servidor":
            self.mk_bkp(silent=True)
        if getattr(self, "proc", None) and self.proc.poll() is None:
            self.log("[IgnisClover] Deteniendo servidor...")
            self.send_raw("stop")

    def restart_srv(self):
        if not getattr(self, "running", False):
            self.start_srv()
            return
        self.stop_srv()
        def _wait_and_start():
            for _ in range(30):
                if not getattr(self, "running", False):
                    break
                time.sleep(0.5)
            self.after(0, self.start_srv)
        threading.Thread(target=_wait_and_start, daemon=True).start()

    def view_acl(self):
        self.clear_body(); s = self.srv; self.banner.configure(text=f"Gestor de control de acceso: '{s['name']}'", fg_color=P["purp"]); self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Control de acceso")
        top = ctk.CTkFrame(self.body, fg_color="transparent"); top.pack(pady=(14, 6))
        opt = ModernDropdown(top, values=["OPERADORES", "WHITELIST", "BANEADOS"], width=180, height=36, corner_radius=18, fg_color=P["card"], button_color=P["purp"], command=lambda v: (setattr(self, "acl_mode", v), self.render_acl())); opt.set(self.acl_mode); opt.pack(side="left", padx=6)
        self.ent_acl = ctk.CTkEntry(top, placeholder_text="buscar o anadir jugador...", width=250, height=36, corner_radius=18, fg_color=P["card"], border_width=1, border_color=P["bdr"]); self.ent_acl.pack(side="left", padx=6); self.ent_acl.bind("<Return>", lambda e: self.add_acl())
        ctk.CTkButton(top, text="ANADIR REGLA", width=135, height=36, corner_radius=18, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(weight="bold"), command=self.add_acl).pack(side="left", padx=4)
        main_split = ctk.CTkFrame(self.body, fg_color="transparent"); main_split.pack(fill="both", expand=True, padx=30, pady=8)
        self.acl_grid = ctk.CTkScrollableFrame(main_split, fg_color="transparent"); self.acl_grid.pack(side="left", fill="both", expand=True, padx=(0, 12))
        self.acl_detail = ctk.CTkFrame(main_split, width=280, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); self.acl_detail.pack(side="right", fill="y"); self.acl_detail.pack_propagate(False)
        ctk.CTkLabel(self.acl_detail, text="haz clic en una regla\npara inspeccionarla", text_color=P["mut"], font=ctk.CTkFont(slant="italic")).place(relx=0.5, rely=1.0, y=-34, anchor="center")
        self.render_acl()

    def inspect_acl(self, fn, item):
        for w in self.acl_detail.winfo_children(): w.destroy()
        ctk.CTkLabel(self.acl_detail, text=item.get("name","?"), font=ctk.CTkFont(size=16, weight="bold"), text_color="#C084FC").pack(pady=(22, 6))
        ctk.CTkLabel(self.acl_detail, text=f"UUID:\n{item.get('uuid','?')}", font=ctk.CTkFont(size=10), text_color=P["mut"]).pack(pady=6)
        if "level" in item: ctk.CTkLabel(self.acl_detail, text=f"Nivel OP: {item['level']}", font=ctk.CTkFont(size=13, weight="bold")).pack(pady=4)
        ctk.CTkButton(self.acl_detail, text="ELIMINAR REGLA", width=180, height=36, corner_radius=18, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(weight="bold"), command=lambda: self.del_acl(fn, item.get("name",""))).pack(pady=20)

    def add_acl(self):
        u = self.ent_acl.get().strip()
        if not u: return
        self.ent_acl.delete(0, "end")
        if self.running and self.proc:
            c = f"op {u}" if self.acl_mode == "OPERADORES" else (f"whitelist add {u}" if self.acl_mode == "WHITELIST" else f"ban {u}"); self.send_raw(c); self.after(600, self.render_acl)
        else:
            def wk():
                uid = get_uuid(u); fn = "ops.json" if self.acl_mode == "OPERADORES" else ("whitelist.json" if self.acl_mode == "WHITELIST" else "banned-players.json"); fp = os.path.join(self.srv["path"], fn)
                arr = json.load(open(fp, "r", encoding="utf-8")) if os.path.isfile(fp) else []
                if not any(x.get("name","").lower() == u.lower() for x in arr):
                    it = {"uuid": uid, "name": u}; (it.update({"level": 4, "bypassesPlayerLimit": False}) if fn == "ops.json" else None); arr.append(it); json.dump(arr, open(fp, "w", encoding="utf-8"), indent=2)
                self.after(0, self.render_acl)
            threading.Thread(target=wk, daemon=True).start()

    def del_acl(self, fn, name):
        if self.running and self.proc: self.send_raw(f"deop {name}" if fn=="ops.json" else (f"whitelist remove {name}" if fn=="whitelist.json" else f"pardon {name}")); self.after(600, self.render_acl)
        else:
            fp = os.path.join(self.srv["path"], fn)
            if os.path.isfile(fp): json.dump([x for x in json.load(open(fp, "r", encoding="utf-8")) if x.get("name","").lower() != name.lower()], open(fp, "w", encoding="utf-8"), indent=2)
            self.view_acl()

    def render_acl(self):
        for w in self.acl_grid.winfo_children(): w.destroy()
        fn = "ops.json" if self.acl_mode == "OPERADORES" else ("whitelist.json" if self.acl_mode == "WHITELIST" else "banned-players.json"); fp = os.path.join(self.srv["path"], fn)
        items = json.load(open(fp, "r", encoding="utf-8")) if os.path.isfile(fp) else []
        if not items: ctk.CTkLabel(self.acl_grid, text="Sin jugadores en esta lista.", text_color=P["mut"]).pack(pady=40); return
        for i, it in enumerate(items):
            nm = it.get("name", "?")
            ctk.CTkButton(self.acl_grid, text=nm, width=180, height=38, corner_radius=19, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["purp_l"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda x=it: self.inspect_acl(fn, x)).grid(row=i//3, column=i%3, padx=8, pady=6)

    def view_backups(self):
        self.clear_body()
        s = self.srv
        self.banner.configure(text=f"Gestor de copias de seguridad: '{s['name']}'", fg_color=P["red"])
        self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Copias de seguridad")

        top_bar = ctk.CTkFrame(self.body, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
        top_bar.pack(fill="x", padx=24, pady=(14, 8))

        ctk.CTkButton(
            top_bar, text="  CREAR COPIA AHORA", image=self.ico["backups"], compound="left",
            width=220, height=40, corner_radius=20, fg_color=P["purp"], hover_color=P["purp_l"],
            font=ctk.CTkFont(size=12, weight="bold"), command=lambda: self.mk_bkp(silent=False)
        ).pack(side="left", padx=14, pady=10)

        intervals = ["Cada 30 minutos", "Cada 1 hora", "Cada 3 horas", "Cada 6 horas", "Al detener el servidor"]
        cur_int = s.get("auto_bkp_interval", "Cada 1 hora")

        def save_bkp_cfg(*_):
            s["auto_bkp"] = bool(sw_bkp.get())
            s["auto_bkp_interval"] = int_menu.get()
            save_servers(self.servers)

        int_menu = ModernDropdown(top_bar, values=intervals, width=215, height=38, corner_radius=19, fg_color=P["elev"], command=save_bkp_cfg)
        int_menu.set(cur_int if cur_int in intervals else "Cada 1 hora")
        int_menu.pack(side="right", padx=14, pady=10)

        sw_bkp = ctk.CTkSwitch(top_bar, text="Copia automática", progress_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=save_bkp_cfg)
        if s.get("auto_bkp"):
            sw_bkp.select()
        sw_bkp.pack(side="right", padx=10, pady=10)

        box = ctk.CTkScrollableFrame(self.body, fg_color="transparent", scrollbar_button_color="#2D2B45", scrollbar_button_hover_color="#6E11B0")
        box.pack(fill="both", expand=True, padx=24, pady=6)
        bd = os.path.join(DATA_DIR, "backups", s["name"])
        if os.path.isdir(bd):
            for f in sorted(os.listdir(bd), reverse=True):
                if f.endswith(".zip"):
                    mb = os.path.getsize(os.path.join(bd, f)) / (1024*1024)
                    pill = ctk.CTkFrame(box, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"])
                    pill.pack(fill="x", pady=4)
                    tag = "AUTO" if "_auto_" in f else "MANUAL"
                    ctk.CTkLabel(pill, text=f"  [{tag}]  {f}   •   {mb:.1f} MB", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=16, pady=10)

    def mk_bkp(self, silent=False):
        s = self.srv
        if not s:
            return
        bd = os.path.join(DATA_DIR, "backups", s["name"])
        os.makedirs(bd, exist_ok=True)
        prefix = f"{s['name']}_auto" if silent else s['name']
        zp = os.path.join(bd, f"{prefix}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.zip")

        if self.running and hasattr(self, "send_cmd"):
            try:
                self.send_cmd("save-all")
            except Exception:
                pass

        def wk():
            try:
                with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
                    for rd, _, fls in os.walk(s["path"]):
                        for fl in fls:
                            if fl == "session.lock":
                                continue
                            full_p = os.path.join(rd, fl)
                            try:
                                zf.write(full_p, os.path.relpath(full_p, s["path"]))
                            except Exception:
                                pass
                # Rotacion: conservar solo las ultimas 5 copias automaticas
                autos = sorted([f for f in os.listdir(bd) if "_auto_" in f and f.endswith(".zip")])
                while len(autos) > 5:
                    old_f = autos.pop(0)
                    try: os.remove(os.path.join(bd, old_f))
                    except Exception: pass

                if not silent:
                    self.after(0, lambda: (self.view_backups(), messagebox.showinfo(APP_NAME, "¡Copia de seguridad creada!")))
                else:
                    self.after(0, lambda: self.log(f"[IgnisClover] Copia de seguridad automática guardada: {os.path.basename(zp)}"))
            except Exception as e:
                if not silent:
                    err = str(e)
                    self.after(0, lambda: messagebox.showerror(APP_NAME, f"Error en backup: {err}"))

        threading.Thread(target=wk, daemon=True).start()

    def view_settings(self):
        self.dock_wrap.place(relx=0.5, rely=1.0, y=-34, anchor="center"); self.dock_wrap.lift()
        self.clear_body()
        s = self.srv
        self.banner.configure(text=f"Configuración del servidor: '{s['name']}'", fg_color=P["purp"])
        self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Configuración")

        sc = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        sc.pack(fill="both", expand=True, padx=18, pady=4)
        sc.grid_columnconfigure((0, 1), weight=1)
        sc.grid_rowconfigure((0, 1), weight=1)

        # 1. TARJETA GENERAL
        c1 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
        c1.grid(row=0, column=0, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c1, text="general", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))
        ctk.CTkButton(c1, text="EDITAR ARCHIVOS DE CONFIGURACIÓN", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: ConfigFilesDialog(self, s)).pack(pady=4)

        sw_auto = ctk.CTkSwitch(c1, text="iniciar automáticamente", progress_color=P["purp_l"], font=ctk.CTkFont(size=13))
        if s.get("auto_start"): sw_auto.select()
        sw_auto.pack(pady=5)

        ram_box = ctk.CTkFrame(c1, fg_color=P["elev"], corner_radius=18, border_width=1, border_color=P["bdr"], width=410, height=44)
        ram_box.pack(pady=5)
        ram_box.pack_propagate(False)
        cur_ram = int(s.get("ram", 0))
        lbl_ram = ctk.CTkLabel(ram_box, text=f"uso de memoria (GB)   {'auto' if cur_ram == 0 else str(cur_ram) + ' GB'}", font=ctk.CTkFont(size=13))
        lbl_ram.pack(side="left", padx=12)
        sl_ram = ctk.CTkSlider(ram_box, from_=0, to=16, number_of_steps=16, width=95, progress_color=P["purp_l"], command=lambda v: lbl_ram.configure(text=f"uso de memoria (GB)   {'auto' if int(v) == 0 else str(int(v)) + ' GB'}"))
        sl_ram.set(cur_ram)
        sl_ram.pack(side="right", padx=10)

        jrow = ctk.CTkFrame(c1, fg_color="transparent", width=410, height=44)
        jrow.pack(pady=(5, 12))
        eflags = ctk.CTkEntry(jrow, placeholder_text="parámetros de ejecución...", width=270, height=42, corner_radius=18, fg_color=P["elev"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13))
        eflags.insert(0, s.get("flags", ""))
        eflags.pack(side="left", padx=(0, 6))
        j_menu = ModernDropdown(jrow, values=["JAVA 21", "JAVA 17", "JAVA 8", "AUTO"], width=130, height=42, corner_radius=18, fg_color=P["elev"])
        j_menu.set(s.get("java_label", "JAVA 21"))
        j_menu.pack(side="left")

        # 2. TARJETA RED (MOTD + IPv4/puerto + PLAYIT.GG + GEYSER)
        c2 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
        c2.grid(row=0, column=1, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c2, text="red", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))

        em = ctk.CTkEntry(c2, placeholder_text="introduce el mensaje del día...", width=410, height=44, corner_radius=18, fg_color=P["elev"], border_width=1, border_color=P["bdr"], justify="center")
        em.insert(0, read_prop(s["path"], "motd", "Servidor IgnisClover"))
        em.pack(pady=4)

        eip = ctk.CTkEntry(c2, placeholder_text="IPv4/puerto (ej: 127.0.0.1:25565)", width=410, height=44, corner_radius=18, fg_color=P["elev"], border_width=1, border_color=P["bdr"], justify="center")
        cur_ip = read_prop(s["path"], "server-ip", "127.0.0.1") or "127.0.0.1"
        cur_pt = read_prop(s["path"], "server-port", "25565") or "25565"
        eip.insert(0, f"{cur_ip}:{cur_pt}")
        eip.pack(pady=4)

        linked = is_linked()
        ctk.CTkButton(
            c2,
            text="✓ PLAYIT.GG VINCULADO (RECONFIGURAR)" if linked else "CONFIGURAR PLAYIT.GG",
            width=410, height=46, corner_radius=19,
            fg_color="#6E11B0" if linked else P["purp"],
            hover_color="#9333EA" if linked else P["purp_l"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: open_playit_wizard(self, lambda: self.view_settings())
        ).pack(pady=5)

        geyser_ok = s.get("type", "").lower() in ("paper", "purpur", "spigot", "bukkit", "fabric", "neoforge")
        sw_geyser = ctk.CTkSwitch(
            c2,
            text="geyser (bedrock + java)" if geyser_ok else "geyser (servidor no compatible)",
            progress_color=P["purp_l"],
            state="normal" if geyser_ok else "disabled",
            font=ctk.CTkFont(size=13)
        )
        if geyser_ok and s.get("geyser"): sw_geyser.select()
        sw_geyser.pack(pady=(4, 12))

        # 3. TARJETA ACTUALIZACIONES
        c3 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
        c3.grid(row=1, column=0, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c3, text="actualizaciones", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))
        sw_upd = ctk.CTkSwitch(c3, text="actualizaciones automáticas", progress_color=P["purp_l"], font=ctk.CTkFont(size=13))
        if s.get("auto_update"): sw_upd.select()
        sw_upd.pack(pady=5)

        ctk.CTkButton(c3, text=f"ACTUALIZACIÓN DE {s.get('mc_version', '1.20.4')}", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: messagebox.showinfo(APP_NAME, f"Tu servidor ({s.get('type')} {s.get('mc_version')}) ya está actualizado.")).pack(pady=4)
        ctk.CTkButton(c3, text="CAMBIAR «SERVER.JAR»", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: CoreSwitchDialog(self, s, lambda: (save_servers(self.servers), self.view_settings()))).pack(pady=(4, 12))

        # 4. TARJETA INSTANCIA Y MUNDO
        c4 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
        c4.grid(row=1, column=1, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c4, text="instancia", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))
        en = ctk.CTkEntry(c4, width=410, height=42, corner_radius=17, fg_color=P["elev"], border_width=1, border_color=P["bdr"], justify="center")
        en.insert(0, s["name"])
        en.pack(pady=4)

        ctk.CTkButton(c4, text="MODIFICAR EL ARCHIVO DE MUNDO", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: WorldManagerDialog(self, s)).pack(pady=4)

        def save_all():
            s["name"] = en.get().strip() or s["name"]
            s["auto_start"] = bool(sw_auto.get())
            s["auto_update"] = bool(sw_upd.get())
            s["geyser"] = bool(sw_geyser.get()) if geyser_ok else False
            s["ram"] = int(sl_ram.get()) or 6
            s["flags"] = eflags.get().strip()
            s["java_label"] = j_menu.get()
            write_prop(s["path"], "motd", em.get().strip() or "Servidor IgnisClover")
            ip_val = eip.get().strip()
            if ":" in ip_val:
                h_part, p_part = ip_val.split(":", 1)
                write_prop(s["path"], "server-ip", h_part.strip())
                write_prop(s["path"], "server-port", p_part.strip())
            save_servers(self.servers)
            messagebox.showinfo(APP_NAME, "¡Configuración del servidor guardada!")

        brow = ctk.CTkFrame(c4, fg_color="transparent")
        brow.pack(pady=(4, 12))
        ctk.CTkButton(brow, text="GUARDAR", width=198, height=42, corner_radius=17, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=13, weight="bold"), command=save_all).pack(side="left", padx=4)
        ctk.CTkButton(brow, text="ELIMINAR SERVIDOR", width=202, height=42, corner_radius=17, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(size=13, weight="bold"), command=self.del_srv).pack(side="left", padx=4)

    def del_srv(self):
        if self.running: return
        if messagebox.askyesno(APP_NAME, f"Quitar '{self.srv['name']}'?"):
            self.servers = [x for x in self.servers if x["id"] != self.srv["id"]]; save_servers(self.servers); self.srv = None; self.show_home()

    def show_playit_modal(self, url):
        win = ctk.CTkToplevel(self); win.title("Vincular cuenta playit.gg"); win.geometry("520x250"); win.configure(fg_color=P["bg"]); win.grab_set()
        ctk.CTkLabel(win, text="Vincula tu tunel playit.gg (igual que en auto-mcs)", font=ctk.CTkFont(size=15, weight="bold")).pack(pady=(18, 8))
        ctk.CTkLabel(win, text="Abre este enlace en tu navegador para reclamar tu agente y crear el tunel:", text_color=P["mut"]).pack(pady=4)
        ent = ctk.CTkEntry(win, width=440, height=36, corner_radius=18, fg_color=P["card"], border_width=1, border_color=P["bdr"]); ent.insert(0, url); ent.pack(pady=8)
        row = ctk.CTkFrame(win, fg_color="transparent"); row.pack(pady=10)
        ctk.CTkButton(row, text="ABRIR EN NAVEGADOR", width=190, height=38, corner_radius=19, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=lambda: webbrowser.open(url)).pack(side="left", padx=6)
        ctk.CTkButton(row, text="COPIAR ENLACE", width=150, height=38, corner_radius=19, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(weight="bold"), command=lambda: (self.clipboard_clear(), self.clipboard_append(url))).pack(side="left", padx=6)

    def toggle_playit(self):
        if self.playit and self.playit.poll() is None:
            if self.playit_claim and not self.playit_ip: self.show_playit_modal(self.playit_claim); return
            self.playit.terminate(); self.playit = None; self.playit_ip = None; self.playit_claim = None; messagebox.showinfo("playit.gg", "Tunel detenido."); return
        def wk():
            try:
                exe = get_playit_exe()
                self.playit = subprocess.Popen([exe], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
                self.after(0, lambda: self.log("[playit.gg] Iniciando agente de tunel...\n"))
                shown = False
                for line in self.playit.stdout:
                    cl = ANSI_RE.sub("", line).strip()
                    m_url = re.search(r"(https://playit\.gg/claim/[a-zA-Z0-9-]+)", cl)
                    if m_url:
                        self.playit_claim = m_url.group(1)
                        if not shown: shown = True; self.after(0, lambda u=self.playit_claim: self.show_playit_modal(u))
                    m_ip = re.search(r"([a-zA-Z0-9-]+\.(?:ply\.gg|playit\.gg)(?::\d+)?)", cl)
                    if m_ip:
                        self.playit_ip = m_ip.group(1)
                        self.after(0, lambda ip=self.playit_ip: self.btn_ip.configure(text=f"> {ip}") if hasattr(self, "btn_ip") and self.btn_ip.winfo_exists() else None)
            except Exception as e: self.after(0, lambda: messagebox.showerror("playit.gg", str(e)))
        threading.Thread(target=wk, daemon=True).start()

    def on_close(self):
        if self.running and not messagebox.askyesno(APP_NAME, "El servidor sigue encendido. Detener y salir?"): return
        if self.running: self.stop_srv()
        if self.playit and self.playit.poll() is None: self.playit.terminate()
        self.destroy(); sys.exit(0); sys.exit(0)

if __name__ == "__main__":
    try:
        from splash_ui import show_boot_splash
        show_boot_splash()
    except Exception as e:
        print("Splash err:", e)
    app = IgnisClover()
    app.deiconify()
    app.lift()
    app.focus_force()
    app.mainloop()
