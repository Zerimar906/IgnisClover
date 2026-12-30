import os, re, zipfile, shutil, threading, requests
import customtkinter as ctk
from tkinter import filedialog
from core import APP_NAME
P = {"bg":"#141322","card":"#1B192B","elev":"#242238","bdr":"#2F2D4A","purp":"#6E11B0","purp_l":"#9333EA","red":"#DC2626","red_l":"#EF4444","mut":"#94A3B8"}
from modern_ui import messagebox
from audio_fx import load_app_cfg, save_app_cfg

SKRIPT_TEMPLATES = {
    "Bienvenida + /spawn": '# Bienvenida y /spawn\non join:\n    send "&d[IgnisClover] &fBienvenido, &b%player%&f!" to player\n\ncommand /setspawn:\n    permission: op\n    trigger:\n        set {server.spawn} to location of player\n        send "&aSpawn guardado." to player\n\ncommand /spawn:\n    trigger:\n        if {server.spawn} is set:\n            teleport player to {server.spawn}\n',
    "Kit Inicial al Entrar": '# Kit Inicial\non first join:\n    give stone sword to player\n    give stone pickaxe to player\n    give 16 cooked beef to player\n    send "&aKit Inicial recibido!" to player\n',
    "Anti-Explosion Creeper": '# Evita danos de Creeper\non explode:\n    if event-entity is a creeper:\n        cancel event\n        create a safe explosion of force 2 at event-location\n',
    "Comandos /discord y /reglas": '# Comandos informativos\ncommand /discord:\n    trigger:\n        send "&9[Discord] &bhttps://discord.gg" to player\n\ncommand /reglas:\n    trigger:\n        send "&61. Respeta a todos | 2. No hacks | 3. No grief" to player\n'
}

def render_scripts_datapacks(app):
    app.clear_body()
    srv = app.srv
    app.banner.configure(text=f"Gestor de scripts & datapacks: '{srv['name']}'", fg_color=P["purp"])
    app.lbl_crumb.configure(text=f"  Inicio  >  {srv['name']}  >  Scripts & Datapacks")

    dp_dir = os.path.join(srv["path"], "world", "datapacks")
    sk_dir = os.path.join(srv["path"], "plugins", "Skript", "scripts")
    os.makedirs(dp_dir, exist_ok=True)
    os.makedirs(sk_dir, exist_ok=True)

    top_search = ctk.CTkFrame(app.body, fg_color=P["card"], corner_radius=20, border_width=1, border_color=P["bdr"])
    top_search.pack(fill="x", padx=24, pady=(10, 6))

    src_var = ctk.StringVar(value="Modrinth")
    def pick_src(val):
        src_var.set(val)
        b_mr.configure(fg_color="#6E11B0" if val == "Modrinth" else "#242238", text_color="#FFFFFF" if val == "Modrinth" else "#94A3B8")
        b_cf.configure(fg_color="#EA580C" if val == "CurseForge" else "#242238", text_color="#FFFFFF" if val == "CurseForge" else "#94A3B8")
    b_mr = ctk.CTkButton(top_search, text="Modrinth", width=90, height=34, corner_radius=17, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=11, weight="bold"), command=lambda: pick_src("Modrinth"))
    b_mr.pack(side="left", padx=(12, 3), pady=8)
    b_cf = ctk.CTkButton(top_search, text="CurseForge", width=96, height=34, corner_radius=17, fg_color="#242238", text_color="#94A3B8", hover_color="#EA580C", font=ctk.CTkFont(size=11, weight="bold"), command=lambda: pick_src("CurseForge"))
    b_cf.pack(side="left", padx=(3, 8), pady=8)

    ent_q = ctk.CTkEntry(top_search, placeholder_text=f"Buscar datapacks para Minecraft {srv.get('mc_version', '1.20.1')}...", height=34, corner_radius=17, fg_color="#2D2947", border_width=0)
    ent_q.pack(side="left", fill="x", expand=True, padx=4, pady=8)

    box = ctk.CTkScrollableFrame(app.body, fg_color="transparent", scrollbar_button_color="#2D2B45", scrollbar_button_hover_color="#6E11B0")
    box.pack(fill="both", expand=True, padx=24, pady=4)

    def set_cf_key():
        cfg = load_app_cfg()
        k = ctk.CTkInputDialog(text="Pega tu API Key gratuita de CurseForge (https://curseforge.com):", title="API Key CurseForge").get_input()
        if k is not None:
            cfg["cf_api_key"] = k.strip()
            save_app_cfg(cfg)
            messagebox.showinfo(APP_NAME, "API Key de CurseForge guardada.")

    def open_editor(fpath, fname):
        win = ctk.CTkToplevel()
        win.overrideredirect(True)
        chroma = "#FF00FF"
        win.configure(fg_color=chroma)
        try: win.wm_attributes("-transparentcolor", chroma)
        except Exception: pass
        w, h = 780, 540
        win.geometry(f"{w}x{h}+{(win.winfo_screenwidth()-w)//2}+{(win.winfo_screenheight()-h)//2}")
        win.attributes("-topmost", True)
        win.grab_set()
        card = ctk.CTkFrame(win, fg_color="#221F36", bg_color=chroma, corner_radius=24, border_width=2, border_color="#A855F7")
        card.pack(fill="both", expand=True, padx=4, pady=4)
        hdr = ctk.CTkFrame(card, fg_color="transparent")
        hdr.pack(fill="x", padx=18, pady=(14, 6))
        ctk.CTkLabel(hdr, text=f"Editando: {fname}   (Usa 'sk reload all' en consola)", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        ctk.CTkButton(hdr, text="✕", width=30, height=30, corner_radius=15, fg_color="#242238", hover_color="#DC2626", font=ctk.CTkFont(size=12, weight="bold"), command=win.destroy).pack(side="right")
        txt = ctk.CTkTextbox(card, fg_color="#11101B", corner_radius=16, border_width=1, border_color=P["bdr"], font=ctk.CTkFont(family="Consolas", size=12))
        txt.pack(fill="both", expand=True, padx=18, pady=6)
        txt.insert("1.0", open(fpath, encoding="utf-8", errors="replace").read())
        ctk.CTkButton(card, text="GUARDAR CAMBIOS", width=190, height=38, corner_radius=19, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: (open(fpath, "w", encoding="utf-8").write(txt.get("1.0", "end-1c")), win.destroy(), messagebox.showinfo(APP_NAME, f"{fname} guardado."))).pack(pady=(6, 14))

    def show_installed():
        for w in box.winfo_children(): w.destroy()
        items = [("DATAPACK", f, os.path.join(dp_dir, f)) for f in sorted(os.listdir(dp_dir)) if f.endswith((".zip", ".zip.disabled"))]
        items += [("SCRIPT", f, os.path.join(sk_dir, f)) for f in sorted(os.listdir(sk_dir)) if f.endswith((".sk", ".sk.disabled"))]
        if not items:
            ctk.CTkLabel(box, text="No tienes datapacks ni scripts instalados. Busca arriba o crea uno abajo.", text_color=P["mut"], font=ctk.CTkFont(size=12, slant="italic")).pack(pady=48)
            return
        for kind, fn, fp in items:
            dis = fn.endswith(".disabled"); cn = fn[:-9] if dis else fn; kb = max(1, os.path.getsize(fp) // 1024)
            pill = ctk.CTkFrame(box, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); pill.pack(fill="x", pady=4)
            ctk.CTkLabel(pill, text=f" {kind} ", fg_color="#0284C7" if kind == "DATAPACK" else "#9333EA", text_color="#FFFFFF", corner_radius=10, font=ctk.CTkFont(size=10, weight="bold")).pack(side="left", padx=(14, 8), pady=10)
            ctk.CTkLabel(pill, text=f"{cn}{' (Desactivado)' if dis else ''}   -   {kb} KB", text_color=P["mut"] if dis else "#FFFFFF", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=4)
            ctk.CTkButton(pill, text="ELIMINAR", width=86, height=30, corner_radius=15, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda p=fp: (os.remove(p), show_installed()) if messagebox.askyesno(APP_NAME, "Eliminar permanentemente?") else None).pack(side="right", padx=(4, 14), pady=8)
            ctk.CTkButton(pill, text="ACTIVAR" if dis else "DESACTIVAR", width=102, height=30, corner_radius=15, fg_color="#16A34A" if dis else P["elev"], hover_color=P["purp"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda p=fp: (os.rename(p, p[:-9] if p.endswith(".disabled") else p + ".disabled"), show_installed())).pack(side="right", padx=4, pady=8)
            if kind == "SCRIPT":
                ctk.CTkButton(pill, text="EDITAR", width=82, height=30, corner_radius=15, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=11, weight="bold"), command=lambda p=fp, n=cn: open_editor(p, n)).pack(side="right", padx=4, pady=8)
    def search_online():
        q = ent_q.get().strip()
        src = src_var.get()
        mc_v = srv.get("mc_version", "1.20.1")
        for w in box.winfo_children(): w.destroy()
        ctk.CTkLabel(box, text=f"Buscando datapacks en {src}...", text_color=P["mut"]).pack(pady=30)

        def wk():
            try:
                if src == "Modrinth":
                    mr_api = "https://" + "api.modrinth" + ".com/v2"
                    facets = f'[["project_type:datapack"],["versions:{mc_v}"]]'
                    r = requests.get(f"{mr_api}/search", params={"query": q, "facets": facets, "limit": 15}, headers={"User-Agent": "IgnisClover/12.0"}, timeout=12).json()
                    hits = r.get("hits", [])
                    def render_mr():
                        for w in box.winfo_children(): w.destroy()
                        if not hits:
                            ctk.CTkLabel(box, text=f"Sin resultados en Modrinth para {mc_v}.", text_color=P["mut"]).pack(pady=30)
                            return
                        for h in hits:
                            pid = h["project_id"]; title = h.get("title", pid)
                            desc = (h.get("description", "")[:68] + "...") if len(h.get("description", "")) > 68 else h.get("description", "")
                            row = ctk.CTkFrame(box, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); row.pack(fill="x", pady=4)
                            ctk.CTkLabel(row, text=f"  [MR] {title}  -  {desc}", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=14, pady=10)
                            def inst_mr(p_id=pid, t_name=title):
                                def dl():
                                    try:
                                        vs = requests.get(f"{mr_api}/project/{p_id}/version", params={"game_versions": f'["{mc_v}"]'}, headers={"User-Agent": "IgnisClover/12.0"}, timeout=12).json()
                                        if vs and vs[0].get("files"):
                                            fo = vs[0]["files"][0]
                                            open(os.path.join(dp_dir, fo["filename"]), "wb").write(requests.get(fo["url"], timeout=25).content)
                                            app.after(0, lambda: (show_installed(), messagebox.showinfo(APP_NAME, f"Datapack '{t_name}' instalado.")))
                                    except Exception as ex:
                                        app.after(0, lambda e=str(ex): messagebox.showerror(APP_NAME, f"Error: {e}"))
                                threading.Thread(target=dl, daemon=True).start()
                            ctk.CTkButton(row, text="INSTALAR", width=96, height=30, corner_radius=15, fg_color="#0284C7", hover_color="#0369A1", font=ctk.CTkFont(size=11, weight="bold"), command=inst_mr).pack(side="right", padx=14, pady=8)
                    app.after(0, render_mr)
                else:
                    cf_key = load_app_cfg().get("cf_api_key", "")
                    if not cf_key:
                        app.after(0, lambda: (show_installed(), messagebox.showwarning(APP_NAME, "Pulsa 'API KEY CF' y pega tu clave gratuita de https://curseforge.com.")))
                        return
                    cf_api = "https://" + "api.curseforge" + ".com/v1/mods/search"
                    hdrs = {"Accept": "application/json", "x-api-key": cf_key}
                    params = {"gameId": 432, "classId": 6945, "searchFilter": q, "gameVersion": mc_v, "pageSize": 15}
                    r = requests.get(cf_api, params=params, headers=hdrs, timeout=12).json()
                    mods = r.get("data", [])
                    def render_cf():
                        for w in box.winfo_children(): w.destroy()
                        if not mods:
                            ctk.CTkLabel(box, text=f"Sin resultados en CurseForge para {mc_v}.", text_color=P["mut"]).pack(pady=30)
                            return
                        for m in mods:
                            title = m.get("name", "Datapack")
                            desc = (m.get("summary", "")[:68] + "...") if len(m.get("summary", "")) > 68 else m.get("summary", "")
                            files = m.get("latestFiles", [])
                            dl_url = files[0].get("downloadUrl") if files else None
                            fname = files[0].get("fileName", f"{m.get('slug','datapack')}.zip") if files else "datapack.zip"
                            row = ctk.CTkFrame(box, fg_color=P["card"], corner_radius=18, border_width=1, border_color=P["bdr"]); row.pack(fill="x", pady=4)
                            ctk.CTkLabel(row, text=f"  [CF] {title}  -  {desc}", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=14, pady=10)
                            def inst_cf(u=dl_url, fn=fname, tn=title):
                                if not u:
                                    messagebox.showwarning(APP_NAME, "Este autor restringio la descarga directa externa en CurseForge.")
                                    return
                                def dl():
                                    try:
                                        open(os.path.join(dp_dir, fn), "wb").write(requests.get(u, timeout=25).content)
                                        app.after(0, lambda: (show_installed(), messagebox.showinfo(APP_NAME, f"Datapack '{tn}' instalado desde CurseForge.")))
                                    except Exception as ex:
                                        app.after(0, lambda e=str(ex): messagebox.showerror(APP_NAME, f"Error: {e}"))
                                threading.Thread(target=dl, daemon=True).start()
                            ctk.CTkButton(row, text="INSTALAR", width=96, height=30, corner_radius=15, fg_color="#EA580C", hover_color="#C2410C", font=ctk.CTkFont(size=11, weight="bold"), command=inst_cf).pack(side="right", padx=14, pady=8)
                    app.after(0, render_cf)
            except Exception as e:
                app.after(0, lambda err=str(e): messagebox.showerror(APP_NAME, f"Error de busqueda: {err}"))
        threading.Thread(target=wk, daemon=True).start()

    ent_q.bind("<Return>", lambda e: search_online())
    ctk.CTkButton(top_search, text="BUSCAR", width=90, height=34, corner_radius=17, fg_color="#0284C7", hover_color="#0369A1", font=ctk.CTkFont(size=11, weight="bold"), command=search_online).pack(side="left", padx=3, pady=8)
    ctk.CTkButton(top_search, text="INSTALADOS", width=102, height=34, corner_radius=17, fg_color="#2D2947", hover_color=P["purp"], font=ctk.CTkFont(size=11, weight="bold"), command=show_installed).pack(side="left", padx=3, pady=8)
    ctk.CTkButton(top_search, text="API KEY CF", width=92, height=34, corner_radius=17, fg_color="#212033", hover_color="#EA580C", font=ctk.CTkFont(size=11, weight="bold"), command=set_cf_key).pack(side="left", padx=(3, 12), pady=8)

    bar = ctk.CTkFrame(app.body, fg_color=P["card"], corner_radius=22, border_width=1, border_color=P["bdr"]); bar.pack(pady=(4, 8))
    def imp():
        for src in filedialog.askopenfilenames(filetypes=[("Datapacks y Scripts", "*.zip *.sk"), ("Todos", "*.*")]):
            bn = os.path.basename(src); shutil.copy2(src, os.path.join(sk_dir if bn.lower().endswith(".sk") else dp_dir, bn))
        show_installed()

    def mk_sk_template():
        win = ctk.CTkToplevel()
        win.overrideredirect(True)
        chroma = "#FF00FF"
        win.configure(fg_color=chroma)
        try: win.wm_attributes("-transparentcolor", chroma)
        except Exception: pass
        w, h = 460, 395
        win.geometry(f"{w}x{h}+{(win.winfo_screenwidth()-w)//2}+{(win.winfo_screenheight()-h)//2}")
        win.attributes("-topmost", True)
        win.grab_set()
        card = ctk.CTkFrame(win, fg_color="#221F36", bg_color=chroma, corner_radius=24, border_width=2, border_color="#A855F7")
        card.pack(fill="both", expand=True, padx=4, pady=4)
        hdr = ctk.CTkFrame(card, fg_color="transparent")
        hdr.pack(fill="x", padx=18, pady=(14, 8))
        ctk.CTkLabel(hdr, text="Elige una plantilla de Script (.sk)", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        ctk.CTkButton(hdr, text="✕", width=28, height=28, corner_radius=14, fg_color="#242238", hover_color="#DC2626", font=ctk.CTkFont(size=11, weight="bold"), command=win.destroy).pack(side="right")
        for tpl_name, tpl_code in SKRIPT_TEMPLATES.items():
            def add_tpl(n=tpl_name, c=tpl_code):
                fn = re.sub(r"[^a-zA-Z0-9_-]", "", n.lower().replace(" ", "_").replace("/", "")) + ".sk"
                fp = os.path.join(sk_dir, fn); open(fp, "w", encoding="utf-8").write(c); win.destroy(); show_installed(); open_editor(fp, fn)
            ctk.CTkButton(card, text=tpl_name, height=36, corner_radius=18, fg_color="#2D2947", hover_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=add_tpl).pack(fill="x", padx=28, pady=4)
        def add_blank():
            win.destroy()
            r = ctk.CTkInputDialog(text="Nombre del Script (.sk):", title="Nuevo Script").get_input()
            if not r: return
            sn = re.sub(r"[^a-zA-Z0-9_-]", "", r.replace(" ", "_")) or "nuevo_script"
            if not sn.endswith(".sk"): sn += ".sk"
            fp = os.path.join(sk_dir, sn); open(fp, "w", encoding="utf-8").write(f"# Script {sn} - IgnisClover\n"); show_installed(); open_editor(fp, sn)
        ctk.CTkButton(card, text="+ Crear Script en Blanco", height=36, corner_radius=18, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=add_blank).pack(fill="x", padx=28, pady=(8, 16))

    ctk.CTkButton(bar, text="Importar (.zip / .sk)", width=165, height=34, corner_radius=17, fg_color="transparent", hover_color=P["elev"], font=ctk.CTkFont(size=12, weight="bold"), command=imp).pack(side="left", padx=(10, 4), pady=5)
    ctk.CTkButton(bar, text="Plantillas / Crear Script (.sk)", width=215, height=34, corner_radius=17, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=mk_sk_template).pack(side="left", padx=4, pady=5)
    ctk.CTkButton(bar, text="Abrir Carpeta", width=130, height=34, corner_radius=17, fg_color="#2D2947", hover_color=P["purp"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: os.startfile(dp_dir)).pack(side="left", padx=(4, 10), pady=5)

    show_installed()
