from modern_ui import ModernDropdown
import os, time, shutil, zipfile, threading, requests
from tkinter import filedialog
from modern_ui import messagebox
import customtkinter as ctk
from core_app import APP_NAME, DATA_DIR, LANGS, save_cfg, install_core

P = {"bg": "#171624", "card": "#212033", "elev": "#2B2942", "bdr": "#383654", "red": "#9F0712", "red_l": "#DC2626", "purp": "#6E11B0", "purp_l": "#9333EA", "txt": "#F8FAFC", "mut": "#9CA3AF"}

def open_global_search(app):
    t = LANGS.get(app.cfg["lang"], LANGS["Español (ES)"])
    win = ctk.CTkToplevel(app); win.title("Buscar"); win.geometry("560x420"); win.configure(fg_color="#11101B"); win.grab_set()
    ctk.CTkLabel(win, text=t["search"], font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(22, 12))
    q = ctk.CTkEntry(win, placeholder_text="...", width=460, height=42, corner_radius=21, fg_color=P["card"], border_width=2, border_color=P["purp_l"])
    q.pack(pady=(0, 12)); q.focus()
    res = ctk.CTkScrollableFrame(win, fg_color="transparent"); res.pack(fill="both", expand=True, padx=36, pady=(0, 14))
    def refresh(*_):
        for w in res.winfo_children(): w.destroy()
        term = q.get().strip().lower()
        acts = [("Inicio", "Pantalla principal", lambda: (win.destroy(), app.show_home())),
                (t["create"], "Instantaneo, Modpack, Importar o Custom", lambda: (win.destroy(), open_create_hub(app))),
                (t["settings"], "Idioma, Java Runtime y ajustes", lambda: (win.destroy(), open_global_settings(app)))]
        for s in app.cfg["servers"]: acts.append((f"{s['name']}", f"{s['type']} {s.get('mc_version','1.20.1')}", lambda x=s: (win.destroy(), app.open_srv(x))))
        if app.srv:
            for lbl, k in [("Consola", "console"), ("Backups", "backups"), ("Control de acceso", "acl"), ("Mods", "addons"), ("Plugins", "plugins"), ("Scripts", "scripts"), ("Configuracion", "settings")]:
                acts.append((lbl, app.srv["name"], lambda key=k: (win.destroy(), app.nav(key))))
        for title, sub, fn in [a for a in acts if term in a[0].lower() or term in a[1].lower()][:8]:
            ctk.CTkButton(res, text=f"{title}  •  {sub}", height=42, corner_radius=18, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=fn).pack(fill="x", pady=4)
    q.bind("<KeyRelease>", refresh); refresh()

def open_language_view(app):
    app.dock_wrap.pack_forget(); app.clear_body()
    t = LANGS.get(app.cfg["lang"], LANGS["Español (ES)"])
    app.banner.configure(text=t["lang"], fg_color=P["purp"]); app.lbl_crumb.configure(text=f"  Inicio  ›  {t['lang']}")
    grid = ctk.CTkFrame(app.body, fg_color="transparent"); grid.pack(pady=36)
    for i, lg in enumerate(LANGS.keys()):
        act = (lg == app.cfg["lang"])
        ctk.CTkButton(grid, text=f"✓   {lg}" if act else f"→   {lg}", width=250, height=40, corner_radius=20, fg_color=P["purp"] if act else P["card"], hover_color=P["purp_l"], border_width=1, border_color=P["purp_l"] if act else P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda x=lg: (app.cfg.update({"lang": x}), save_cfg(app.cfg), open_language_view(app))).grid(row=i//2, column=i%2, padx=14, pady=6)
    ctk.CTkButton(app.body, text=f"  {t['back']}", image=app.ico["back"], compound="left", width=150, height=38, corner_radius=19, fg_color=P["card"], command=lambda: open_global_settings(app)).pack(pady=16)

def open_global_settings(app):
    app.dock_wrap.pack_forget(); app.clear_body()
    t = LANGS.get(app.cfg["lang"], LANGS["Español (ES)"])
    app.banner.configure(text=t["settings"], fg_color=P["purp"]); app.lbl_crumb.configure(text=f"  Inicio  ›  {t['settings']}")
    grid = ctk.CTkFrame(app.body, fg_color="transparent"); grid.pack(fill="both", expand=True, padx=70, pady=24); grid.grid_columnconfigure((0, 1), weight=1)
    c1 = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"]); c1.grid(row=0, column=0, padx=12, sticky="nsew")
    ctk.CTkButton(c1, text=app.cfg["lang"].upper(), width=260, height=38, corner_radius=19, fg_color=P["elev"], hover_color=P["purp"], font=ctk.CTkFont(weight="bold"), command=lambda: open_language_view(app)).pack(pady=(20, 6))
    ctk.CTkButton(c1, text="VER HISTORIAL DE CAMBIOS", width=260, height=38, corner_radius=19, fg_color=P["elev"], command=lambda: messagebox.showinfo(APP_NAME, "IgnisClover v11.0\n- Creacion 4-en-1\n- Buscador Ctrl+K\n- Modrinth + CurseForge")).pack(pady=6)
    sw = ctk.CTkSwitch(c1, text="presencia de discord", progress_color=P["purp_l"]); (sw.select() if app.cfg.get("discord_rpc") else None); sw.pack(pady=(8, 20))
    c2 = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"]); c2.grid(row=0, column=1, padx=12, sticky="nsew")
    jrow = ctk.CTkFrame(c2, fg_color="transparent"); jrow.pack(pady=(20, 6))
    ctk.CTkLabel(jrow, text="java runtime  ", text_color=P["mut"]).pack(side="left")
    jm = ModernDropdown(jrow, values=["ORACLE", "GRAALVM", "TEMURIN", "ZULU", "CORRETTO"], width=150, height=34, corner_radius=17, fg_color=P["elev"], button_color=P["purp"], command=lambda v: (app.cfg.update({"java_brand": v}), save_cfg(app.cfg)))
    jm.set(app.cfg.get("java_brand", "ORACLE")); jm.pack(side="left")
    ctk.CTkButton(c2, text="ABRIR DIRECTORIO DE DATOS", width=260, height=38, corner_radius=19, fg_color=P["elev"], command=lambda: os.startfile(DATA_DIR)).pack(pady=6)
    ctk.CTkButton(c2, text="RESETEAR LA CONFIGURACION", width=260, height=38, corner_radius=19, fg_color=P["red"], font=ctk.CTkFont(weight="bold"), command=lambda: (app.cfg.update({"servers": []}), save_cfg(app.cfg), messagebox.showinfo(APP_NAME, "Reiniciado."))).pack(pady=(6, 20))
    ctk.CTkButton(app.body, text=f"  {t['back']}", image=app.ico["back"], compound="left", width=150, height=38, corner_radius=19, fg_color=P["card"], command=app.show_home).pack(pady=14)
def open_create_hub(app):
    app.dock_wrap.pack_forget(); app.clear_body()
    t = LANGS.get(app.cfg["lang"], LANGS["Español (ES)"])
    app.banner.configure(text=t["create"], fg_color=P["purp"]); app.lbl_crumb.configure(text=f"  Inicio  ›  {t['create']}")
    box = ctk.CTkFrame(app.body, fg_color="transparent"); box.place(relx=0.5, rely=0.48, anchor="center")
    ctk.CTkLabel(box, text="¿Qué tipo de servidor quieres crear?", font=ctk.CTkFont(size=17, weight="bold")).pack(pady=(0, 20))
    grid = ctk.CTkFrame(box, fg_color="transparent"); grid.pack()
    tiles = [(t["instant"], "bolt", lambda: open_instant_view(app)), (t["modpack"], "addons", lambda: open_modpack_view(app)),
             (t["import"], "import", app.import_srv), (t["custom"], "settings", app.show_create_custom)]
    for i, (lbl, ic, cmd) in enumerate(tiles):
        ctk.CTkButton(grid, text=f"\n{lbl}", image=app.ico_big[ic], compound="top", width=145, height=115, corner_radius=20, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=cmd).grid(row=i//2, column=i%2, padx=16, pady=12)
    ctk.CTkButton(box, text=f"  {t['back']}", image=app.ico["back"], compound="left", width=140, height=36, corner_radius=18, fg_color=P["card"], command=app.show_home).pack(pady=(18, 0))

def open_instant_view(app):
    app.clear_body(); t = LANGS.get(app.cfg["lang"], LANGS["Español (ES)"])
    app.banner.configure(text=t["instant"].capitalize(), fg_color=P["purp"]); app.lbl_crumb.configure(text=f"  Inicio  ›  Crear  ›  {t['instant']}")
    box = ctk.CTkFrame(app.body, fg_color="transparent"); box.place(relx=0.5, rely=0.48, anchor="center")
    ctk.CTkLabel(box, text="Selecciona una plantilla para utilizarla", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 14))
    st = ctk.CTkLabel(box, text="", text_color="#C084FC"); st.pack(pady=(0, 8))
    grid = ctk.CTkFrame(box, fg_color="transparent"); grid.pack()
    tpls = [("Beds Rock\nSupports Bedrock & Java  •  Paper 1.20.4", "beds-rock", "Paper", "1.20.4"),
            ("Architect's Paradise\nOptimized creative  •  Purpur 1.20.4", "architects", "Purpur", "1.20.4"),
            ("Optimally Optimized\nGreat for slower PCs  •  Fabric 1.20.4", "optimized", "Fabric", "1.20.4"),
            ("Stock Vanilla\nDefault Minecraft  •  Vanilla 1.20.4", "stock-vanilla", "Vanilla", "1.20.4")]
    def build_tpl(nm, core, ver):
        dst = os.path.join(DATA_DIR, "servers", f"{nm}-{int(time.time())%1000}")
        st.configure(text=f"Instalando {nm} ({core} {ver})...")
        def wk():
            try:
                install_core(core, ver, dst)
                j17 = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "java", "oracle-java17", "bin", "java.exe")
                ns = {"id": str(int(time.time()*1000)), "name": os.path.basename(dst), "path": dst, "type": core, "mc_version": ver, "jar": "server.jar", "java": j17 if os.path.isfile(j17) else "java", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
                app.cfg["servers"].append(ns); save_cfg(app.cfg); app.after(0, lambda: app.open_srv(ns))
            except Exception as e: app.after(0, lambda: st.configure(text=f"Error: {e}", text_color="#F87171"))
        threading.Thread(target=wk, daemon=True).start()
    for i, (txt, nm, core, ver) in enumerate(tpls):
        ctk.CTkButton(grid, text=txt, width=320, height=64, corner_radius=22, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda n=nm, c=core, v=ver: build_tpl(n, c, v)).grid(row=i//2, column=i%2, padx=12, pady=8)
    ctk.CTkButton(box, text=f"  {t['back']}", image=app.ico["back"], compound="left", width=140, height=36, corner_radius=18, fg_color=P["card"], command=lambda: open_create_hub(app)).pack(pady=(16, 0))

def open_modpack_view(app):
    app.clear_body(); t = LANGS.get(app.cfg["lang"], LANGS["Español (ES)"])
    app.banner.configure(text="Instalar Modpack (Modrinth)", fg_color=P["red"]); app.lbl_crumb.configure(text="  Inicio  ›  Crear  ›  Modpack")
    srow = ctk.CTkFrame(app.body, fg_color="transparent"); srow.pack(fill="x", padx=60, pady=(16, 8))
    q = ctk.CTkEntry(srow, placeholder_text="Buscar modpack en Modrinth (Cobblemon, Better MC, Create)...", height=38, corner_radius=19, fg_color=P["card"]); q.pack(side="left", fill="x", expand=True, padx=(0, 8))
    st = ctk.CTkLabel(app.body, text="", text_color=P["mut"]); st.pack()
    grid = ctk.CTkScrollableFrame(app.body, fg_color="transparent"); grid.pack(fill="both", expand=True, padx=60, pady=6)
    def search_mp(*_):
        for w in grid.winfo_children(): w.destroy()
        st.configure(text="Buscando modpacks...")
        def wk():
            try:
                hits = requests.get("https://modrinth.com", params={"query": q.get().strip(), "facets": '[["project_type:modpack"]]', "limit": 8}, headers={"User-Agent": "IgnisClover/11.0"}, timeout=10).json().get("hits", [])
                def ui():
                    st.configure(text=f"{len(hits)} modpacks")
                    for h in hits:
                        r = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=18); r.pack(fill="x", pady=4)
                        ctk.CTkLabel(r, text=f"  {h['title']}  •  {(h.get('description') or '')[:50]}", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=14, pady=10)
                        ctk.CTkButton(r, text="INSTALAR", width=110, height=30, corner_radius=15, fg_color=P["purp"], command=lambda slug=h["slug"], title=h["title"]: install_mp(slug, title)).pack(side="right", padx=12)
                app.after(0, ui)
            except Exception as e: app.after(0, lambda: st.configure(text=f"Error: {e}"))
        threading.Thread(target=wk, daemon=True).start()
    def install_mp(slug, title):
        st.configure(text=f"Descargando '{title}'...")
        def wk():
            try:
                v0 = requests.get(f"https://modrinth.com{slug}/version", headers={"User-Agent": "IgnisClover/11.0"}, timeout=10).json()[0]
                mc_v = v0["game_versions"][0]; dst = os.path.join(DATA_DIR, "servers", slug)
                install_core("Arclight" if "forge" in v0.get("loaders", []) else "Paper", mc_v, dst)
                mr = os.path.join(dst, "pack.mrpack")
                with open(mr, "wb") as f: f.write(requests.get(v0["files"][0]["url"], timeout=30).content)
                with zipfile.ZipFile(mr, "r") as zf:
                    for m in zf.namelist():
                        if m.startswith("overrides/"): zf.extract(m, dst)
                j17 = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "java", "oracle-java17", "bin", "java.exe")
                ns = {"id": str(int(time.time()*1000)), "name": title[:22], "path": dst, "type": "Arclight", "mc_version": mc_v, "jar": "server.jar", "java": j17 if os.path.isfile(j17) else "java", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
                app.cfg["servers"].append(ns); save_cfg(app.cfg); app.after(0, lambda: app.open_srv(ns))
            except Exception as e: app.after(0, lambda: st.configure(text=f"Error: {e}"))
        threading.Thread(target=wk, daemon=True).start()
    ctk.CTkButton(srow, text="BUSCAR", width=110, height=38, corner_radius=19, fg_color=P["red"], command=search_mp).pack(side="right")
    q.bind("<Return>", search_mp); search_mp()
    ctk.CTkButton(app.body, text=f"  {t['back']}", image=app.ico["back"], compound="left", width=140, height=36, corner_radius=18, fg_color=P["card"], command=lambda: open_create_hub(app)).pack(pady=8)
