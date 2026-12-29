from modern_ui import ModernDropdown
import os, json, shutil, threading
from tkinter import filedialog
from modern_ui import messagebox
import customtkinter as ctk
from core import APP_NAME, DATA_DIR, save_servers

P = {"bg": "#171624", "card": "#212033", "elev": "#2B2942", "bdr": "#383654", "red": "#9F0712", "red_l": "#DC2626", "purp": "#6E11B0", "purp_l": "#9333EA", "txt": "#F8FAFC", "mut": "#9CA3AF"}

def read_prop(srv_path, key, default=""):
    fp = os.path.join(srv_path, "server.properties")
    if not os.path.isfile(fp): return default
    for l in open(fp, "r", encoding="utf-8", errors="ignore"):
        if l.strip().startswith(key + "="): return l.strip().split("=", 1)[1]
    return default

def write_prop(srv_path, key, val):
    fp = os.path.join(srv_path, "server.properties")
    lines = open(fp, "r", encoding="utf-8", errors="ignore").readlines() if os.path.isfile(fp) else []
    found = False
    for i, l in enumerate(lines):
        if l.strip().startswith(key + "="):
            lines[i] = f"{key}={val}\n"; found = True; break
    if not found: lines.append(f"{key}={val}\n")
    open(fp, "w", encoding="utf-8").writelines(lines)

class ConfigFilesDialog(ctk.CTkToplevel):
    def __init__(self, master, srv):
        super().__init__(master); self.srv = srv
        self.title("Editar archivos de configuracion"); self.geometry("760x520"); self.configure(fg_color=P["bg"]); self.grab_set()
        cands = ["server.properties", "arclight.conf", "bukkit.yml", "spigot.yml", "paper-global.yml"]
        avail = [f for f in cands if os.path.isfile(os.path.join(srv["path"], f))] or ["server.properties"]
        top = ctk.CTkFrame(self, fg_color="transparent", scrollbar_button_color="#1D1C2E", scrollbar_button_hover_color="#6E11B0"); top.pack(fill="x", padx=18, pady=10)
        self.sel = ModernDropdown(top, values=avail, width=220, height=34, corner_radius=17, fg_color=P["card"], button_color=P["purp"], command=self.load_f)
        self.sel.pack(side="left")
        ctk.CTkButton(top, text="GUARDAR ARCHIVO", width=160, height=34, corner_radius=17, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=self.save_f).pack(side="right")
        self.txt = ctk.CTkTextbox(self, fg_color="#11101B", text_color="#E2E8F0", font=ctk.CTkFont(family="Consolas", size=12))
        self.txt.pack(fill="both", expand=True, padx=18, pady=(0, 14))
        self.load_f(avail[0])

    def load_f(self, fname):
        fp = os.path.join(self.srv["path"], fname)
        self.txt.delete("1.0", "end")
        if os.path.isfile(fp): self.txt.insert("1.0", open(fp, "r", encoding="utf-8", errors="ignore").read())

    def save_f(self):
        fp = os.path.join(self.srv["path"], self.sel.get())
        open(fp, "w", encoding="utf-8").write(self.txt.get("1.0", "end"))
        messagebox.showinfo(APP_NAME, f"{self.sel.get()} guardado.")

class WorldManagerDialog(ctk.CTkToplevel):
    def __init__(self, master, srv):
        super().__init__(master); self.srv = srv
        self.title("Modificar el archivo de mundo"); self.geometry("480x280"); self.configure(fg_color=P["bg"]); self.grab_set()
        ctk.CTkLabel(self, text="Gestion del mundo ('world')", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(18, 8))
        ctk.CTkLabel(self, text="Importa un mapa existente o regenera un mundo limpio:", text_color=P["mut"]).pack(pady=4)
        ctk.CTkButton(self, text="IMPORTAR CARPETA DE MUNDO", width=260, height=38, corner_radius=19, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=self.imp_world).pack(pady=8)
        ctk.CTkButton(self, text="ABRIR CARPETA WORLD", width=260, height=36, corner_radius=18, fg_color=P["card"], command=lambda: (os.makedirs(os.path.join(srv["path"],"world"), exist_ok=True), os.startfile(os.path.join(srv["path"],"world")))).pack(pady=4)
        ctk.CTkButton(self, text="REGENERAR MUNDO (BORRAR WORLD)", width=260, height=36, corner_radius=18, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(weight="bold"), command=self.del_world).pack(pady=8)

    def imp_world(self):
        src = filedialog.askdirectory(title="Selecciona la carpeta del mundo (con level.dat)")
        if not src: return
        dst = os.path.join(self.srv["path"], "world")
        if os.path.isdir(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst)
        messagebox.showinfo(APP_NAME, "Mundo importado correctamente."); self.destroy()

    def del_world(self):
        dst = os.path.join(self.srv["path"], "world")
        if os.path.isdir(dst) and messagebox.askyesno(APP_NAME, "Eliminar carpeta 'world' para generar un mundo nuevo al iniciar?"):
            shutil.rmtree(dst); messagebox.showinfo(APP_NAME, "Mundo eliminado. Se creara uno nuevo al iniciar."); self.destroy()
class ScriptsView:
    def __init__(self, app):
        self.app = app; self.srv = app.srv
        self.dp_dir = os.path.join(self.srv["path"], "world", "datapacks")
        os.makedirs(self.dp_dir, exist_ok=True)
        self.build()

    def build(self):
        self.app.clear_body()
        self.app.banner.configure(text=f"Gestor de scripts & datapacks: '{self.srv['name']}'", fg_color=P["purp"])
        self.app.lbl_crumb.configure(text=f"  Inicio  ›  {self.srv['name']}  ›  Scripts & Datapacks")
        files = sorted(os.listdir(self.dp_dir))
        ctk.CTkLabel(self.app.body, text=f"Scripts / Datapacks instalados  -  {len(files) if files else 'No hay elementos'}", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(16, 8))
        box = ctk.CTkScrollableFrame(self.app.body, fg_color="transparent", scrollbar_button_color="#1D1C2E", scrollbar_button_hover_color="#6E11B0"); box.pack(fill="both", expand=True, padx=80, pady=6)
        if not files:
            ctk.CTkLabel(box, text="Gestiona aqui tus datapacks (.zip) o scripts personalizados", text_color=P["mut"], font=ctk.CTkFont(slant="italic")).pack(pady=60)
        for f in files:
            fp = os.path.join(self.dp_dir, f)
            row = ctk.CTkFrame(box, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=f"  {f}", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=14, pady=10)
            ctk.CTkButton(row, text="X", width=30, height=28, corner_radius=14, fg_color=P["red"], command=lambda p=fp: (os.remove(p) if os.path.isfile(p) else shutil.rmtree(p), self.build())).pack(side="right", padx=10)
        bot = ctk.CTkFrame(self.app.body, fg_color="#11101B", corner_radius=22, border_width=1, border_color=P["bdr"]); bot.pack(pady=8)
        ctk.CTkButton(bot, text="  importar", image=self.app.ico["import"], compound="left", width=125, height=34, corner_radius=17, fg_color="transparent", hover_color=P["elev"], command=self.imp).pack(side="left", padx=6, pady=4)
        ctk.CTkButton(bot, text="  crear datapack", image=self.app.ico["addons"], compound="left", width=155, height=34, corner_radius=17, fg_color="transparent", hover_color=P["elev"], text_color="#C084FC", font=ctk.CTkFont(weight="bold"), command=self.create_dp).pack(side="left", padx=6, pady=4)

    def imp(self):
        fs = filedialog.askopenfilenames(filetypes=[("Datapack ZIP", "*.zip"), ("Todos", "*.*")])
        for f in fs: shutil.copy2(f, os.path.join(self.dp_dir, os.path.basename(f)))
        if fs: self.build()

    def create_dp(self):
        d = os.path.join(self.dp_dir, "ignis_custom_pack"); os.makedirs(os.path.join(d, "data", "ignis", "functions"), exist_ok=True)
        open(os.path.join(d, "pack.mcmeta"), "w").write('{"pack":{"pack_format":15,"description":"IgnisClover Custom Pack"}}')
        open(os.path.join(d, "data", "ignis", "functions", "hello.mcfunction"), "w").write("say IgnisClover Script Activo!\n")
        self.build(); messagebox.showinfo(APP_NAME, "Datapack 'ignis_custom_pack' creado en world/datapacks.")

def render_global_settings(app):
    from audio_fx import SFX, UI_THEMES, MUSIC_TRACKS, load_app_cfg, save_app_cfg
    app.dock_wrap.place(relx=0.5, rely=1.0, y=-34, anchor="center")
    app.clear_body()
    app.banner.configure(text="Configuración", fg_color=P["purp"])
    app.lbl_crumb.configure(text="  Inicio  ›  Configuración")

    ctk.CTkLabel(app.body, text="Modificar la configuración de IgnisClover", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(14, 10))
    grid = ctk.CTkFrame(app.body, fg_color="transparent")
    grid.pack(fill="both", expand=True, padx=24, pady=6)
    grid.grid_columnconfigure((0, 1), weight=1)
    grid.grid_rowconfigure(0, weight=1)

    cfg = load_app_cfg()

    # Tarjeta izquierda: General e Idioma
    c1 = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
    c1.grid(row=0, column=0, padx=8, pady=6, sticky="nsew")
    ctk.CTkLabel(c1, text="general e idioma", text_color=P["mut"], font=ctk.CTkFont(size=12, slant="italic")).pack(pady=(14, 8))

    langs = ["Español (ES)", "English (EN)", "Français (FR)", "Italiano (IT)", "Deutsch (DE)", "Português (PT)"]
    cur_lang = cfg.get("lang", getattr(app, "lang", "Español (ES)"))
    lang_menu = ModernDropdown(c1, values=langs, width=380, height=42, corner_radius=21, fg_color=P["elev"], button_color=P["purp"], button_hover_color=P["purp_l"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda v: setattr(app, "lang", v))
    lang_menu.set(cur_lang if cur_lang in langs else langs[0])
    lang_menu.pack(pady=8)

    ctk.CTkButton(c1, text="VER HISTORIAL DE VERSIONES", width=380, height=40, corner_radius=20, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: messagebox.showinfo(APP_NAME, "IgnisClover v11.0.0\n- Splash Screen animado\n- 10 Núcleos oficiales + Snapshots\n- Modpacks Modrinth con Carátulas\n- Vinculación playit.gg (third-party-code)\n- Sonidos Mechvibes + Música FiftySounds")).pack(pady=8)

    sw_anim = ctk.CTkSwitch(c1, text="activar animación de entrada", progress_color=P["purp_l"], font=ctk.CTkFont(size=12))
    if cfg.get("anim", True): sw_anim.select()
    sw_anim.pack(pady=(10, 14))

    # Tarjeta derecha: Audio, Volumen, Sonidos UI y Musica
    c2 = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
    c2.grid(row=0, column=1, padx=8, pady=6, sticky="nsew")
    ctk.CTkLabel(c2, text="volumen, efectos UI y música relajante", text_color=P["mut"], font=ctk.CTkFont(size=12, slant="italic")).pack(pady=(14, 8))

    vrow = ctk.CTkFrame(c2, fg_color="transparent")
    vrow.pack(fill="x", padx=28, pady=4)
    lbl_v = ctk.CTkLabel(vrow, text=f"Sonidos: {int(round((SFX.ui_vol/0.01)*100))}%", font=ctk.CTkFont(size=12, weight="bold"), width=125, anchor="w")
    lbl_v.pack(side="left")
    sl_vol = ctk.CTkSlider(vrow, from_=0, to=1, progress_color=P["purp_l"], button_color="#FFFFFF", command=lambda val: (lbl_v.configure(text=f"Sonidos: {int(round(val*100))}%"), SFX.set_ui_volume(val)))
    sl_vol.set(min(1.0, SFX.ui_vol / 0.01))
    sl_vol.pack(side="right", fill="x", expand=True)

    mvrow = ctk.CTkFrame(c2, fg_color="transparent")
    mvrow.pack(fill="x", padx=28, pady=4)
    lbl_mv = ctk.CTkLabel(mvrow, text=f"Música: {int(round((SFX.music_vol/0.20)*100))}%", font=ctk.CTkFont(size=12, weight="bold"), width=125, anchor="w")
    lbl_mv.pack(side="left")
    sl_mvol = ctk.CTkSlider(mvrow, from_=0, to=1, progress_color=P["purp_l"], button_color="#FFFFFF", command=lambda val: (lbl_mv.configure(text=f"Música: {int(round(val*100))}%"), SFX.set_music_volume(val)))
    sl_mvol.set(min(1.0, SFX.music_vol / 0.20))
    sl_mvol.pack(side="right", fill="x", expand=True)

    srow = ctk.CTkFrame(c2, fg_color="transparent")
    srow.pack(pady=6)
    ctk.CTkLabel(srow, text="Sonido teclas: ", text_color=P["mut"], font=ctk.CTkFont(size=12)).pack(side="left")
    ui_menu = ModernDropdown(srow, values=UI_THEMES, width=265, height=38, corner_radius=19, fg_color=P["elev"], button_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda v: (setattr(SFX, "ui_theme", v), SFX.play_ui("clk")))
    ui_menu.set(SFX.ui_theme)
    ui_menu.pack(side="left")

    mrow = ctk.CTkFrame(c2, fg_color="transparent")
    mrow.pack(pady=6)
    ctk.CTkLabel(mrow, text="Música: ", text_color=P["mut"], font=ctk.CTkFont(size=12)).pack(side="left")
    mus_menu = ModernDropdown(mrow, values=MUSIC_TRACKS, width=295, height=38, corner_radius=19, fg_color=P["elev"], button_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda v: SFX.toggle_music(v))
    mus_menu.set(SFX.music_track)
    mus_menu.pack(side="left")

    brow = ctk.CTkFrame(c2, fg_color="transparent")
    brow.pack(pady=(10, 14))
    ctk.CTkButton(brow, text="DIRECTORIO DATOS", width=180, height=38, corner_radius=19, fg_color=P["elev"], hover_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: os.startfile(DATA_DIR)).pack(side="left", padx=6)
    ctk.CTkButton(brow, text="RESETEAR TODO", width=170, height=38, corner_radius=19, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: (save_servers([]), setattr(app, "servers", []), messagebox.showinfo(APP_NAME, "Configuración reiniciada."))).pack(side="left", padx=6)

    foot_btns = ctk.CTkFrame(app.body, fg_color="transparent")
    foot_btns.pack(pady=12)
    def save_all_settings():
        save_app_cfg({
            "lang": lang_menu.get(),
            "anim": bool(sw_anim.get()),
            "ui_vol": SFX.ui_vol,
            "music_vol": SFX.music_vol,
            "ui_theme": SFX.ui_theme,
            "music_track": SFX.music_track
        })
        SFX.play_ui("clk")
        messagebox.showinfo(APP_NAME, "¡Cambios guardados correctamente!")
    ctk.CTkButton(foot_btns, text="  ✓   GUARDAR CAMBIOS", width=210, height=42, corner_radius=21, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=save_all_settings).pack(side="left", padx=8)
    ctk.CTkButton(foot_btns, text="  ‹   ATRÁS", width=170, height=42, corner_radius=21, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=app.show_home).pack(side="left", padx=8)
