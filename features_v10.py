import os, shutil
from tkinter import filedialog
import customtkinter as ctk
from core import APP_NAME, DATA_DIR, save_servers
from modern_ui import ModernDropdown, messagebox

P = {"bg": "#141322", "card": "#1F1D32", "elev": "#28263E", "bdr": "#3A365C", "red": "#9F0712", "red_l": "#DC2626", "purp": "#6E11B0", "purp_l": "#9333EA", "txt": "#F8FAFC", "mut": "#9CA3AF"}

def read_prop(srv_path, key, default=""):
    fp = os.path.join(srv_path, "server.properties")
    if not os.path.isfile(fp): return default
    with open(fp, "r", encoding="utf-8", errors="ignore") as f:
        for l in f:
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
    with open(fp, "w", encoding="utf-8") as f: f.writelines(lines)

class ConfigFilesDialog(ctk.CTkToplevel):
    def __init__(self, master, srv):
        super().__init__(master); self.srv = srv
        self.overrideredirect(True)
        chroma = "#FF00FF"
        self.configure(fg_color=chroma)
        try: self.wm_attributes("-transparentcolor", chroma)
        except Exception: pass
        w, h = 760, 520
        self.geometry(f"{w}x{h}+{(self.winfo_screenwidth()-w)//2}+{(self.winfo_screenheight()-h)//2}")
        self.attributes("-topmost", True); self.grab_set()
        card = ctk.CTkFrame(self, fg_color="#1E1C2E", bg_color=chroma, corner_radius=26, border_width=2, border_color="#9333EA")
        card.pack(fill="both", expand=True, padx=4, pady=4)
        cands = ["server.properties", "arclight.conf", "bukkit.yml", "spigot.yml", "paper-global.yml"]
        avail = [f for f in cands if os.path.isfile(os.path.join(srv["path"], f))] or ["server.properties"]
        top = ctk.CTkFrame(card, fg_color="transparent"); top.pack(fill="x", padx=20, pady=(14, 8))
        self.sel = ModernDropdown(top, values=avail, width=220, height=34, corner_radius=17, fg_color=P["card"], button_color=P["purp"], command=self.load_f)
        self.sel.pack(side="left")
        ctk.CTkButton(top, text="✕", width=30, height=30, corner_radius=15, fg_color="#28263E", hover_color="#DC2626", font=ctk.CTkFont(size=12, weight="bold"), command=self.destroy).pack(side="right", padx=(6, 0))
        ctk.CTkButton(top, text="GUARDAR ARCHIVO", width=160, height=34, corner_radius=17, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=self.save_f).pack(side="right")
        self.txt = ctk.CTkTextbox(card, fg_color="#11101B", text_color="#E2E8F0", corner_radius=16, border_width=1, border_color=P["bdr"], font=ctk.CTkFont(family="Consolas", size=12))
        self.txt.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self.load_f(avail[0])

    def load_f(self, fname):
        fp = os.path.join(self.srv["path"], fname)
        self.txt.delete("1.0", "end")
        if os.path.isfile(fp):
            with open(fp, "r", encoding="utf-8", errors="ignore") as f: self.txt.insert("1.0", f.read())

    def save_f(self):
        fp = os.path.join(self.srv["path"], self.sel.get())
        with open(fp, "w", encoding="utf-8") as f: f.write(self.txt.get("1.0", "end"))
        messagebox.showinfo(APP_NAME, f"{self.sel.get()} guardado.")

class WorldManagerDialog(ctk.CTkToplevel):
    def __init__(self, master, srv):
        super().__init__(master); self.srv = srv
        self.overrideredirect(True)
        chroma = "#FF00FF"
        self.configure(fg_color=chroma)
        try: self.wm_attributes("-transparentcolor", chroma)
        except Exception: pass
        w, h = 480, 300
        self.geometry(f"{w}x{h}+{(self.winfo_screenwidth()-w)//2}+{(self.winfo_screenheight()-h)//2}")
        self.attributes("-topmost", True); self.grab_set()
        card = ctk.CTkFrame(self, fg_color="#1E1C2E", bg_color=chroma, corner_radius=26, border_width=2, border_color="#9333EA")
        card.pack(fill="both", expand=True, padx=4, pady=4)
        hdr = ctk.CTkFrame(card, fg_color="transparent"); hdr.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(hdr, text="Gestión del mundo ('world')", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        ctk.CTkButton(hdr, text="✕", width=30, height=30, corner_radius=15, fg_color="#28263E", hover_color="#DC2626", font=ctk.CTkFont(size=12, weight="bold"), command=self.destroy).pack(side="right")
        ctk.CTkLabel(card, text="Importa un mapa existente o regenera un mundo limpio:", text_color=P["mut"]).pack(pady=4)
        ctk.CTkButton(card, text="IMPORTAR CARPETA DE MUNDO", width=260, height=38, corner_radius=19, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=self.imp_world).pack(pady=8)
        ctk.CTkButton(card, text="ABRIR CARPETA WORLD", width=260, height=36, corner_radius=18, fg_color=P["card"], command=lambda: (os.makedirs(os.path.join(srv["path"],"world"), exist_ok=True), os.startfile(os.path.join(srv["path"],"world")))).pack(pady=4)
        ctk.CTkButton(card, text="REGENERAR MUNDO (BORRAR WORLD)", width=260, height=36, corner_radius=18, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(weight="bold"), command=self.del_world).pack(pady=(8, 16))

    def imp_world(self):
        src = filedialog.askdirectory(title="Selecciona la carpeta del mundo (con level.dat)")
        if not src: return
        dst = os.path.join(self.srv["path"], "world")
        if os.path.isdir(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst)
        messagebox.showinfo(APP_NAME, "Mundo importado correctamente."); self.destroy()

    def del_world(self):
        dst = os.path.join(self.srv["path"], "world")
        if os.path.isdir(dst) and messagebox.askyesno(APP_NAME, "¿Eliminar carpeta 'world' para generar un mundo nuevo al iniciar?"):
            shutil.rmtree(dst); messagebox.showinfo(APP_NAME, "Mundo eliminado. Se creará uno nuevo al iniciar."); self.destroy()
def render_global_settings(app):
    from audio_fx import SFX, UI_THEMES, MUSIC_TRACKS, load_app_cfg, save_app_cfg
    app.dock_wrap.place(in_=app.footer, relx=0.5, rely=0.5, anchor="center")
    app.clear_body()
    app.banner.configure(text="Configuración", fg_color=P["purp"])
    app.lbl_crumb.configure(text="  Inicio  ›  Configuración")

    ctk.CTkLabel(app.body, text="Modificar la configuración de IgnisClover", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(14, 10))
    grid = ctk.CTkFrame(app.body, fg_color="transparent")
    grid.pack(fill="both", expand=True, padx=24, pady=6)
    grid.grid_columnconfigure((0, 1), weight=1)
    grid.grid_rowconfigure(0, weight=1)

    cfg = load_app_cfg()

    c1 = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
    c1.grid(row=0, column=0, padx=8, pady=6, sticky="nsew")
    ctk.CTkLabel(c1, text="general e idioma", text_color=P["mut"], font=ctk.CTkFont(size=12, slant="italic")).pack(pady=(14, 8))

    langs = ["Español (ES)", "English (EN)", "Français (FR)", "Italiano (IT)", "Deutsch (DE)", "Português (PT)"]
    cur_lang = cfg.get("lang", getattr(app, "lang", "Español (ES)"))
    lang_menu = ModernDropdown(c1, values=langs, width=380, height=42, corner_radius=21, fg_color=P["elev"], button_color=P["purp"], button_hover_color=P["purp_l"], font=ctk.CTkFont(size=13, weight="bold"), command=lambda v: setattr(app, "lang", v))
    lang_menu.set(cur_lang if cur_lang in langs else langs[0])
    lang_menu.pack(pady=8)

    ctk.CTkButton(c1, text="VER HISTORIAL DE VERSIONES", width=380, height=40, corner_radius=20, fg_color=P["elev"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: messagebox.showinfo(APP_NAME, "IgnisClover v12.0.0\n- Consola con ANSI real, prefijos coloreados y enlaces clicables\n- Buscador dual Modrinth + CurseForge para Datapacks y Editor de Scripts (.sk)\n- Gestor de Backups con Restaurar y Eliminar\n- 10 Núcleos oficiales (1.8 a 1.21.11+) + Snapshots\n- Túneles playit.gg y Audio Mechvibes")).pack(pady=8)

    sw_anim = ctk.CTkSwitch(c1, text="activar animación de entrada", progress_color=P["purp_l"], font=ctk.CTkFont(size=12))
    if cfg.get("anim", True): sw_anim.select()
    sw_anim.pack(pady=(10, 14))

    c2 = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
    c2.grid(row=0, column=1, padx=8, pady=6, sticky="nsew")
    ctk.CTkLabel(c2, text="volumen, efectos UI y música relajante", text_color=P["mut"], font=ctk.CTkFont(size=12, slant="italic")).pack(pady=(14, 8))

    vrow = ctk.CTkFrame(c2, fg_color="transparent"); vrow.pack(fill="x", padx=28, pady=4)
    lbl_v = ctk.CTkLabel(vrow, text=f"Sonidos: {int(round((SFX.ui_vol/0.01)*100))}%", font=ctk.CTkFont(size=12, weight="bold"), width=125, anchor="w"); lbl_v.pack(side="left")
    sl_vol = ctk.CTkSlider(vrow, from_=0, to=1, progress_color=P["purp_l"], button_color="#FFFFFF", command=lambda val: (lbl_v.configure(text=f"Sonidos: {int(round(val*100))}%"), SFX.set_ui_volume(val)))
    sl_vol.set(min(1.0, SFX.ui_vol / 0.01)); sl_vol.pack(side="right", fill="x", expand=True)

    mvrow = ctk.CTkFrame(c2, fg_color="transparent"); mvrow.pack(fill="x", padx=28, pady=4)
    lbl_mv = ctk.CTkLabel(mvrow, text=f"Música: {int(round((SFX.music_vol/0.20)*100))}%", font=ctk.CTkFont(size=12, weight="bold"), width=125, anchor="w"); lbl_mv.pack(side="left")
    sl_mvol = ctk.CTkSlider(mvrow, from_=0, to=1, progress_color=P["purp_l"], button_color="#FFFFFF", command=lambda val: (lbl_mv.configure(text=f"Música: {int(round(val*100))}%"), SFX.set_music_volume(val)))
    sl_mvol.set(min(1.0, SFX.music_vol / 0.20)); sl_mvol.pack(side="right", fill="x", expand=True)

    srow = ctk.CTkFrame(c2, fg_color="transparent"); srow.pack(pady=6)
    ctk.CTkLabel(srow, text="Sonido teclas: ", text_color=P["mut"], font=ctk.CTkFont(size=12)).pack(side="left")
    ui_menu = ModernDropdown(srow, values=UI_THEMES, width=265, height=38, corner_radius=19, fg_color=P["elev"], button_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda v: (setattr(SFX, "ui_theme", v), SFX.play_ui("clk")))
    ui_menu.set(SFX.ui_theme); ui_menu.pack(side="left")

    mrow = ctk.CTkFrame(c2, fg_color="transparent"); mrow.pack(pady=6)
    ctk.CTkLabel(mrow, text="Música: ", text_color=P["mut"], font=ctk.CTkFont(size=12)).pack(side="left")
    mus_menu = ModernDropdown(mrow, values=MUSIC_TRACKS, width=295, height=38, corner_radius=19, fg_color=P["elev"], button_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda v: SFX.toggle_music(v))
    mus_menu.set(SFX.music_track); mus_menu.pack(side="left")

    brow = ctk.CTkFrame(c2, fg_color="transparent"); brow.pack(pady=(10, 14))
    ctk.CTkButton(brow, text="DIRECTORIO DATOS", width=180, height=38, corner_radius=19, fg_color=P["elev"], hover_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: os.startfile(DATA_DIR)).pack(side="left", padx=6)
    ctk.CTkButton(brow, text="RESETEAR TODO", width=170, height=38, corner_radius=19, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: (save_servers([]), setattr(app, "servers", []), messagebox.showinfo(APP_NAME, "Configuración reiniciada."))).pack(side="left", padx=6)

    foot_btns = ctk.CTkFrame(app.body, fg_color="transparent"); foot_btns.pack(pady=12)
    def save_all_settings():
        save_app_cfg({"lang": lang_menu.get(), "anim": bool(sw_anim.get()), "ui_vol": SFX.ui_vol, "music_vol": SFX.music_vol, "ui_theme": SFX.ui_theme, "music_track": SFX.music_track})
        SFX.play_ui("clk"); messagebox.showinfo(APP_NAME, "¡Cambios guardados correctamente!")
    ctk.CTkButton(foot_btns, text="✓   GUARDAR CAMBIOS", width=210, height=42, corner_radius=21, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=save_all_settings).pack(side="left", padx=8)
    ctk.CTkButton(foot_btns, text="‹   ATRÁS", width=170, height=42, corner_radius=21, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=app.show_home).pack(side="left", padx=8)
