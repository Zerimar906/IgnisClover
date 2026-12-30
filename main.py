import os, sys, re, json, time, shutil, zipfile, threading, subprocess, webbrowser, ctypes
from datetime import datetime
from tkinter import filedialog
from PIL import Image, ImageTk
import customtkinter as ctk

if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(sys.executable))
_BASE = getattr(sys, "_MEIPASS", os.path.abspath("."))
def _asset(rel): return os.path.join(_BASE, rel)

try: ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception: pass

ctk.set_appearance_mode("dark")
ctk.set_widget_scaling(1.30)
ctk.set_window_scaling(1.0)

from core import APP_NAME, VER, AUTHOR, DATA_DIR, load_servers, save_servers, get_uuid
from modern_ui import ModernDropdown, messagebox
from audio_fx import SFX
from playit_mgr import open_playit_wizard, is_linked, start_linked_tunnel, get_saved_domain
from wizard_ui import run_wizard_home
from views_extra import AddonsIntegratedView, CoreSwitchDialog
from features_v10 import read_prop, write_prop, ConfigFilesDialog, WorldManagerDialog, render_global_settings
from updater_gh import check_github_updates

P = {"bg": "#141322", "card": "#1F1D32", "elev": "#28263E", "bdr": "#3A365C", "red": "#9F0712", "red_l": "#DC2626", "purp": "#6E11B0", "purp_l": "#9333EA", "txt": "#F8FAFC", "mut": "#9CA3AF"}

_orig_ctk_btn_init = ctk.CTkButton.__init__
def _sfx_ctk_btn_init(self, *args, **kwargs):
    _orig_ctk_btn_init(self, *args, **kwargs)
    try:
        self.bind("<Enter>", lambda e: SFX.play_ui("hov"), add="+")
        self.bind("<Button-1>", lambda e: SFX.play_ui("clk"), add="+")
    except Exception: pass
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
        except Exception: pass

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

_orig_btn_pack = ctk.CTkButton.pack
def _safe_btn_pack(self, *args, **kwargs):
    try:
        parent = getattr(self, "master", None)
        if parent is not None and isinstance(parent, ctk.CTkFrame):
            p_fg = parent.cget("fg_color")
            if p_fg and p_fg != "transparent" and kwargs.get("fill") == "x":
                px = kwargs.get("padx", 0)
                if isinstance(px, int) and px < 14:
                    kwargs["padx"] = 18
    except Exception: pass
    return _orig_btn_pack(self, *args, **kwargs)
ctk.CTkButton.pack = _safe_btn_pack
class IgnisClover(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{VER} - Created by {AUTHOR}")
        self.geometry("1220x770"); self.minsize(1040, 690); self.configure(fg_color="#141322")
        try:
            self.iconbitmap(_asset("assets/clover.ico"))
            self.wm_iconphoto(True, ImageTk.PhotoImage(file=_asset("assets/app_icon.png")))
        except Exception: pass

        self.servers = load_servers(); self.srv = None
        self.proc = None; self.playit_ip = None
        self.running = False; self._starting = False; self.acl_mode = "OPERADORES"

        names = ["home","back","console","backups","acl","addons","plugins","settings","play","restart","stop","folder","download","import","trash"]
        self.ico = {n: ctk.CTkImage(Image.open(_asset(f"assets/{n}.png")), size=(20, 20)) for n in names}
        self.ico_big = {n: ctk.CTkImage(Image.open(_asset(f"assets/{n}.png")), size=(25, 25)) for n in names}
        self.clover_frames = [ctk.CTkImage(Image.open(_asset(f"assets/clover_{i}.png")), size=(62, 62)) for i in range(28)]

        self.banner = ctk.CTkLabel(self, text=f"{APP_NAME}  •  Created by {AUTHOR}", height=28, fg_color=P["red"], text_color="#FFFFFF", font=ctk.CTkFont(size=13, weight="bold"))
        self.banner.pack(fill="x")
        self.body = ctk.CTkFrame(self, fg_color="#141322", bg_color="#141322")
        self.body.pack(fill="both", expand=True)

        self.footer = ctk.CTkFrame(self, fg_color="#141322", bg_color="#141322", height=62)
        self.footer.pack(side="bottom", fill="x", padx=20, pady=(0, 6))
        self.footer.pack_propagate(False)

        self.dock_wrap = ctk.CTkFrame(self.footer, fg_color="#141322", bg_color="#141322", height=48, corner_radius=0, border_width=0)
        self.dock = ctk.CTkFrame(self.dock_wrap, fg_color="#141322", bg_color="#141322", corner_radius=0, border_width=0)
        self.dock.pack(pady=4)
        self.dock_btns = {}
        for key, ic in [("home","back"), ("console","console"), ("backups","backups"), ("acl","acl"), ("addons","addons"), ("plugins","plugins"), ("scripts","folder"), ("settings","settings")]:
            b = ctk.CTkButton(self.dock, text="", image=self.ico[ic], width=42, height=36, corner_radius=18, fg_color="transparent", hover_color=P["elev"], command=lambda k=key: self.nav(k))
            b.pack(side="left", padx=4, pady=4); self.dock_btns[key] = b; self.bind_zoom(b)

        self.lbl_crumb = ctk.CTkButton(self.footer, text="  Inicio", image=self.ico["home"], compound="left", height=28, corner_radius=14, fg_color="transparent", hover_color=P["elev"], text_color=P["mut"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: self.nav("home"))
        self.lbl_crumb.pack(side="left", pady=14)
        ctk.CTkLabel(self.footer, text=f"{APP_NAME} v{VER}  •  {AUTHOR}", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(side="right", pady=14)

        self.after(1200, self.tick)
        self.after(2500, lambda: check_github_updates(self, silent=True))
        self.show_home()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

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

    def clear_body(self):
        for w in self.body.winfo_children(): w.destroy()

    def animate_clover(self, step=0):
        if step < len(self.clover_frames) and hasattr(self, "clover_lbl") and self.clover_lbl.winfo_exists():
            self.clover_lbl.configure(image=self.clover_frames[step])
            self.after(45, lambda: self.animate_clover(step + 1))

    def show_home(self):
        self.srv = None; self.dock_wrap.place_forget(); self.clear_body()
        self.banner.configure(text=f"{APP_NAME}  •  Created by {AUTHOR}", fg_color=P["purp"]); self.lbl_crumb.configure(text="  Inicio")
        float_win = ctk.CTkFrame(self.body, fg_color="#1A182B", bg_color=P["bg"], corner_radius=28, border_width=2, border_color="#6E11B0")
        float_win.place(relx=0.5, rely=0.5, anchor="center")
        box = ctk.CTkFrame(float_win, fg_color="transparent"); box.pack(padx=44, pady=28)
        trow = ctk.CTkFrame(box, fg_color="transparent"); trow.pack(pady=(0, 4))
        ico_path = _asset("assets/app_icon_shadow.png") if os.path.isfile(_asset("assets/app_icon_shadow.png")) else _asset("assets/app_icon.png")
        self.clover_lbl = ctk.CTkLabel(trow, text="", image=ctk.CTkImage(Image.open(ico_path), size=(86, 86)))
        self.clover_lbl.pack(side="left", padx=(0, 14)); self.animate_clover()
        tcol = ctk.CTkFrame(trow, fg_color="transparent"); tcol.pack(side="left")
        r1 = ctk.CTkFrame(tcol, fg_color="transparent"); r1.pack(anchor="w")
        ctk.CTkLabel(r1, text="ignis", font=ctk.CTkFont(size=46, weight="bold"), text_color="#E11D48").pack(side="left")
        ctk.CTkLabel(r1, text="-clover", font=ctk.CTkFont(size=46, weight="bold"), text_color="#A855F7").pack(side="left")
        ctk.CTkLabel(r1, text=f"  v{VER}", font=ctk.CTkFont(size=12, weight="bold"), text_color=P["mut"]).pack(side="left", pady=(18, 0))
        ctk.CTkLabel(tcol, text="«Forge & Paper unidos bajo el trébol de fuego»", font=ctk.CTkFont(size=12, slant="italic"), text_color="#C4B5FD").pack(anchor="w")
        ctk.CTkFrame(box, height=1, width=420, fg_color="#2D2B45").pack(pady=(12, 14))
        for txt, ic, col, cmd in [
            ("   CREAR UN NUEVO SERVIDOR", "addons", P["purp"], lambda: run_wizard_home(self)),
            ("   IMPORTAR SERVIDOR EXISTENTE", "folder", "#242238", self.import_srv),
            ("   CONFIGURACIÓN GLOBAL", "settings", "#242238", lambda: render_global_settings(self)),
            ("   SALIR", "stop", P["red"], self.on_close)
        ]:
            ctk.CTkButton(box, text=txt, image=self.ico[ic], compound="left", width=430, height=48, corner_radius=24, fg_color=col, hover_color=P["purp_l"] if col != P["red"] else P["red_l"], border_width=1, border_color="#3E3B5E", font=ctk.CTkFont(size=13, weight="bold"), command=cmd).pack(pady=5)
        if self.servers:
            ctk.CTkLabel(box, text="GESTIONAR SERVIDORES", font=ctk.CTkFont(size=11, weight="bold"), text_color=P["mut"]).pack(pady=(12, 4))
            sc = ctk.CTkFrame(box, fg_color="transparent") if len(self.servers) <= 3 else ctk.CTkScrollableFrame(box, width=430, height=150, fg_color="transparent", scrollbar_button_color="#2D2B45", scrollbar_button_hover_color="#6E11B0")
            sc.pack()
            for srv in self.servers:
                ctk.CTkButton(sc, text=f"  {srv['name']}   •   {srv['type']} {srv.get('mc_version', '1.20.1')}", width=410, height=42, corner_radius=21, fg_color="#242238", hover_color=P["purp"], border_width=1, border_color="#3E3B5E", font=ctk.CTkFont(size=13, weight="bold"), command=lambda x=srv: self.open_srv(x)).pack(pady=3)

    def import_srv(self):
        fld = filedialog.askdirectory(title="Selecciona la carpeta de tu servidor")
        if not fld: return
        jars = [f for f in os.listdir(fld) if f.endswith(".jar")]
        dj = "server.jar" if "server.jar" in jars else (jars[0] if jars else "server.jar")
        tp = "Arclight" if (os.path.exists(os.path.join(fld, "arclight.conf")) or "arclight" in dj.lower()) else ("Forge" if os.path.exists(os.path.join(fld, "mods")) else "Paper")
        ns = {"id": str(int(time.time()*1000)), "name": os.path.basename(fld), "path": fld, "type": tp, "mc_version": "1.20.1", "jar": dj, "java": "java", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
        self.servers.append(ns); save_servers(self.servers); self.open_srv(ns)

    def open_srv(self, srv):
        if self.running and self.srv and self.srv["id"] != srv["id"]: messagebox.showwarning(APP_NAME, "Detén el servidor actual antes de cambiar."); return
        self.srv = srv; self.dock_wrap.place(in_=self.footer, relx=0.5, rely=0.5, anchor="center"); self.dock_wrap.lift(); self.nav("console")
        if srv.get("auto_start") and not self.running: self.after(400, self.start_srv)

    def nav(self, key):
        if getattr(self, "console_expanded", False):
            self.console_expanded = False; self.banner.pack(side="top", fill="x", before=self.body)
        if key == "home":
            if self.running: messagebox.showwarning(APP_NAME, "Detén el servidor antes de volver al inicio."); return
            self.show_home(); return
        if key == "console": self.view_console()
        elif key == "backups": self.view_backups()
        elif key == "acl": self.view_acl()
        elif key == "addons": AddonsIntegratedView(self, "mods", "Gestor de mods")
        elif key == "plugins": AddonsIntegratedView(self, "plugins", "Gestor de plugins")
        elif key in ("scripts", "datapacks"):
            from scripts_dp_ui import render_scripts_datapacks
            render_scripts_datapacks(self)
        elif key == "settings": self.view_settings()
    def tick(self):
        if getattr(self, "running", False) and getattr(self, "srv", None) and self.srv.get("auto_bkp"):
            mins_map = {"Cada 30 minutos": 30, "Cada 1 hora": 60, "Cada 3 horas": 180, "Cada 6 horas": 360}
            iv = self.srv.get("auto_bkp_interval", "Cada 1 hora")
            if iv in mins_map:
                now_ts = time.time(); last_ts = getattr(self, "_last_auto_bkp", 0.0)
                if last_ts == 0.0: self._last_auto_bkp = now_ts
                elif (now_ts - last_ts) >= mins_map[iv] * 60: self._last_auto_bkp = now_ts; self.mk_bkp(silent=True)
        self.after(1200, self.tick)

    def send_raw(self, cmd):
        if getattr(self, "proc", None) and self.proc.poll() is None and self.proc.stdin:
            try: self.proc.stdin.write(cmd + "\n"); self.proc.stdin.flush()
            except Exception: pass

    def send_cmd(self, fixed=None):
        cmd = fixed if fixed is not None else (self.ent_cmd.get().strip() if hasattr(self, "ent_cmd") else "")
        if not cmd: return
        if fixed is None and hasattr(self, "ent_cmd"): self.ent_cmd.delete(0, "end")
        self.log(f"> {cmd}"); self.send_raw(cmd)

    def start_srv(self):
        if getattr(self, "running", False) or getattr(self, "_starting", False) or not getattr(self, "srv", None): return
        self._starting = True
        for wname in ("world", "world_nether", "world_the_end"):
            lk = os.path.join(self.srv["path"], wname, "session.lock")
            if os.path.isfile(lk):
                try: os.remove(lk)
                except PermissionError:
                    self._starting = False; self.log("[ERROR] session.lock bloqueado por otro Java.")
                    messagebox.showerror(APP_NAME, "El mundo está bloqueado por otro proceso Java en segundo plano."); return
        s = self.srv; jar = os.path.join(s["path"], s.get("jar", "server.jar"))
        if not os.path.isfile(jar): self._starting = False; messagebox.showerror(APP_NAME, f"No se encontró {s.get('jar', 'server.jar')}."); return
        with open(os.path.join(s["path"], "eula.txt"), "w", encoding="utf-8") as f: f.write("eula=true\n")
        ram = int(s.get("ram", 4)) or 4; flags = [x for x in s.get("flags", "").split() if x]; java_bin = s.get("java", "java") or "java"
        cmd = [java_bin, f"-Xmx{ram}G", f"-Xms{max(1, ram//2)}G"] + flags + ["-jar", os.path.basename(jar), "nogui"]
        self.running = True; self._starting = False; self._last_auto_bkp = time.time()
        self.log(f"[IgnisClover] Iniciando '{s['name']}' ({ram} GB RAM)...")
        if is_linked():
            start_linked_tunnel(on_domain=lambda d: (setattr(self, "playit_ip", d), self.after(0, lambda: self.btn_ip.configure(text=f"> {d}") if hasattr(self, "btn_ip") and self.btn_ip.winfo_exists() else None)))
        def reader():
            try:
                self.proc = subprocess.Popen(cmd, cwd=s["path"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=0x08000000)
                for line in self.proc.stdout: self.after(0, lambda l=line: self.log(l))
                self.proc.wait()
            except Exception as e: err = str(e); self.after(0, lambda: self.log(f"[ERROR] Java: {err}"))
            finally: self.running = False; self._starting = False; self.after(0, lambda: self.log("[IgnisClover] Servidor detenido."))
        threading.Thread(target=reader, daemon=True).start()

    def stop_srv(self):
        if getattr(self, "srv", None) and self.srv.get("auto_bkp") and self.srv.get("auto_bkp_interval") == "Al detener el servidor": self.mk_bkp(silent=True)
        if getattr(self, "proc", None) and self.proc.poll() is None: self.log("[IgnisClover] Deteniendo servidor..."); self.send_raw("stop")

    def restart_srv(self):
        if not getattr(self, "running", False): self.start_srv(); return
        self.stop_srv()
        def _wait():
            for _ in range(30):
                if not getattr(self, "running", False): break
                time.sleep(0.5)
            self.after(0, self.start_srv)
        threading.Thread(target=_wait, daemon=True).start()
    def view_acl(self):
        self.clear_body(); s = self.srv; self.banner.configure(text=f"Gestor de control de acceso: '{s['name']}'", fg_color=P["purp"]); self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Control de acceso")
        top = ctk.CTkFrame(self.body, fg_color="transparent"); top.pack(pady=(14, 6))
        opt = ModernDropdown(top, values=["OPERADORES", "WHITELIST", "BANEADOS"], width=180, height=36, corner_radius=18, fg_color=P["card"], button_color=P["purp"], command=lambda v: (setattr(self, "acl_mode", v), self.render_acl())); opt.set(self.acl_mode); opt.pack(side="left", padx=6)
        self.ent_acl = ctk.CTkEntry(top, placeholder_text="buscar o añadir jugador...", width=250, height=36, corner_radius=18, fg_color=P["card"], border_width=1, border_color=P["bdr"]); self.ent_acl.pack(side="left", padx=6); self.ent_acl.bind("<Return>", lambda e: self.add_acl())
        ctk.CTkButton(top, text="AÑADIR REGLA", width=135, height=36, corner_radius=18, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(weight="bold"), command=self.add_acl).pack(side="left", padx=4)
        main_split = ctk.CTkFrame(self.body, fg_color="transparent"); main_split.pack(fill="both", expand=True, padx=30, pady=8)
        self.acl_grid = ctk.CTkScrollableFrame(main_split, fg_color="transparent"); self.acl_grid.pack(side="left", fill="both", expand=True, padx=(0, 12))
        self.acl_detail = ctk.CTkFrame(main_split, width=280, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); self.acl_detail.pack(side="right", fill="y"); self.acl_detail.pack_propagate(False)
        ctk.CTkLabel(self.acl_detail, text="haz clic en una regla\npara inspeccionarla", text_color=P["mut"], font=ctk.CTkFont(slant="italic")).place(relx=0.5, rely=0.5, anchor="center")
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
            self.send_raw(f"op {u}" if self.acl_mode == "OPERADORES" else (f"whitelist add {u}" if self.acl_mode == "WHITELIST" else f"ban {u}")); self.after(600, self.render_acl)
        else:
            def wk():
                uid = get_uuid(u); fn = "ops.json" if self.acl_mode == "OPERADORES" else ("whitelist.json" if self.acl_mode == "WHITELIST" else "banned-players.json"); fp = os.path.join(self.srv["path"], fn)
                arr = json.load(open(fp, "r", encoding="utf-8")) if os.path.isfile(fp) else []
                if not any(x.get("name","").lower() == u.lower() for x in arr):
                    it = {"uuid": uid, "name": u}; (it.update({"level": 4, "bypassesPlayerLimit": False}) if fn == "ops.json" else None); arr.append(it)
                    with open(fp, "w", encoding="utf-8") as f: json.dump(arr, f, indent=2)
                self.after(0, self.render_acl)
            threading.Thread(target=wk, daemon=True).start()

    def del_acl(self, fn, name):
        if self.running and self.proc: self.send_raw(f"deop {name}" if fn=="ops.json" else (f"whitelist remove {name}" if fn=="whitelist.json" else f"pardon {name}")); self.after(600, self.render_acl)
        else:
            fp = os.path.join(self.srv["path"], fn)
            if os.path.isfile(fp):
                with open(fp, "r", encoding="utf-8") as f: data = json.load(f)
                with open(fp, "w", encoding="utf-8") as f: json.dump([x for x in data if x.get("name","").lower() != name.lower()], f, indent=2)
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
        self.clear_body(); s = self.srv; self.banner.configure(text=f"Gestor de copias de seguridad: '{s['name']}'", fg_color=P["red"]); self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Copias de seguridad")
        top_bar = ctk.CTkFrame(self.body, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"]); top_bar.pack(fill="x", padx=24, pady=(14, 8))
        ctk.CTkButton(top_bar, text="  CREAR COPIA AHORA", image=self.ico["backups"], compound="left", width=220, height=40, corner_radius=20, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: self.mk_bkp(silent=False)).pack(side="left", padx=14, pady=10)
        intervals = ["Cada 30 minutos", "Cada 1 hora", "Cada 3 horas", "Cada 6 horas", "Al detener el servidor"]; cur_int = s.get("auto_bkp_interval", "Cada 1 hora")
        def save_bkp_cfg(*_): s["auto_bkp"] = bool(sw_bkp.get()); s["auto_bkp_interval"] = int_menu.get(); save_servers(self.servers)
        int_menu = ModernDropdown(top_bar, values=intervals, width=215, height=38, corner_radius=19, fg_color=P["elev"], command=save_bkp_cfg); int_menu.set(cur_int if cur_int in intervals else "Cada 1 hora"); int_menu.pack(side="right", padx=14, pady=10)
        sw_bkp = ctk.CTkSwitch(top_bar, text="Copia automática", progress_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=save_bkp_cfg)
        if s.get("auto_bkp"): sw_bkp.select()
        sw_bkp.pack(side="right", padx=10, pady=10)
        box = ctk.CTkScrollableFrame(self.body, fg_color="transparent", scrollbar_button_color="#2D2B45", scrollbar_button_hover_color="#6E11B0"); box.pack(fill="both", expand=True, padx=24, pady=6)
        bd = os.path.join(DATA_DIR, "backups", s["name"])
        def del_bkp(fname):
            if messagebox.askyesno(APP_NAME, f"¿Eliminar permanentemente la copia de seguridad?\n{fname}"):
                try: os.remove(os.path.join(bd, fname)); self.view_backups()
                except Exception as e: messagebox.showerror(APP_NAME, f"No se pudo eliminar: {e}")
        def restore_bkp(fname):
            if getattr(self, "running", False): messagebox.showwarning(APP_NAME, "Detén el servidor antes de restaurar."); return
            if not messagebox.askyesno(APP_NAME, f"¿Restaurar '{fname}'?\nEsto reemplazará los archivos actuales del servidor."): return
            def wk_res():
                try:
                    with zipfile.ZipFile(os.path.join(bd, fname), "r") as zf: zf.extractall(s["path"])
                    self.after(0, lambda: messagebox.showinfo(APP_NAME, "¡Copia de seguridad restaurada correctamente!"))
                except Exception as e: err = str(e); self.after(0, lambda: messagebox.showerror(APP_NAME, f"Error al restaurar: {err}"))
            threading.Thread(target=wk_res, daemon=True).start()
        if os.path.isdir(bd):
            for f in sorted(os.listdir(bd), reverse=True):
                if f.endswith(".zip"):
                    mb = os.path.getsize(os.path.join(bd, f)) / (1024*1024)
                    pill = ctk.CTkFrame(box, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); pill.pack(fill="x", pady=4)
                    ctk.CTkLabel(pill, text=f"  [{'AUTO' if '_auto_' in f else 'MANUAL'}]  {f}   •   {mb:.1f} MB", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=16, pady=10)
                    ctk.CTkButton(pill, text="ELIMINAR", width=96, height=32, corner_radius=16, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda fn=f: del_bkp(fn)).pack(side="right", padx=(4, 14), pady=8)
                    ctk.CTkButton(pill, text="RESTAURAR", width=104, height=32, corner_radius=16, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda fn=f: restore_bkp(fn)).pack(side="right", padx=4, pady=8)

    def mk_bkp(self, silent=False):
        if getattr(self, "_bkp_busy", False): return
        self._bkp_busy = True; s = self.srv
        if not s: self._bkp_busy = False; return
        bd = os.path.join(DATA_DIR, "backups", s["name"]); os.makedirs(bd, exist_ok=True)
        zp = os.path.join(bd, f"{s['name'] + '_auto' if silent else s['name']}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.zip")
        if self.running: self.send_cmd("save-all")
        def wk():
            try:
                with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
                    for rd, _, fls in os.walk(s["path"]):
                        for fl in fls:
                            if fl == "session.lock": continue
                            try: zf.write(os.path.join(rd, fl), os.path.relpath(os.path.join(rd, fl), s["path"]))
                            except Exception: pass
                autos = sorted([f for f in os.listdir(bd) if "_auto_" in f and f.endswith(".zip")])
                while len(autos) > 5:
                    try: os.remove(os.path.join(bd, autos.pop(0)))
                    except Exception: pass
                self.after(0, lambda: (self.view_backups(), messagebox.showinfo(APP_NAME, "¡Copia de seguridad creada!")) if not silent else self.log(f"[IgnisClover] Copia automática guardada: {os.path.basename(zp)}"))
            except Exception as e:
                if not silent: err = str(e); self.after(0, lambda: messagebox.showerror(APP_NAME, f"Error en backup: {err}"))
            finally: self._bkp_busy = False
        threading.Thread(target=wk, daemon=True).start()
    def view_settings(self):
        self.dock_wrap.place(in_=self.footer, relx=0.5, rely=0.5, anchor="center"); self.dock_wrap.lift(); self.clear_body(); s = self.srv
        self.banner.configure(text=f"Configuración del servidor: '{s['name']}'", fg_color=P["purp"]); self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Configuración")
        sc = ctk.CTkScrollableFrame(self.body, fg_color="transparent"); sc.pack(fill="both", expand=True, padx=18, pady=4); sc.grid_columnconfigure((0, 1), weight=1); sc.grid_rowconfigure((0, 1), weight=1)
        c1 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"]); c1.grid(row=0, column=0, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c1, text="general", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))
        ctk.CTkButton(c1, text="EDITAR ARCHIVOS DE CONFIGURACIÓN", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: ConfigFilesDialog(self, s)).pack(pady=4)
        sw_auto = ctk.CTkSwitch(c1, text="iniciar automáticamente", progress_color=P["purp_l"], font=ctk.CTkFont(size=13))
        if s.get("auto_start"): sw_auto.select()
        sw_auto.pack(pady=5)
        ram_box = ctk.CTkFrame(c1, fg_color=P["elev"], corner_radius=18, border_width=1, border_color=P["bdr"], width=410, height=44); ram_box.pack(pady=5); ram_box.pack_propagate(False)
        cur_ram = int(s.get("ram", 0)); lbl_ram = ctk.CTkLabel(ram_box, text=f"uso de memoria (GB)   {'auto' if cur_ram == 0 else str(cur_ram) + ' GB'}", font=ctk.CTkFont(size=13)); lbl_ram.pack(side="left", padx=12)
        sl_ram = ctk.CTkSlider(ram_box, from_=0, to=16, number_of_steps=16, width=95, progress_color=P["purp_l"], command=lambda v: lbl_ram.configure(text=f"uso de memoria (GB)   {'auto' if int(v) == 0 else str(int(v)) + ' GB'}")); sl_ram.set(cur_ram); sl_ram.pack(side="right", padx=10)
        jrow = ctk.CTkFrame(c1, fg_color="transparent", width=410, height=44); jrow.pack(pady=(5, 12))
        eflags = ctk.CTkEntry(jrow, placeholder_text="parámetros de ejecución...", width=270, height=42, corner_radius=18, fg_color=P["elev"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13)); eflags.insert(0, s.get("flags", "")); eflags.pack(side="left", padx=(0, 6))
        j_menu = ModernDropdown(jrow, values=["JAVA 21", "JAVA 17", "JAVA 8", "AUTO"], width=130, height=42, corner_radius=18, fg_color=P["elev"]); j_menu.set(s.get("java_label", "JAVA 21")); j_menu.pack(side="left")
        c2 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"]); c2.grid(row=0, column=1, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c2, text="red", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))
        em = ctk.CTkEntry(c2, placeholder_text="introduce el mensaje del día...", width=410, height=44, corner_radius=18, fg_color=P["elev"], border_width=1, border_color=P["bdr"], justify="center"); em.insert(0, read_prop(s["path"], "motd", "Servidor IgnisClover")); em.pack(pady=4)
        eip = ctk.CTkEntry(c2, placeholder_text="IPv4/puerto (ej: 127.0.0.1:25565)", width=410, height=44, corner_radius=18, fg_color=P["elev"], border_width=1, border_color=P["bdr"], justify="center")
        eip.insert(0, f"{read_prop(s['path'], 'server-ip', '127.0.0.1') or '127.0.0.1'}:{read_prop(s['path'], 'server-port', '25565') or '25565'}"); eip.pack(pady=4)
        linked = is_linked()
        ctk.CTkButton(c2, text="✓ PLAYIT.GG VINCULADO (RECONFIGURAR)" if linked else "CONFIGURAR PLAYIT.GG", width=410, height=46, corner_radius=19, fg_color="#6E11B0" if linked else P["purp"], hover_color="#9333EA" if linked else P["purp_l"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: open_playit_wizard(self, lambda: self.view_settings())).pack(pady=5)
        geyser_ok = s.get("type", "").lower() in ("paper", "purpur", "spigot", "bukkit", "fabric", "neoforge")
        sw_geyser = ctk.CTkSwitch(c2, text="geyser (bedrock + java)" if geyser_ok else "geyser (servidor no compatible)", progress_color=P["purp_l"], state="normal" if geyser_ok else "disabled", font=ctk.CTkFont(size=13))
        if geyser_ok and s.get("geyser"): sw_geyser.select()
        sw_geyser.pack(pady=(4, 12))
        c3 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"]); c3.grid(row=1, column=0, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c3, text="actualizaciones", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))
        sw_upd = ctk.CTkSwitch(c3, text="actualizaciones automáticas", progress_color=P["purp_l"], font=ctk.CTkFont(size=13))
        if s.get("auto_update"): sw_upd.select()
        sw_upd.pack(pady=5)
        ctk.CTkButton(c3, text=f"ACTUALIZACIÓN DE {s.get('mc_version', '1.21.4')}", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: check_github_updates(self, silent=False)).pack(pady=4)
        ctk.CTkButton(c3, text="CAMBIAR «SERVER.JAR»", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: CoreSwitchDialog(self, s, lambda: (save_servers(self.servers), self.view_settings()))).pack(pady=(4, 12))
        c4 = ctk.CTkFrame(sc, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"]); c4.grid(row=1, column=1, padx=6, pady=5, sticky="nsew")
        ctk.CTkLabel(c4, text="instancia", text_color=P["mut"], font=ctk.CTkFont(size=13, slant="italic")).pack(pady=(8, 4))
        en = ctk.CTkEntry(c4, width=410, height=42, corner_radius=17, fg_color=P["elev"], border_width=1, border_color=P["bdr"], justify="center"); en.insert(0, s["name"]); en.pack(pady=4)
        ctk.CTkButton(c4, text="MODIFICAR EL ARCHIVO DE MUNDO", width=410, height=44, corner_radius=18, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda: WorldManagerDialog(self, s)).pack(pady=4)
        def save_all():
            s["name"] = en.get().strip() or s["name"]; s["auto_start"] = bool(sw_auto.get()); s["auto_update"] = bool(sw_upd.get())
            s["geyser"] = bool(sw_geyser.get()) if geyser_ok else False; s["ram"] = int(sl_ram.get()) or 6
            s["flags"] = eflags.get().strip(); s["java_label"] = j_menu.get()
            write_prop(s["path"], "motd", em.get().strip() or "Servidor IgnisClover")
            ip_val = eip.get().strip()
            if ":" in ip_val: hp, pp = ip_val.split(":", 1); write_prop(s["path"], "server-ip", hp.strip()); write_prop(s["path"], "server-port", pp.strip())
            save_servers(self.servers); messagebox.showinfo(APP_NAME, "¡Configuración del servidor guardada!")
        brow = ctk.CTkFrame(c4, fg_color="transparent"); brow.pack(pady=(4, 12))
        ctk.CTkButton(brow, text="GUARDAR", width=198, height=42, corner_radius=17, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=13, weight="bold"), command=save_all).pack(side="left", padx=4)
        ctk.CTkButton(brow, text="ELIMINAR SERVIDOR", width=202, height=42, corner_radius=17, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(size=13, weight="bold"), command=self.del_srv).pack(side="left", padx=4)

    def del_srv(self):
        if self.running: return
        if messagebox.askyesno(APP_NAME, f"¿Quitar '{self.srv['name']}'?"):
            self.servers = [x for x in self.servers if x["id"] != self.srv["id"]]; save_servers(self.servers); self.srv = None; self.show_home()

    def on_close(self):
        if self.running and not messagebox.askyesno(APP_NAME, "El servidor sigue encendido. ¿Detener y salir?"): return
        if self.running: self.stop_srv()
        self.destroy(); sys.exit(0)

if __name__ == "__main__":
    try:
        from splash_ui import show_boot_splash
        show_boot_splash()
    except Exception as e:
        print("Splash err:", e)
    app = IgnisClover()
    app.deiconify(); app.lift(); app.focus_force()
    app.mainloop()
