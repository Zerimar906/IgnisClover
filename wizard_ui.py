import os, sys, json, time, threading, requests, zipfile
import customtkinter as ctk
from tkinter import filedialog
from PIL import Image
from core import DATA_DIR, save_servers, install_core, get_core_versions, fetch_icon_file, required_java_for_mc, ensure_java

_BASE = getattr(sys, "_MEIPASS", os.path.abspath("."))
def _asset(p): return os.path.join(_BASE, p)

P = {"bg": "#141322", "card": "#1F1D32", "elev": "#28263E", "bdr": "#3A365C", "red": "#9F0712", "purp": "#6E11B0", "purp_l": "#9333EA", "mut": "#9CA3AF"}

def _frameless_modal(app, w, h, border="#9333EA"):
    win = ctk.CTkToplevel(app)
    win.overrideredirect(True)
    chroma = "#FF00FF"
    win.configure(fg_color=chroma)
    try: win.wm_attributes("-transparentcolor", chroma)
    except Exception: pass
    win.geometry(f"{w}x{h}+{(win.winfo_screenwidth()-w)//2}+{(win.winfo_screenheight()-h)//2}")
    win.attributes("-topmost", True)
    win.grab_set()
    card = ctk.CTkFrame(win, fg_color="#1E1C2E", bg_color=chroma, corner_radius=26, border_width=2, border_color=border)
    card.pack(fill="both", expand=True, padx=4, pady=4)
    return win, card

def launch_install_modal(app, name, core, ver, dst, on_error):
    win, card = _frameless_modal(app, 460, 215)
    win.protocol("WM_DELETE_WINDOW", lambda: None)
    ctk.CTkLabel(card, text=f"Creando '{name}'", font=ctk.CTkFont(size=16, weight="bold"), text_color="#F8FAFC").pack(pady=(22, 4))
    ctk.CTkLabel(card, text=f"Núcleo: {core}   •   Versión: {ver}", font=ctk.CTkFont(size=12), text_color="#C084FC").pack(pady=(0, 14))
    bar = ctk.CTkProgressBar(card, width=370, height=14, corner_radius=7, fg_color="#28263E", progress_color="#9333EA")
    bar.set(0.05); bar.pack(pady=6)
    lbl_pct = ctk.CTkLabel(card, text="5%    Preparando...", font=ctk.CTkFont(size=11, weight="bold"), text_color="#9CA3AF")
    lbl_pct.pack(pady=(6, 12))
    def on_prog(pct, msg):
        app.after(0, lambda p=pct, m=msg: (bar.set(p), lbl_pct.configure(text=f"{int(p*100)}%    {m}")) if win.winfo_exists() else None)
    def wk():
        try:
            j_maj = required_java_for_mc(ver)
            j_bin = ensure_java(j_maj, on_progress=lambda p, m: on_prog(p * 0.45, m))
            install_core(core, ver, dst, on_progress=lambda p, m: on_prog(0.45 + p * 0.55, m))
            ns = {"id": str(int(time.time()*1000)), "name": os.path.basename(dst), "path": dst, "type": core, "mc_version": ver, "jar": "server.jar", "java": j_bin, "java_label": f"JAVA {j_maj}", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
            app.servers.append(ns); save_servers(app.servers)
            app.after(0, lambda: (win.destroy() if win.winfo_exists() else None, app.open_srv(ns)))
        except Exception as e:
            err = str(e); app.after(0, lambda: (win.destroy() if win.winfo_exists() else None, on_error(err)))
    threading.Thread(target=wk, daemon=True).start()
def run_wizard_home(app):
    app.dock_wrap.place_forget(); app.clear_body()
    app.banner.configure(text="Crear un nuevo servidor", fg_color=P["purp"]); app.lbl_crumb.configure(text="  Inicio  ›  Crear un nuevo servidor")
    box = ctk.CTkFrame(app.body, fg_color="transparent"); box.place(relx=0.5, rely=0.48, anchor="center")
    ctk.CTkLabel(box, text="¿Qué tipo de servidor quieres crear?", font=ctk.CTkFont(size=17, weight="bold")).pack(pady=(0, 8))
    ctk.CTkFrame(box, height=1, width=320, fg_color=P["bdr"]).pack(pady=(0, 22))
    grid = ctk.CTkFrame(box, fg_color="transparent"); grid.pack()
    modes = [("instantaneo", "bolt", lambda: run_wizard_instant(app)), ("modpack", "addons", lambda: run_wizard_modpack(app)),
             ("importar", "import", app.import_srv), ("personalizado", "settings", lambda: run_wizard_cores(app))]
    for i, (lbl, ic, cmd) in enumerate(modes):
        ctk.CTkButton(grid, text=f"\n{lbl}", image=ctk.CTkImage(Image.open(_asset(f"assets/{ic}.png")), size=(28,28)), compound="top", width=135, height=118, corner_radius=20, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=cmd).grid(row=i//2, column=i%2, padx=16, pady=12)
    ctk.CTkButton(box, text="  ATRÁS", image=app.ico["back"], compound="left", width=145, height=38, corner_radius=19, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=11, weight="bold"), command=app.show_home).pack(pady=(22, 0))

def run_wizard_modpack(app):
    app.clear_body(); app.banner.configure(text="Instalar Modpack (Modrinth + Local .mrpack/.zip)", fg_color=P["red"]); app.lbl_crumb.configure(text="  Inicio  ›  Crear  ›  Modpack")
    top = ctk.CTkFrame(app.body, fg_color="transparent"); top.pack(fill="x", padx=20, pady=(16, 6))
    q = ctk.CTkEntry(top, placeholder_text="Buscar modpack en Modrinth (ej: Cobblemon, Better MC, Create)...", height=38, corner_radius=19, fg_color=P["card"], border_width=1, border_color=P["bdr"])
    q.pack(side="left", fill="x", expand=True, padx=(0, 8))
    st = ctk.CTkLabel(app.body, text="", text_color="#C084FC", font=ctk.CTkFont(size=11)); st.pack(pady=(0, 4))
    grid = ctk.CTkScrollableFrame(app.body, fg_color="transparent"); grid.pack(fill="both", expand=True, padx=20, pady=4)

    def install_mrpack_file(mr_path, title):
        slug = "".join(c if c.isalnum() or c in "-_" else "-" for c in title.lower()).strip("-")[:24] or f"modpack-{int(time.time())%1000}"
        dst = os.path.join(DATA_DIR, "servers", slug); os.makedirs(dst, exist_ok=True)
        win, card = _frameless_modal(app, 460, 215)
        ctk.CTkLabel(card, text=f"Instalando '{title[:28]}'", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(22, 4))
        lbl_s = ctk.CTkLabel(card, text="Leyendo manifiesto...", text_color="#C084FC", font=ctk.CTkFont(size=11)); lbl_s.pack(pady=(0, 14))
        bar = ctk.CTkProgressBar(card, width=370, height=14, corner_radius=7, fg_color="#28263E", progress_color="#9333EA"); bar.set(0.1); bar.pack(pady=6)
        def prog(pv, msg): app.after(0, lambda p=pv, m=msg: (bar.set(p), lbl_s.configure(text=f"{int(p*100)}%  •  {m}")) if win.winfo_exists() else None)
        def wk():
            try:
                mc_ver, core = "1.20.1", "Arclight"
                with zipfile.ZipFile(mr_path, "r") as zf:
                    names = zf.namelist()
                    if "modrinth.index.json" in names:
                        idx = json.loads(zf.read("modrinth.index.json").decode("utf-8"))
                        deps = idx.get("dependencies", {}); mc_ver = deps.get("minecraft", "1.20.1")
                        core = "Fabric" if "fabric-loader" in deps else ("NeoForge" if "neoforge" in deps else "Arclight")
                        prog(0.25, f"Instalando núcleo {core} {mc_ver}..."); install_core(core, mc_ver, dst)
                        files = idx.get("files", [])
                        for i, fobj in enumerate(files):
                            rel = fobj.get("path", "")
                            if not rel or rel.startswith("resourcepacks/"): continue
                            dl_urls = fobj.get("downloads", [])
                            if dl_urls:
                                out_f = os.path.join(dst, rel); os.makedirs(os.path.dirname(out_f), exist_ok=True)
                                prog(0.30 + 0.55 * ((i + 1) / max(1, len(files))), f"Mod {i+1}/{len(files)}: {os.path.basename(rel)[:26]}")
                                r = requests.get(dl_urls[0], headers={"User-Agent": "IgnisClover/12.0"}, timeout=30)
                                if r.status_code == 200:
                                    with open(out_f, "wb") as f: f.write(r.content)
                    else: install_core(core, mc_ver, dst)
                    prog(0.90, "Extrayendo overrides...")
                    for m in names:
                        if m.startswith(("overrides/", "server-overrides/")) and not m.endswith("/"):
                            rel = m.split("/", 1)[1]; out_f = os.path.join(dst, rel); os.makedirs(os.path.dirname(out_f), exist_ok=True)
                            with open(out_f, "wb") as f: f.write(zf.read(m))
                ns = {"id": str(int(time.time()*1000)), "name": slug, "path": dst, "type": core, "mc_version": mc_ver, "jar": "server.jar", "java": "java", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
                app.servers.append(ns); save_servers(app.servers)
                app.after(0, lambda: (win.destroy() if win.winfo_exists() else None, app.open_srv(ns)))
            except Exception as e:
                err = str(e); app.after(0, lambda: (win.destroy() if win.winfo_exists() else None, st.configure(text=f"Error: {err}", text_color="#F87171")))
        threading.Thread(target=wk, daemon=True).start()
    def import_local_pack():
        fp = filedialog.askopenfilename(title="Selecciona un modpack (.mrpack o .zip)", filetypes=[("Modpacks", "*.mrpack *.zip")])
        if fp: install_mrpack_file(fp, os.path.splitext(os.path.basename(fp))[0])

    def install_online_mp(slug, title):
        st.configure(text=f"Obteniendo paquete '{title}' desde Modrinth...")
        def wk():
            try:
                mr_v = "https://" + "api.modrinth" + f".com/v2/project/{slug}/version"
                vers = requests.get(mr_v, headers={"User-Agent": "IgnisClover/12.0"}, timeout=12).json()
                if not vers: raise ValueError("Sin versiones publicadas.")
                fobj = vers[0]["files"][0]; tmp_mr = os.path.join(DATA_DIR, f"{slug}.mrpack")
                r = requests.get(fobj["url"], headers={"User-Agent": "IgnisClover/12.0"}, timeout=60)
                with open(tmp_mr, "wb") as f: f.write(r.content)
                app.after(0, lambda: install_mrpack_file(tmp_mr, title))
            except Exception as e:
                err = str(e); app.after(0, lambda: st.configure(text=f"Error: {err}", text_color="#F87171"))
        threading.Thread(target=wk, daemon=True).start()

    def do_search(*_):
        for w in grid.winfo_children(): w.destroy()
        st.configure(text="Buscando modpacks en Modrinth...")
        def wk():
            try:
                mr_s = "https://" + "api.modrinth" + ".com/v2/search"
                r = requests.get(mr_s, params={"query": q.get().strip(), "facets": '[["project_type:modpack"]]', "limit": 12}, headers={"User-Agent": "IgnisClover/12.0"}, timeout=10).json()
                hits = r.get("hits", [])
                def ui():
                    if not grid.winfo_exists(): return
                    st.configure(text=f"{len(hits)} modpacks encontrados")
                    def_ico = ctk.CTkImage(Image.open(_asset("assets/addons.png")), size=(44, 44))
                    for h in hits:
                        card = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); card.pack(fill="x", pady=4)
                        lbl_ico = ctk.CTkLabel(card, text="", image=def_ico, width=48, height=48); lbl_ico.pack(side="left", padx=(12, 4), pady=8)
                        iurl = h.get("icon_url") or ""
                        if iurl:
                            def load_th(tl=lbl_ico, key=h["slug"], url=iurl):
                                fp = fetch_icon_file(f"mp_{key}", url)
                                if fp and os.path.isfile(fp): app.after(0, lambda: tl.configure(image=ctk.CTkImage(Image.open(fp), size=(44, 44))) if tl.winfo_exists() else None)
                            threading.Thread(target=load_th, daemon=True).start()
                        info = ctk.CTkFrame(card, fg_color="transparent"); info.pack(side="left", fill="x", expand=True, padx=10, pady=8)
                        ctk.CTkLabel(info, text=f"{h['title']}  (por {h.get('author','?')})", font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(fill="x")
                        ctk.CTkLabel(info, text=(h.get("description") or "")[:78], font=ctk.CTkFont(size=11), text_color=P["mut"], anchor="w").pack(fill="x")
                        ctk.CTkButton(card, text="INSTALAR", width=115, height=32, corner_radius=16, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda sl=h["slug"], tl=h["title"]: install_online_mp(sl, tl)).pack(side="right", padx=14)
                app.after(0, ui)
            except Exception as e:
                err = str(e); app.after(0, lambda: st.configure(text=f"Error: {err}", text_color="#F87171"))
        threading.Thread(target=wk, daemon=True).start()

    ctk.CTkButton(top, text="BUSCAR", width=105, height=38, corner_radius=19, fg_color=P["red"], font=ctk.CTkFont(weight="bold"), command=do_search).pack(side="left", padx=(0, 6))
    ctk.CTkButton(top, text="IMPORTAR .MRPACK/.ZIP", width=165, height=38, corner_radius=19, fg_color=P["elev"], hover_color=P["purp"], font=ctk.CTkFont(size=11, weight="bold"), command=import_local_pack).pack(side="left")
    q.bind("<Return>", do_search); do_search()
    ctk.CTkButton(app.body, text="  ‹   ATRÁS", width=145, height=36, corner_radius=18, fg_color=P["card"], border_width=1, border_color=P["bdr"], command=lambda: run_wizard_home(app)).pack(pady=8)

def run_wizard_instant(app):
    app.clear_body(); app.banner.configure(text="Servidor instantáneo", fg_color=P["purp"]); app.lbl_crumb.configure(text="  Inicio  ›  Crear  ›  Instantáneo")
    box = ctk.CTkFrame(app.body, fg_color="transparent"); box.place(relx=0.5, rely=0.48, anchor="center")
    ctk.CTkLabel(box, text="Selecciona una plantilla para utilizarla", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 14))
    st = ctk.CTkLabel(box, text="", text_color="#C084FC"); st.pack(pady=(0, 8))
    grid = ctk.CTkFrame(box, fg_color="transparent"); grid.pack()
    tpls = [("Beds Rock\nSoporta Bedrock & Java  •  Paper 1.21.4", "beds-rock", "Paper", "1.21.4"), ("Architect's Paradise\nCreativo optimizado  •  Purpur 1.21.4", "architects", "Purpur", "1.21.4"), ("Arclight Hybrid\nMods Forge + Plugins  •  Arclight 1.20.1", "arclight-srv", "Arclight", "1.20.1"), ("Stock Vanilla\nMinecraft puro  •  Vanilla 1.21.11", "stock-vanilla", "Vanilla", "1.21.11")]
    for i, (txt, nm, core, ver) in enumerate(tpls):
        ctk.CTkButton(grid, text=txt, width=320, height=64, corner_radius=22, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda n=nm, c=core, v=ver: launch_install_modal(app, f"{n}-{int(time.time())%1000}", c, v, os.path.join(DATA_DIR, "servers", f"{n}-{int(time.time())%1000}"), lambda err: st.configure(text=f"Error: {err}", text_color="#F87171"))).grid(row=i//2, column=i%2, padx=12, pady=8)
    ctk.CTkButton(box, text="  ATRÁS", image=app.ico["back"], compound="left", width=145, height=38, corner_radius=19, fg_color=P["card"], command=lambda: run_wizard_home(app)).pack(pady=(18, 0))

def run_wizard_cores(app):
    app.clear_body(); app.banner.configure(text="Crear servidor", fg_color=P["purp"]); app.lbl_crumb.configure(text="  Inicio  ›  Crear  ›  Tipo de servidor")
    box = ctk.CTkFrame(app.body, fg_color="transparent"); box.place(relx=0.5, rely=0.49, anchor="center")
    ctk.CTkLabel(box, text="¿Qué tipo de servidor quieres crear?", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 8))
    lanes = ctk.CTkFrame(box, fg_color="transparent"); lanes.pack(pady=(2, 14)); lane_btns = []
    pages = [[("paper", "Paper", "core_paper"), ("vanilla", "Vanilla", "core_vanilla"), ("forge", "Forge", "core_forge"), ("purpur", "Purpur", "core_purpur"), ("fabric", "Fabric", "core_fabric")],
             [("arclight", "Arclight", "core_arclight"), ("neoforge", "NeoForge", "core_neoforge"), ("quilt", "Quilt", "core_quilt"), ("spigot", "Spigot", "core_spigot"), ("bukkit", "Bukkit", "core_bukkit")]]
    c_icos = {ic: ctk.CTkImage(Image.open(_asset(f"assets/{ic}.png")), size=(34, 34)) for pg in pages for _, _, ic in pg}
    state = {"page": 0, "sel": "Paper"}
    def set_page(pg): state["page"] = pg; render_cards()
    for idx_l, lbl_l in enumerate(["Sección 1  •  Principales", "Sección 2  •  Híbridos y Otros"]):
        lb = ctk.CTkButton(lanes, text=lbl_l, width=165, height=26, corner_radius=13, font=ctk.CTkFont(size=11, weight="bold"), command=lambda p_i=idx_l: set_page(p_i))
        lb.pack(side="left", padx=6); lane_btns.append(lb)
    grid = ctk.CTkFrame(box, fg_color="transparent"); grid.pack()
    def render_cards():
        for idx_l, lb in enumerate(lane_btns):
            act_l = (state["page"] == idx_l)
            lb.configure(fg_color=P["purp"] if act_l else P["card"], hover_color=P["purp_l"] if act_l else P["elev"], border_width=1, border_color=P["purp_l"] if act_l else P["bdr"], text_color="#FFFFFF" if act_l else P["mut"])
        for w in grid.winfo_children(): w.destroy()
        for i, (lbl, val, ic) in enumerate(pages[state["page"]]):
            act = (state["sel"] == val)
            ctk.CTkButton(grid, text=f"\n{lbl}", image=c_icos[ic], compound="top", width=152, height=120, corner_radius=20, fg_color=P["purp"] if act else P["card"], hover_color=P["purp_l"] if act else P["elev"], border_width=1, border_color=P["purp_l"] if act else P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda v=val: (state.update({"sel": v}), render_cards())).grid(row=i//3, column=i%3, padx=8, pady=6)
        ctk.CTkButton(grid, text="more...", width=152, height=120, corner_radius=20, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: set_page(1 - state["page"])).grid(row=1, column=2, padx=8, pady=6)
    render_cards()
    ctk.CTkButton(box, text="  ›   SIGUIENTE", width=165, height=38, corner_radius=19, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda: run_wizard_final(app, state["sel"])).pack(pady=(18, 6))
    ctk.CTkButton(box, text="  ‹   ATRÁS", width=145, height=36, corner_radius=18, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda: run_wizard_home(app)).pack()

def run_wizard_final(app, core_type):
    app.clear_body(); app.banner.configure(text=f"Configurar {core_type}", fg_color=P["purp"]); app.lbl_crumb.configure(text=f"  Inicio  ›  Crear  ›  {core_type}")
    box = ctk.CTkFrame(app.body, fg_color="transparent"); box.place(relx=0.5, rely=0.48, anchor="center")
    ctk.CTkLabel(box, text=f"Nombre y versión para {core_type}", font=ctk.CTkFont(size=17, weight="bold")).pack(pady=(0, 14))
    en = ctk.CTkEntry(box, placeholder_text="Nombre (ej: valle-trebol)", width=320, height=40, corner_radius=20, fg_color=P["card"], border_width=1, border_color=P["bdr"]); en.pack(pady=6)
    v_state = {"val": "Cargando...", "open": False, "list": []}
    v_wrap = ctk.CTkFrame(box, fg_color="transparent"); v_wrap.pack(pady=6)
    v_btn = ctk.CTkButton(v_wrap, text="Cargando versiones...   ▾", width=320, height=40, corner_radius=20, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["purp_l"], font=ctk.CTkFont(size=13, weight="bold")); v_btn.pack()
    v_tray = ctk.CTkScrollableFrame(v_wrap, width=296, height=190, fg_color="#11101B", corner_radius=16, border_width=1, border_color=P["bdr"])
    def pick_ver(ver): v_state["val"] = ver; v_state["open"] = False; v_btn.configure(text=f"{ver}   ▾"); v_tray.pack_forget()
    def toggle_ver():
        if not v_state["list"]: return
        v_state["open"] = not v_state["open"]
        (v_btn.configure(text=f"{v_state['val']}   ▴"), v_tray.pack(fill="x", pady=(6, 0))) if v_state["open"] else (v_btn.configure(text=f"{v_state['val']}   ▾"), v_tray.pack_forget())
    v_btn.configure(command=toggle_ver)
    sw_snap = ctk.CTkSwitch(box, text="Incluir snapshots / betas", progress_color=P["purp_l"], font=ctk.CTkFont(size=12)); sw_snap.pack(pady=(6, 4))
    lbl_info = ctk.CTkLabel(box, text="Consultando repositorio oficial...", font=ctk.CTkFont(size=11), text_color="#C084FC"); lbl_info.pack(pady=(2, 6))
    def load_vers():
        inc = bool(sw_snap.get()); lbl_info.configure(text="Actualizando lista de versiones...")
        def wk():
            vlist = get_core_versions(core_type, include_snapshots=inc) or ["26.1.2","26.1.1","26.1","1.21.11","1.21.10","1.21.8","1.21.4","1.21.1","1.20.4","1.20.1","1.19.4","1.18.2","1.16.5","1.12.2","1.8.8"]
            def ui():
                if not v_btn.winfo_exists(): return
                v_state["list"] = vlist
                for w in v_tray.winfo_children(): w.destroy()
                for vr in vlist:
                    ctk.CTkButton(v_tray, text=vr, height=30, corner_radius=12, fg_color="transparent", hover_color=P["purp"], anchor="w", font=ctk.CTkFont(size=12, weight="bold"), command=lambda x=vr: pick_ver(x)).pack(fill="x", pady=2)
                pick_ver(vlist[0]); lbl_info.configure(text=f"{len(vlist)} versiones de Minecraft cargadas")
            app.after(0, ui)
        threading.Thread(target=wk, daemon=True).start()
    sw_snap.configure(command=load_vers); load_vers()
    st = ctk.CTkLabel(box, text="", text_color=P["mut"]); st.pack(pady=4)
    def go():
        nm = en.get().strip() or f"server-{int(time.time())}"
        vr = v_state["val"] if (v_state["val"] and v_state["val"] != "Cargando...") else "1.21.4"
        launch_install_modal(app, nm, core_type, vr, os.path.join(DATA_DIR, "servers", nm), lambda err: st.configure(text=f"Error: {err}", text_color="#F87171"))
    ctk.CTkButton(box, text="CREAR SERVIDOR", width=230, height=40, corner_radius=20, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=go).pack(pady=8)
    ctk.CTkButton(box, text="  ‹   ATRÁS", width=145, height=36, corner_radius=18, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["bdr"], command=lambda: run_wizard_cores(app)).pack(pady=4)
    en = ctk.CTkEntry(box, placeholder_text="Nombre (ej: valle-trebol)", width=320, height=40, corner_radius=20, fg_color=P["card"], border_width=1, border_color=P["bdr"]); en.pack(pady=6)
    v_state = {"val": "Cargando...", "open": False, "list": []}
    v_wrap = ctk.CTkFrame(box, fg_color="transparent"); v_wrap.pack(pady=6)
    v_btn = ctk.CTkButton(v_wrap, text="Cargando versiones...   ▾", width=320, height=40, corner_radius=20, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["purp_l"], font=ctk.CTkFont(size=13, weight="bold")); v_btn.pack()
    v_tray = ctk.CTkScrollableFrame(v_wrap, width=296, height=190, fg_color="#11101B", corner_radius=16, border_width=1, border_color=P["bdr"])
    def pick_ver(ver): v_state["val"] = ver; v_state["open"] = False; v_btn.configure(text=f"{ver}   ▾"); v_tray.pack_forget()
    def toggle_ver():
        if not v_state["list"]: return
        v_state["open"] = not v_state["open"]
        (v_btn.configure(text=f"{v_state['val']}   ▴"), v_tray.pack(fill="x", pady=(6, 0))) if v_state["open"] else (v_btn.configure(text=f"{v_state['val']}   ▾"), v_tray.pack_forget())
    v_btn.configure(command=toggle_ver)
    sw_snap = ctk.CTkSwitch(box, text="Incluir snapshots / betas", progress_color=P["purp_l"], font=ctk.CTkFont(size=12)); sw_snap.pack(pady=(6, 4))
    lbl_info = ctk.CTkLabel(box, text="Consultando repositorio oficial...", font=ctk.CTkFont(size=11), text_color="#C084FC"); lbl_info.pack(pady=(2, 6))
    def load_vers():
        inc = bool(sw_snap.get()); lbl_info.configure(text="Actualizando lista de versiones...")
        def wk():
            vlist = get_core_versions(core_type, include_snapshots=inc) or ["26.1.2","26.1.1","26.1","1.21.11","1.21.10","1.21.8","1.21.4","1.21.1","1.20.4","1.20.1","1.19.4","1.18.2","1.16.5","1.12.2","1.8.8"]
            def ui():
                if not v_btn.winfo_exists(): return
                v_state["list"] = vlist
                for w in v_tray.winfo_children(): w.destroy()
                for vr in vlist:
                    ctk.CTkButton(v_tray, text=vr, height=30, corner_radius=12, fg_color="transparent", hover_color=P["purp"], anchor="w", font=ctk.CTkFont(size=12, weight="bold"), command=lambda x=vr: pick_ver(x)).pack(fill="x", pady=2)
                pick_ver(vlist[0]); lbl_info.configure(text=f"{len(vlist)} versiones de Minecraft cargadas")
            app.after(0, ui)
        threading.Thread(target=wk, daemon=True).start()
    sw_snap.configure(command=load_vers); load_vers()
    st = ctk.CTkLabel(box, text="", text_color=P["mut"]); st.pack(pady=4)
    def go():
        nm = en.get().strip() or f"server-{int(time.time())}"
        vr = v_state["val"] if (v_state["val"] and v_state["val"] != "Cargando...") else "1.21.4"
        launch_install_modal(app, nm, core_type, vr, os.path.join(DATA_DIR, "servers", nm), lambda err: st.configure(text=f"Error: {err}", text_color="#F87171"))
    ctk.CTkButton(box, text="CREAR SERVIDOR", width=230, height=40, corner_radius=20, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=go).pack(pady=8)
    ctk.CTkButton(box, text="  ‹   ATRÁS", width=145, height=36, corner_radius=18, fg_color=P["card"], hover_color=P["elev"], border_width=1, border_color=P["bdr"], command=lambda: run_wizard_cores(app)).pack(pady=4)

