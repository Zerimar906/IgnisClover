from modern_ui import ModernDropdown
import os, re, json, time, shutil, zipfile, threading, subprocess, requests
from datetime import datetime
from tkinter import filedialog
from modern_ui import messagebox
import customtkinter as ctk
import psutil

APP_NAME = "IgnisClover"
APP_VERSION = "2.0.0"
AUTHOR = "Zerimar_906"
DATA_DIR = os.path.join(os.path.expanduser("~"), ".ignisclover")
SERVERS_FILE = os.path.join(DATA_DIR, "servers.json")
os.makedirs(DATA_DIR, exist_ok=True)
ctk.set_appearance_mode("dark")

PALETTE = {
    "bg_main": "#09070B", "bg_card": "#130F17", "bg_elevated": "#1C1622", "bg_input": "#251E2E",
    "fire_red": "#EF4444", "fire_red_hover": "#DC2626", "clover_green": "#10B981",
    "clover_green_hover": "#059669", "border": "#2D2338", "text": "#F8FAFC", "text_muted": "#94A3B8",
}
ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")

def load_servers():
    if os.path.isfile(SERVERS_FILE):
        try:
            with open(SERVERS_FILE, "r", encoding="utf-8") as f: return json.load(f)
        except Exception: return []
    return []

def save_servers(data):
    with open(SERVERS_FILE, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)

class IgnisCloverApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION} - Created by {AUTHOR}")
        self.geometry("1160x760")
        self.minsize(980, 660)
        self.configure(fg_color=PALETTE["bg_main"])
        self.servers = load_servers()
        self.current_server = None
        self.proc = None
        self.ps_proc = None
        self.running = False
        self.start_time = None
        self.active_view = "Consola"
        self.views = {}
        self.nav_buttons = {}
        self._build_ui()
        self._refresh_selector()
        if self.servers: self._select_server(self.servers[0])
        self.after(1500, self._update_metrics)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Barra superior minimalista
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, padx=24, pady=(14, 6), sticky="ew")
        top.grid_columnconfigure(1, weight=1)

        brand = ctk.CTkFrame(top, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(brand, text="IGNIS", font=ctk.CTkFont(size=22, weight="bold"), text_color=PALETTE["fire_red"]).pack(side="left")
        ctk.CTkLabel(brand, text="CLOVER", font=ctk.CTkFont(size=22, weight="bold"), text_color=PALETTE["clover_green"]).pack(side="left")
        ctk.CTkLabel(brand, text=f"  v{APP_VERSION} • {AUTHOR}", font=ctk.CTkFont(size=11), text_color=PALETTE["text_muted"]).pack(side="left", pady=(4, 0))

        sel_box = ctk.CTkFrame(top, fg_color="transparent")
        sel_box.grid(row=0, column=2, sticky="e")
        self.srv_dropdown = ModernDropdown(sel_box, values=["Sin servidores"], width=220, height=34, fg_color=PALETTE["bg_elevated"], button_color=PALETTE["bg_input"], button_hover_color=PALETTE["fire_red"], command=self._on_dropdown_select)
        self.srv_dropdown.pack(side="left", padx=6)
        ctk.CTkButton(sel_box, text="+ Crear", width=85, height=34, fg_color=PALETTE["fire_red"], hover_color=PALETTE["fire_red_hover"], font=ctk.CTkFont(weight="bold"), command=self._open_create_modal).pack(side="left", padx=3)
        ctk.CTkButton(sel_box, text="+ Importar", width=95, height=34, fg_color=PALETTE["bg_elevated"], hover_color=PALETTE["bg_input"], border_width=1, border_color=PALETTE["clover_green"], text_color=PALETTE["clover_green"], font=ctk.CTkFont(weight="bold"), command=self._open_import_dialog).pack(side="left", padx=3)

        # Tarjeta compacta del servidor activo
        self.card = ctk.CTkFrame(self, fg_color=PALETTE["bg_card"], corner_radius=14, border_width=1, border_color=PALETTE["border"])
        self.card.grid(row=1, column=0, padx=24, pady=6, sticky="ew")
        self.card.grid_columnconfigure(0, weight=1)

        left_info = ctk.CTkFrame(self.card, fg_color="transparent")
        left_info.grid(row=0, column=0, padx=20, pady=12, sticky="w")
        self.lbl_srv_name = ctk.CTkLabel(left_info, text="Ningun servidor seleccionado", font=ctk.CTkFont(size=19, weight="bold"))
        self.lbl_srv_name.pack(anchor="w")

        sub_row = ctk.CTkFrame(left_info, fg_color="transparent")
        sub_row.pack(anchor="w", pady=(2, 0))
        self.lbl_status = ctk.CTkLabel(sub_row, text="● Detenido", text_color=PALETTE["fire_red"], font=ctk.CTkFont(size=12, weight="bold"))
        self.lbl_status.pack(side="left")
        self.lbl_meta = ctk.CTkLabel(sub_row, text="  |  Crea o importa un servidor para empezar", text_color=PALETTE["text_muted"], font=ctk.CTkFont(size=12))
        self.lbl_meta.pack(side="left")
        self.btn_ip = ctk.CTkButton(sub_row, text="127.0.0.1:25565 (Copiar)", height=22, fg_color=PALETTE["bg_input"], hover_color="#332940", font=ctk.CTkFont(size=11), command=self._copy_ip)
        self.btn_ip.pack(side="left", padx=10)

        right_ctrl = ctk.CTkFrame(self.card, fg_color="transparent")
        right_ctrl.grid(row=0, column=1, padx=20, pady=12, sticky="e")
        self.lbl_stats = ctk.CTkLabel(right_ctrl, text="RAM: 0 MB  •  CPU: 0%  •  00:00:00", text_color=PALETTE["clover_green"], font=ctk.CTkFont(size=12))
        self.lbl_stats.pack(anchor="e", pady=(0, 6))

        btns = ctk.CTkFrame(right_ctrl, fg_color="transparent")
        btns.pack(anchor="e")
        self.btn_start = ctk.CTkButton(btns, text="Iniciar", width=95, height=34, fg_color=PALETTE["clover_green"], hover_color=PALETTE["clover_green_hover"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=self._start_server)
        self.btn_start.pack(side="left", padx=3)
        self.btn_restart = ctk.CTkButton(btns, text="Reiniciar", width=90, height=34, fg_color=PALETTE["bg_input"], hover_color="#332940", command=self._restart_server, state="disabled")
        self.btn_restart.pack(side="left", padx=3)
        self.btn_stop = ctk.CTkButton(btns, text="Detener", width=95, height=34, fg_color=PALETTE["fire_red"], hover_color=PALETTE["fire_red_hover"], font=ctk.CTkFont(weight="bold"), command=self._stop_server, state="disabled")
        self.btn_stop.pack(side="left", padx=3)

        # Contenedor central de vistas
        self.workspace = ctk.CTkFrame(self, fg_color=PALETTE["bg_card"], corner_radius=14, border_width=1, border_color=PALETTE["border"])
        self.workspace.grid(row=2, column=0, padx=24, pady=6, sticky="nsew")
        self.workspace.grid_rowconfigure(0, weight=1)
        self.workspace.grid_columnconfigure(0, weight=1)

        # Barra inferior flotante estilo Taskbar
        taskbar = ctk.CTkFrame(self, fg_color=PALETTE["bg_elevated"], corner_radius=22, border_width=1, border_color=PALETTE["border"])
        taskbar.grid(row=3, column=0, pady=(6, 14))
        for item in ["Consola", "Plugins", "Mods", "Jugadores", "Backups", "Ajustes"]:
            b = ctk.CTkButton(taskbar, text=item, width=105, height=36, corner_radius=18, fg_color="transparent", hover_color=PALETTE["bg_input"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda v=item: self._switch_view(v))
            b.pack(side="left", padx=4, pady=5)
            self.nav_buttons[item] = b

        self._init_views()
        self._switch_view("Consola")
    def _init_views(self):
        # 1. CONSOLA
        v_con = ctk.CTkFrame(self.workspace, fg_color="transparent")
        v_con.grid_rowconfigure(0, weight=1); v_con.grid_columnconfigure(0, weight=1)
        self.console_box = ctk.CTkTextbox(v_con, fg_color="#070509", text_color="#F1F5F9", font=ctk.CTkFont(family="Consolas", size=12), wrap="word")
        self.console_box.grid(row=0, column=0, columnspan=2, padx=14, pady=(14, 8), sticky="nsew")
        self.console_box.configure(state="disabled")
        self.cmd_entry = ctk.CTkEntry(v_con, placeholder_text="Comando (ej: plugins, say Hola, op Usuario, stop)...", height=38, fg_color=PALETTE["bg_input"], border_width=0)
        self.cmd_entry.grid(row=1, column=0, padx=(14, 6), pady=(0, 14), sticky="ew")
        self.cmd_entry.bind("<Return>", lambda e: self._send_command())
        ctk.CTkButton(v_con, text="Enviar", width=100, height=38, fg_color=PALETTE["clover_green"], hover_color=PALETTE["clover_green_hover"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=self._send_command).grid(row=1, column=1, padx=(0, 14), pady=(0, 14))
        self.views["Consola"] = v_con

        # 2. PLUGINS & 3. MODS (con buscador Modrinth integrado)
        self._build_addon_view("Plugins", "plugins")
        self._build_addon_view("Mods", "mods")

        # 4. JUGADORES (ACL: OP / Whitelist / Bans)
        v_acl = ctk.CTkFrame(self.workspace, fg_color="transparent")
        v_acl.grid_rowconfigure(1, weight=1); v_acl.grid_columnconfigure(0, weight=1)
        acl_bar = ctk.CTkFrame(v_acl, fg_color="transparent")
        acl_bar.grid(row=0, column=0, padx=14, pady=(14, 8), sticky="ew")
        self.ent_player = ctk.CTkEntry(acl_bar, placeholder_text="Nombre del jugador (ej: Zerimar_906)...", width=260, height=34, fg_color=PALETTE["bg_input"], border_width=0)
        self.ent_player.pack(side="left", padx=(0, 8))
        ctk.CTkButton(acl_bar, text="+ Dar OP", width=95, height=34, fg_color=PALETTE["clover_green"], hover_color=PALETTE["clover_green_hover"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=lambda: self._acl_action("op")).pack(side="left", padx=3)
        ctk.CTkButton(acl_bar, text="+ Whitelist", width=100, height=34, fg_color=PALETTE["bg_input"], command=lambda: self._acl_action("whitelist")).pack(side="left", padx=3)
        ctk.CTkButton(acl_bar, text="Banear", width=90, height=34, fg_color=PALETTE["fire_red"], hover_color=PALETTE["fire_red_hover"], command=lambda: self._acl_action("ban")).pack(side="left", padx=3)
        ctk.CTkButton(acl_bar, text="Activar Whitelist", width=130, height=34, fg_color=PALETTE["bg_elevated"], command=lambda: self._send_raw("whitelist on")).pack(side="right", padx=3)
        self.acl_scroll = ctk.CTkScrollableFrame(v_acl, fg_color="#0D0A10")
        self.acl_scroll.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="nsew")
        self.views["Jugadores"] = v_acl

        # 5. BACKUPS
        v_bkp = ctk.CTkFrame(self.workspace, fg_color="transparent")
        v_bkp.grid_rowconfigure(1, weight=1); v_bkp.grid_columnconfigure(0, weight=1)
        bkp_bar = ctk.CTkFrame(v_bkp, fg_color="transparent")
        bkp_bar.grid(row=0, column=0, padx=14, pady=(14, 8), sticky="ew")
        ctk.CTkLabel(bkp_bar, text="Copias de Seguridad (.zip)", font=ctk.CTkFont(size=15, weight="bold")).pack(side="left")
        ctk.CTkButton(bkp_bar, text="Crear Backup Ahora", height=34, fg_color=PALETTE["clover_green"], hover_color=PALETTE["clover_green_hover"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=self._create_backup).pack(side="right")
        self.backups_scroll = ctk.CTkScrollableFrame(v_bkp, fg_color="#0D0A10")
        self.backups_scroll.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="nsew")
        self.views["Backups"] = v_bkp

        # 6. AJUSTES
        v_set = ctk.CTkFrame(self.workspace, fg_color="transparent")
        v_set.grid_columnconfigure(1, weight=1)
        self.ent_name = self._setting_row(v_set, 0, "Nombre del Servidor:")
        self.ent_type = self._setting_row(v_set, 1, "Nucleo (Arclight / Forge / Paper / Vanilla):")
        self.ent_mcver = self._setting_row(v_set, 2, "Version de Minecraft (ej: 1.20.1):")
        self.ent_jar = self._setting_row(v_set, 3, "Archivo .jar principal:")
        self.ent_java = self._setting_row(v_set, 4, "Ruta de Java.exe:")
        self.ent_ram = self._setting_row(v_set, 5, "RAM Maxima (GB):")
        self.ent_flags = self._setting_row(v_set, 6, "Argumentos JVM:")
        s_btns = ctk.CTkFrame(v_set, fg_color="transparent")
        s_btns.grid(row=7, column=0, columnspan=2, padx=16, pady=16, sticky="ew")
        ctk.CTkButton(s_btns, text="Guardar Cambios", height=36, fg_color=PALETTE["clover_green"], hover_color=PALETTE["clover_green_hover"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=self._save_settings).pack(side="left", padx=4)
        ctk.CTkButton(s_btns, text="Abrir Carpeta", height=36, fg_color=PALETTE["bg_input"], command=self._open_folder).pack(side="left", padx=4)
        ctk.CTkButton(s_btns, text="server.properties", height=36, fg_color=PALETTE["bg_input"], command=self._edit_props).pack(side="left", padx=4)
        ctk.CTkButton(s_btns, text="Eliminar de la lista", height=36, fg_color=PALETTE["fire_red"], hover_color=PALETTE["fire_red_hover"], command=self._remove_server).pack(side="right", padx=4)
        self.views["Ajustes"] = v_set

    def _setting_row(self, parent, r, label):
        ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=13)).grid(row=r, column=0, padx=18, pady=7, sticky="w")
        e = ctk.CTkEntry(parent, height=32, fg_color=PALETTE["bg_input"], border_width=0)
        e.grid(row=r, column=1, padx=18, pady=7, sticky="ew")
        return e

    def _build_addon_view(self, view_name, folder):
        v = ctk.CTkFrame(self.workspace, fg_color="transparent")
        v.grid_rowconfigure(1, weight=1); v.grid_columnconfigure(0, weight=1)
        bar = ctk.CTkFrame(v, fg_color="transparent")
        bar.grid(row=0, column=0, padx=14, pady=(14, 8), sticky="ew")
        lbl = ctk.CTkLabel(bar, text=f"{view_name}: 0", font=ctk.CTkFont(size=14, weight="bold"))
        lbl.pack(side="left")
        ctk.CTkButton(bar, text="Descargar de Modrinth", width=165, height=32, fg_color=PALETTE["fire_red"], hover_color=PALETTE["fire_red_hover"], font=ctk.CTkFont(weight="bold"), command=lambda f=folder: self._open_modrinth_modal(f)).pack(side="right", padx=4)
        ctk.CTkButton(bar, text="+ Local .jar", width=105, height=32, fg_color=PALETTE["clover_green"], hover_color=PALETTE["clover_green_hover"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=lambda f=folder: self._import_addon(f)).pack(side="right", padx=4)
        ctk.CTkButton(bar, text="Carpeta", width=85, height=32, fg_color=PALETTE["bg_input"], command=lambda f=folder: self._open_sub(f)).pack(side="right", padx=4)
        scroll = ctk.CTkScrollableFrame(v, fg_color="#0D0A10")
        scroll.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="nsew")
        self.views[view_name] = v
        if folder == "plugins": self.plugins_lbl, self.plugins_scroll = lbl, scroll
        else: self.mods_lbl, self.mods_scroll = lbl, scroll

    def _switch_view(self, name):
        self.active_view = name
        for k, frame in self.views.items():
            if k == name: frame.grid(row=0, column=0, sticky="nsew")
            else: frame.grid_forget()
        for k, btn in self.nav_buttons.items():
            if k == name:
                btn.configure(fg_color=PALETTE["fire_red"] if k in ["Consola", "Ajustes"] else PALETTE["clover_green"], text_color="#FFFFFF" if k in ["Consola", "Ajustes"] else "#052E16")
            else:
                btn.configure(fg_color="transparent", text_color=PALETTE["text"])
        if name == "Jugadores": self._refresh_acl()
    def _refresh_selector(self):
        names = [s["name"] for s in self.servers] if self.servers else ["Sin servidores"]
        self.srv_dropdown.configure(values=names)
        if self.current_server and self.current_server["name"] in names:
            self.srv_dropdown.set(self.current_server["name"])

    def _on_dropdown_select(self, choice):
        for s in self.servers:
            if s["name"] == choice:
                self._select_server(s); break

    def _select_server(self, srv):
        if self.running:
            messagebox.showwarning(APP_NAME, "Deten el servidor antes de cambiar de instancia."); return
        self.current_server = srv
        self._refresh_selector()
        self.lbl_srv_name.configure(text=srv["name"])
        self.lbl_meta.configure(text=f"  |  {srv['type']} {srv.get('mc_version', '1.20.1')}  •  {srv['ram']}GB RAM")
        for ent, val in [(self.ent_name, srv["name"]), (self.ent_type, srv["type"]), (self.ent_mcver, srv.get("mc_version", "1.20.1")), (self.ent_jar, srv["jar"]), (self.ent_java, srv["java"]), (self.ent_ram, str(srv["ram"])), (self.ent_flags, srv.get("flags", ""))]:
            ent.delete(0, "end"); ent.insert(0, val)
        self._refresh_addons(); self._refresh_backups(); self._refresh_acl()

    def _copy_ip(self):
        self.clipboard_clear(); self.clipboard_append("127.0.0.1:25565")
        self.btn_ip.configure(text="Copiado: 127.0.0.1:25565")
        self.after(2000, lambda: self.btn_ip.configure(text="127.0.0.1:25565 (Copiar)"))

    def _open_import_dialog(self):
        folder = filedialog.askdirectory(title="Selecciona la carpeta de tu servidor")
        if not folder: return
        jars = [f for f in os.listdir(folder) if f.endswith(".jar")]
        d_jar = "server.jar" if "server.jar" in jars else (jars[0] if jars else "server.jar")
        s_type = "Arclight" if (os.path.exists(os.path.join(folder, "arclight.conf")) or "arclight" in d_jar.lower()) else ("Forge" if os.path.exists(os.path.join(folder, "mods")) else "Paper")
        j17 = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "java", "oracle-java17", "bin", "java.exe")
        new_srv = {"id": str(int(time.time()*1000)), "name": os.path.basename(folder), "path": folder, "type": s_type, "mc_version": "1.20.1", "jar": d_jar, "java": j17 if os.path.isfile(j17) else "java", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
        self.servers.append(new_srv); save_servers(self.servers); self._select_server(new_srv)

    def _open_create_modal(self):
        win = ctk.CTkToplevel(self); win.title("Crear Nuevo Servidor"); win.geometry("460x380"); win.configure(fg_color=PALETTE["bg_card"]); win.grab_set()
        ctk.CTkLabel(win, text="Crear Servidor Nuevo", font=ctk.CTkFont(size=18, weight="bold"), text_color=PALETTE["clover_green"]).pack(pady=(16, 10))
        e_name = ctk.CTkEntry(win, placeholder_text="Nombre (ej: MiServerArclight)", width=360, height=34, fg_color=PALETTE["bg_input"], border_width=0); e_name.pack(pady=6)
        opt_type = ModernDropdown(win, values=["Arclight", "Paper", "Vanilla"], width=360, height=34, fg_color=PALETTE["bg_input"], button_color=PALETTE["fire_red"]); opt_type.pack(pady=6)
        e_ver = ctk.CTkEntry(win, placeholder_text="Version MC (ej: 1.20.1)", width=360, height=34, fg_color=PALETTE["bg_input"], border_width=0); e_ver.insert(0, "1.20.1"); e_ver.pack(pady=6)
        e_ram = ctk.CTkEntry(win, placeholder_text="RAM en GB (ej: 6)", width=360, height=34, fg_color=PALETTE["bg_input"], border_width=0); e_ram.insert(0, "6"); e_ram.pack(pady=6)
        lbl_prog = ctk.CTkLabel(win, text="", text_color=PALETTE["text_muted"]); lbl_prog.pack(pady=6)

        def do_create():
            name = e_name.get().strip() or f"Server_{int(time.time())}"
            stype = opt_type.get(); ver = e_ver.get().strip() or "1.20.1"; ram = int(e_ram.get().strip() or "4")
            dest = os.path.join(DATA_DIR, "servers", name); os.makedirs(dest, exist_ok=True)
            lbl_prog.configure(text="Descargando nucleo oficial...")
            def dl():
                try:
                    url = None
                    if stype == "Arclight":
                        r = requests.get('https://modrinth.com["forge"]', timeout=15).json()
                        m = [x for x in r if ver in x.get("game_versions", [])]
                        if m: url = m[0]["files"][0]["url"]
                    elif stype == "Paper":
                        b = requests.get(f"https://papermc.io{ver}", timeout=15).json()["builds"][-1]
                        url = f"https://papermc.io{ver}/builds/{b}/downloads/paper-{ver}-{b}.jar"
                    elif stype == "Vanilla":
                        man = requests.get("https://mojang.com", timeout=15).json()
                        vurl = next(v["url"] for v in man["versions"] if v["id"] == ver)
                        url = requests.get(vurl, timeout=15).json()["downloads"]["server"]["url"]
                    if not url: raise Exception(f"No se encontro {stype} para {ver}")
                    data = requests.get(url, timeout=60).content
                    with open(os.path.join(dest, "server.jar"), "wb") as f: f.write(data)
                    with open(os.path.join(dest, "eula.txt"), "w") as f: f.write("eula=true\n")
                    j17 = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "java", "oracle-java17", "bin", "java.exe")
                    srv = {"id": str(int(time.time()*1000)), "name": name, "path": dest, "type": stype, "mc_version": ver, "jar": "server.jar", "java": j17 if os.path.isfile(j17) else "java", "ram": ram, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
                    self.servers.append(srv); save_servers(self.servers)
                    self.after(0, lambda: (self._select_server(srv), win.destroy()))
                except Exception as ex:
                    self.after(0, lambda: lbl_prog.configure(text=f"Error: {ex}", text_color=PALETTE["fire_red"]))
            threading.Thread(target=dl, daemon=True).start()

        ctk.CTkButton(win, text="Crear e Instalar", width=200, height=38, fg_color=PALETTE["clover_green"], hover_color=PALETTE["clover_green_hover"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=do_create).pack(pady=10)

    def _open_modrinth_modal(self, folder):
        if not self.current_server: return
        win = ctk.CTkToplevel(self); win.title(f"Descargar {folder.capitalize()} - Modrinth"); win.geometry("680x520"); win.configure(fg_color=PALETTE["bg_card"]); win.grab_set()
        top = ctk.CTkFrame(win, fg_color="transparent"); top.pack(fill="x", padx=16, pady=12)
        q_ent = ctk.CTkEntry(top, placeholder_text=f"Buscar {folder} en Modrinth...", height=36, fg_color=PALETTE["bg_input"], border_width=0); q_ent.pack(side="left", fill="x", expand=True, padx=(0, 8))
        res_scroll = ctk.CTkScrollableFrame(win, fg_color="#0D0A10"); res_scroll.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        ver = self.current_server.get("mc_version", "1.20.1")
        loader = "paper" if folder == "plugins" else "forge"

        def search():
            for w in res_scroll.winfo_children(): w.destroy()
            q = q_ent.get().strip()
            facets = f'[["categories:{loader}"],["versions:{ver}"]]'
            def worker():
                try:
                    hits = requests.get("https://modrinth.com", params={"query": q, "facets": facets, "limit": 15}, timeout=15).json().get("hits", [])
                    def render():
                        for h in hits:
                            row = ctk.CTkFrame(res_scroll, fg_color=PALETTE["bg_elevated"], corner_radius=8); row.pack(fill="x", pady=4, padx=4)
                            ctk.CTkLabel(row, text=f"{h['title']}\n{h['description'][:65]}...", justify="left", font=ctk.CTkFont(size=12)).pack(side="left", padx=12, pady=8)
                            ctk.CTkButton(row, text="Instalar", width=90, height=30, fg_color=PALETTE["clover_green"], text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=lambda pid=h["project_id"], b=row: install_proj(pid, b)).pack(side="right", padx=10)
                    self.after(0, render)
                except Exception as e:
                    self.after(0, lambda: ctk.CTkLabel(res_scroll, text=f"Error: {e}").pack())
            threading.Thread(target=worker, daemon=True).start()

        def install_proj(pid, row_widget):
            def dl():
                try:
                    vers = requests.get(f"https://modrinth.com{pid}/version", params={"loaders": f'["{loader}"]', "game_versions": f'["{ver}"]'}, timeout=15).json()
                    if not vers: return
                    finfo = vers[0]["files"][0]
                    dest = os.path.join(self.current_server["path"], folder); os.makedirs(dest, exist_ok=True)
                    with open(os.path.join(dest, finfo["filename"]), "wb") as f: f.write(requests.get(finfo["url"], timeout=60).content)
                    self.after(0, lambda: (self._refresh_addons(), messagebox.showinfo(APP_NAME, f"Instalado: {finfo['filename']}")))
                except Exception as e:
                    self.after(0, lambda: messagebox.showerror(APP_NAME, f"Error descargando: {e}"))
            threading.Thread(target=dl, daemon=True).start()

        q_ent.bind("<Return>", lambda e: search())
        ctk.CTkButton(top, text="Buscar", width=95, height=36, fg_color=PALETTE["fire_red"], command=search).pack(side="right")
        search()
    def _acl_action(self, kind):
        if not self.current_server: return
        user = self.ent_player.get().strip()
        if not user: return
        self.ent_player.delete(0, "end")
        if self.running and self.proc:
            cmd = f"op {user}" if kind == "op" else (f"whitelist add {user}" if kind == "whitelist" else f"ban {user}")
            self._send_raw(cmd)
        else:
            fname = "ops.json" if kind == "op" else ("whitelist.json" if kind == "whitelist" else "banned-players.json")
            fpath = os.path.join(self.current_server["path"], fname)
            data = []
            if os.path.isfile(fpath):
                try: data = json.load(open(fpath, "r", encoding="utf-8"))
                except Exception: data = []
            if not any(x.get("name", "").lower() == user.lower() for x in data):
                entry = {"uuid": "00000000-0000-0000-0000-000000000000", "name": user}
                if kind == "op": entry.update({"level": 4, "bypassesPlayerLimit": False})
                data.append(entry)
                json.dump(data, open(fpath, "w", encoding="utf-8"), indent=2)
        self.after(400, self._refresh_acl)

    def _refresh_acl(self):
        for w in self.acl_scroll.winfo_children(): w.destroy()
        if not self.current_server: return
        for fname, tag, col in [("ops.json", "OP", PALETTE["clover_green"]), ("whitelist.json", "WHITELIST", "#38BDF8"), ("banned-players.json", "BANEADO", PALETTE["fire_red"])]:
            fpath = os.path.join(self.current_server["path"], fname)
            if os.path.isfile(fpath):
                try:
                    for item in json.load(open(fpath, "r", encoding="utf-8")):
                        row = ctk.CTkFrame(self.acl_scroll, fg_color=PALETTE["bg_elevated"], corner_radius=8); row.pack(fill="x", padx=6, pady=3)
                        ctk.CTkLabel(row, text=f"[{tag}]  {item.get('name', '?')}", text_color=col, font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=12, pady=6)
                except Exception: pass

    def _save_settings(self):
        if not self.current_server: return
        self.current_server["name"] = self.ent_name.get().strip() or self.current_server["name"]
        self.current_server["type"] = self.ent_type.get().strip() or "Arclight"
        self.current_server["mc_version"] = self.ent_mcver.get().strip() or "1.20.1"
        self.current_server["jar"] = self.ent_jar.get().strip() or "server.jar"
        self.current_server["java"] = self.ent_java.get().strip() or "java"
        try: self.current_server["ram"] = int(self.ent_ram.get().strip())
        except ValueError: self.current_server["ram"] = 4
        self.current_server["flags"] = self.ent_flags.get().strip()
        save_servers(self.servers); self._select_server(self.current_server)
        messagebox.showinfo(APP_NAME, "Ajustes guardados.")

    def _remove_server(self):
        if not self.current_server or self.running: return
        if messagebox.askyesno(APP_NAME, f"Quitar '{self.current_server['name']}' de IgnisClover?"):
            self.servers = [s for s in self.servers if s["id"] != self.current_server["id"]]
            save_servers(self.servers); self.current_server = None; self._refresh_selector()

    def _log(self, text):
        self.console_box.configure(state="normal"); self.console_box.insert("end", ANSI_RE.sub("", text)); self.console_box.see("end"); self.console_box.configure(state="disabled")

    def _start_server(self):
        if not self.current_server or self.running: return
        srv = self.current_server; jar_path = os.path.join(srv["path"], srv["jar"])
        if not os.path.isfile(jar_path): messagebox.showerror(APP_NAME, f"No existe: {jar_path}"); return
        self.console_box.configure(state="normal"); self.console_box.delete("1.0", "end"); self.console_box.configure(state="disabled")
        ram = srv.get("ram", 4); extra = [f for f in srv.get("flags", "").split(" ") if f]
        cmd = [srv["java"], f"-Xms{max(1, ram//2)}G", f"-Xmx{ram}G"] + extra + ["-jar", srv["jar"], "nogui"]
        self._log(f"[{APP_NAME}] Iniciando {srv['name']} ({srv['type']})...\n")
        try:
            self.proc = subprocess.Popen(cmd, cwd=srv["path"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            self.ps_proc = psutil.Process(self.proc.pid); self.running = True; self.start_time = time.time()
            self.btn_start.configure(state="disabled"); self.btn_stop.configure(state="normal"); self.btn_restart.configure(state="normal")
            self.lbl_status.configure(text="● En linea", text_color=PALETTE["clover_green"])
            threading.Thread(target=self._read_out, daemon=True).start()
        except Exception as e: messagebox.showerror(APP_NAME, f"Error Java: {e}")

    def _read_out(self):
        try:
            for line in self.proc.stdout: self.after(0, self._log, line)
        except Exception: pass
        finally: self.after(0, self._on_exit)

    def _on_exit(self):
        was_restarting = getattr(self, "_restarting", False); self._restarting = False
        self.running = False; self.proc = None; self.ps_proc = None; self.start_time = None
        self.btn_start.configure(state="normal"); self.btn_stop.configure(state="disabled"); self.btn_restart.configure(state="disabled")
        self.lbl_status.configure(text="● Detenido", text_color=PALETTE["fire_red"])
        self.lbl_stats.configure(text="RAM: 0 MB  •  CPU: 0%  •  00:00:00")
        self._log(f"\n[{APP_NAME}] Servidor detenido.\n")
        if was_restarting: self.after(1000, self._start_server)

    def _send_raw(self, cmd):
        if self.running and self.proc:
            try: self.proc.stdin.write(cmd + "\n"); self.proc.stdin.flush(); self._log(f"> {cmd}\n")
            except Exception as e: self._log(f"[Error]: {e}\n")

    def _send_command(self):
        cmd = self.cmd_entry.get().strip()
        if cmd: self.cmd_entry.delete(0, "end"); self._send_raw(cmd)

    def _stop_server(self): self._send_raw("stop")
    def _restart_server(self):
        if self.running: self._restarting = True; self._stop_server()

    def _update_metrics(self):
        if self.running and self.ps_proc:
            try:
                mb = self.ps_proc.memory_info().rss / (1024*1024)
                cpu = self.ps_proc.cpu_percent(interval=None) / max(1, psutil.cpu_count())
                h, r = divmod(int(time.time() - self.start_time), 3600); m, s = divmod(r, 60)
                self.lbl_stats.configure(text=f"RAM: {mb:.0f} MB  •  CPU: {cpu:.1f}%  •  {h:02d}:{m:02d}:{s:02d}")
            except Exception: pass
        self.after(1500, self._update_metrics)

    def _refresh_addons(self):
        if not self.current_server: return
        self._fill_addons("plugins", self.plugins_scroll, self.plugins_lbl, "Plugins")
        self._fill_addons("mods", self.mods_scroll, self.mods_lbl, "Mods")

    def _fill_addons(self, folder, box, lbl, title):
        for w in box.winfo_children(): w.destroy()
        act = os.path.join(self.current_server["path"], folder); dis = os.path.join(self.current_server["path"], f"disabled-{folder}")
        items = []
        if os.path.isdir(act): items += [(f, os.path.join(act, f), True) for f in sorted(os.listdir(act)) if f.endswith(".jar")]
        if os.path.isdir(dis): items += [(f, os.path.join(dis, f), False) for f in sorted(os.listdir(dis)) if f.endswith(".jar")]
        lbl.configure(text=f"{title}: {len(items)}")
        for name, full, en in items:
            row = ctk.CTkFrame(box, fg_color=PALETTE["bg_elevated"], corner_radius=8); row.pack(fill="x", padx=6, pady=3)
            ctk.CTkLabel(row, text=f"{'[ON]' if en else '[OFF]'}  {name}", text_color=PALETTE["clover_green"] if en else PALETTE["text_muted"]).pack(side="left", padx=12, pady=6)
            ctk.CTkButton(row, text="Eliminar", width=70, height=26, fg_color=PALETTE["fire_red"], command=lambda p=full: self._del_addon(p)).pack(side="right", padx=6)
            ctk.CTkButton(row, text="Desactivar" if en else "Activar", width=80, height=26, fg_color=PALETTE["bg_input"], command=lambda fn=folder, n=name, e=en: self._tog_addon(fn, n, e)).pack(side="right", padx=3)

    def _import_addon(self, folder):
        if not self.current_server: return
        files = filedialog.askopenfilenames(filetypes=[("JAR", "*.jar")])
        if not files: return
        dest = os.path.join(self.current_server["path"], folder); os.makedirs(dest, exist_ok=True)
        for f in files: shutil.copy2(f, os.path.join(dest, os.path.basename(f)))
        self._refresh_addons()

    def _tog_addon(self, folder, name, en):
        base = self.current_server["path"]
        s = os.path.join(base, folder if en else f"disabled-{folder}"); d = os.path.join(base, f"disabled-{folder}" if en else folder); os.makedirs(d, exist_ok=True)
        try: shutil.move(os.path.join(s, name), os.path.join(d, name)); self._refresh_addons()
        except Exception as e: messagebox.showerror(APP_NAME, str(e))

    def _del_addon(self, path):
        if messagebox.askyesno(APP_NAME, f"Eliminar {os.path.basename(path)}?"):
            try: os.remove(path); self._refresh_addons()
            except Exception as e: messagebox.showerror(APP_NAME, str(e))

    def _refresh_backups(self):
        for w in self.backups_scroll.winfo_children(): w.destroy()
        if not self.current_server: return
        bdir = os.path.join(DATA_DIR, "backups", self.current_server["name"])
        if not os.path.isdir(bdir): return
        for f in sorted(os.listdir(bdir), reverse=True):
            if f.endswith(".zip"):
                mb = os.path.getsize(os.path.join(bdir, f)) / (1024*1024)
                row = ctk.CTkFrame(self.backups_scroll, fg_color=PALETTE["bg_elevated"], corner_radius=8); row.pack(fill="x", padx=6, pady=3)
                ctk.CTkLabel(row, text=f"{f}  ({mb:.1f} MB)").pack(side="left", padx=12, pady=6)

    def _create_backup(self):
        if not self.current_server: return
        srv = self.current_server; bdir = os.path.join(DATA_DIR, "backups", srv["name"]); os.makedirs(bdir, exist_ok=True)
        zpath = os.path.join(bdir, f"{srv['name']}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.zip")
        def wk():
            with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
                for rd, _, fls in os.walk(srv["path"]):
                    for fl in fls: zf.write(os.path.join(rd, fl), os.path.relpath(os.path.join(rd, fl), srv["path"]))
            self.after(0, lambda: (self._refresh_backups(), messagebox.showinfo(APP_NAME, "Backup completado.")))
        threading.Thread(target=wk, daemon=True).start()

    def _open_folder(self):
        if self.current_server: os.startfile(self.current_server["path"])
    def _open_sub(self, s):
        if self.current_server: t = os.path.join(self.current_server["path"], s); os.makedirs(t, exist_ok=True); os.startfile(t)
    def _edit_props(self):
        if self.current_server: p = os.path.join(self.current_server["path"], "server.properties"); os.startfile(p) if os.path.isfile(p) else None
    def _on_close(self):
        if self.running:
            if not messagebox.askyesno(APP_NAME, "El servidor sigue encendido. Detener y salir?"): return
            self._stop_server()
        self.destroy()

app = IgnisCloverApp()
app.mainloop()
