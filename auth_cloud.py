import os, json, time, zipfile, threading, webbrowser, requests
import customtkinter as ctk
from core import APP_NAME, DATA_DIR, save_servers, required_java_for_mc, ensure_java
from modern_ui import messagebox

OAUTH_CLIENT_ID = "Ov23li8hZenf44ncoqVG"
AUTH_FILE = os.path.join(DATA_DIR, "user_session.json")
CLOUD_REPO = "IgnisClover-Cloud-Vault"
GH_WEB = "https://github." + "com"
GH_API = "https://api." + "github.com"

def get_session():
    if os.path.isfile(AUTH_FILE):
        try:
            d = json.load(open(AUTH_FILE, "r", encoding="utf-8"))
            if d.get("token") and d.get("user"): return d
        except Exception: pass
    return None

def save_session(d):
    json.dump(d, open(AUTH_FILE, "w", encoding="utf-8"), indent=2)

def logout_session():
    if os.path.isfile(AUTH_FILE):
        try: os.remove(AUTH_FILE)
        except Exception: pass

def _gh_headers(tok):
    return {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "User-Agent": "IgnisClover-Cloud"}

def _ensure_vault(tok, user):
    r = requests.get(f"{GH_API}/repos/{user}/{CLOUD_REPO}", headers=_gh_headers(tok), timeout=12)
    if r.status_code == 404:
        cr = requests.post(f"{GH_API}/user/repos", headers=_gh_headers(tok), json={"name": CLOUD_REPO, "private": True, "auto_init": True, "description": "Respaldos privados IgnisClover"}, timeout=15)
        if cr.status_code not in (200, 201): raise ValueError("No se pudo crear la b\u00f3veda privada.")
    rel = requests.get(f"{GH_API}/repos/{user}/{CLOUD_REPO}/releases/tags/vault", headers=_gh_headers(tok), timeout=12)
    if rel.status_code == 404:
        rel = requests.post(f"{GH_API}/repos/{user}/{CLOUD_REPO}/releases", headers=_gh_headers(tok), json={"tag_name": "vault", "name": "IgnisClover Cloud Vault"}, timeout=15)
    return rel.json()
def open_account_modal(app, current_srv=None, on_auth_change=None):
    win = ctk.CTkToplevel(app)
    win.overrideredirect(True)
    chroma = "#FF00FF"
    win.configure(fg_color=chroma)
    try: win.wm_attributes("-transparentcolor", chroma)
    except Exception: pass
    w, h = 620, 480
    win.geometry(f"{w}x{h}+{(win.winfo_screenwidth()-w)//2}+{(win.winfo_screenheight()-h)//2}")
    win.attributes("-topmost", True)
    win.grab_set()
    card = ctk.CTkFrame(win, fg_color="#1E1C2E", bg_color=chroma, corner_radius=26, border_width=2, border_color="#9333EA")
    card.pack(fill="both", expand=True, padx=4, pady=4)
    hdr = ctk.CTkFrame(card, fg_color="transparent"); hdr.pack(fill="x", padx=22, pady=(16, 4))
    ctk.CTkLabel(hdr, text="Cuenta IgnisClover  \u2022  Sincronizaci\u00f3n Multi-PC", font=ctk.CTkFont(size=16, weight="bold"), text_color="#F8FAFC").pack(side="left")
    ctk.CTkButton(hdr, text="\u2715", width=30, height=30, corner_radius=15, fg_color="#28263E", hover_color="#DC2626", font=ctk.CTkFont(size=12, weight="bold"), command=win.destroy).pack(side="right")
    body_m = ctk.CTkFrame(card, fg_color="transparent"); body_m.pack(fill="both", expand=True, padx=22, pady=8)

    def render_login():
        for w in body_m.winfo_children(): w.destroy()
        ctk.CTkLabel(body_m, text="Inicia sesi\u00f3n con GitHub para guardar tus servidores\nen la nube y continuarlos en cualquier PC.", font=ctk.CTkFont(size=12), text_color="#9CA3AF", wraplength=520, justify="center").pack(pady=(16, 14))
        lbl_code = ctk.CTkLabel(body_m, text="", font=ctk.CTkFont(family="Consolas", size=24, weight="bold"), text_color="#C084FC"); lbl_code.pack(pady=6)
        lbl_info = ctk.CTkLabel(body_m, text="Pulsa el bot\u00f3n para iniciar sesi\u00f3n con 1 clic en el navegador.", font=ctk.CTkFont(size=11), text_color="#E5E7EB"); lbl_info.pack(pady=(4, 18))
        def start_device_login():
            if "TU_CLIENT_ID" in OAUTH_CLIENT_ID:
                messagebox.showwarning(APP_NAME, "Configura primero el OAUTH_CLIENT_ID de GitHub en auth_cloud.py."); return
            btn_go.configure(state="disabled", text="GENERANDO C\u00d3DIGO...")
            def wk():
                try:
                    r = requests.post(f"{GH_WEB}/login/device/code", headers={"Accept": "application/json"}, data={"client_id": OAUTH_CLIENT_ID, "scope": "repo"}, timeout=15).json()
                    if "user_code" not in r: raise ValueError(r.get("error_description") or r.get("error") or str(r))
                    ucode, dcode, vuri, iv = r["user_code"], r["device_code"], r.get("verification_uri", f"{GH_WEB}/login/device"), int(r.get("interval", 5)) + 1
                    app.after(0, lambda: (app.clipboard_clear(), app.clipboard_append(ucode), lbl_code.configure(text=ucode), lbl_info.configure(text="C\u00f3digo copiado. P\u00e9galo en el navegador y autoriza..."), webbrowser.open(vuri)))
                    for _ in range(60):
                        time.sleep(iv)
                        tr = requests.post(f"{GH_WEB}/login/oauth/access_token", headers={"Accept": "application/json"}, data={"client_id": OAUTH_CLIENT_ID, "device_code": dcode, "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}, timeout=15).json()
                        if "access_token" in tr:
                            tok = tr["access_token"]; u = requests.get(f"{GH_API}/user", headers=_gh_headers(tok), timeout=12).json()
                            save_session({"token": tok, "user": u["login"]})
                            app.after(0, lambda: (on_auth_change() if on_auth_change else None, render_vault()))
                            return
                except Exception as e:
                    err = str(e); app.after(0, lambda: (lbl_info.configure(text=f"Error: {err}", text_color="#F87171"), btn_go.configure(state="normal", text="REINTENTAR")))
            threading.Thread(target=wk, daemon=True).start()
        btn_go = ctk.CTkButton(body_m, text="INICIAR SESI\u00d3N CON GITHUB", width=270, height=44, corner_radius=22, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=13, weight="bold"), command=start_device_login); btn_go.pack(pady=8)
    def render_vault():
        for w in body_m.winfo_children(): w.destroy()
        sess = get_session()
        if not sess: render_login(); return
        user, tok = sess["user"], sess["token"]
        top_u = ctk.CTkFrame(body_m, fg_color="transparent"); top_u.pack(fill="x", pady=(2, 6))
        lbl_st = ctk.CTkLabel(top_u, text=f"Sesi\u00f3n activa: @{user}", font=ctk.CTkFont(size=12, weight="bold"), text_color="#34D399"); lbl_st.pack(side="left")
        ctk.CTkButton(top_u, text="CERRAR SESI\u00d3N", width=120, height=28, corner_radius=14, fg_color="#9F0712", hover_color="#DC2626", font=ctk.CTkFont(size=10, weight="bold"), command=lambda: (logout_session(), on_auth_change() if on_auth_change else None, render_login())).pack(side="right")
        lst = ctk.CTkScrollableFrame(body_m, fg_color="#141322", corner_radius=18, border_width=1, border_color="#2D2B45", height=220); lst.pack(fill="both", expand=True, pady=6)

        def download_srv(asset):
            lbl_st.configure(text=f"Descargando '{asset['name']}'...", text_color="#38BDF8")
            def wk():
                try:
                    r = requests.get(asset["url"], headers={"Authorization": f"Bearer {tok}", "Accept": "application/octet-stream", "User-Agent": "IgnisClover-Cloud"}, stream=True, timeout=180); r.raise_for_status()
                    tz = os.path.join(DATA_DIR, asset["name"])
                    with open(tz, "wb") as f:
                        for ch in r.iter_content(65536):
                            if ch: f.write(ch)
                    sn = os.path.splitext(asset["name"])[0]; dst = os.path.join(DATA_DIR, "servers", sn); os.makedirs(dst, exist_ok=True)
                    with zipfile.ZipFile(tz, "r") as zf: zf.extractall(dst)
                    os.remove(tz)
                    mf = os.path.join(dst, ".ignis_meta.json"); meta = json.load(open(mf, "r", encoding="utf-8")) if os.path.isfile(mf) else {}
                    mcv = meta.get("mc_version", "1.20.1"); jm = required_java_for_mc(mcv); jb = ensure_java(jm)
                    ns = {"id": str(int(time.time()*1000)), "name": sn, "path": dst, "type": meta.get("type", "Paper"), "mc_version": mcv, "jar": meta.get("jar", "server.jar"), "java": jb, "java_label": f"JAVA {jm}", "ram": meta.get("ram", 6), "flags": meta.get("flags", "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC")}
                    app.servers = [x for x in app.servers if x["name"] != sn] + [ns]; save_servers(app.servers)
                    app.after(0, lambda: (messagebox.showinfo(APP_NAME, f"'{sn}' restaurado en este PC!"), win.destroy(), app.open_srv(ns)))
                except Exception as e:
                    err = str(e); app.after(0, lambda: lbl_st.configure(text=f"Error: {err}", text_color="#F87171"))
            threading.Thread(target=wk, daemon=True).start()

        def load_list():
            for w in lst.winfo_children(): w.destroy()
            def wk():
                try:
                    assets = _ensure_vault(tok, user).get("assets", [])
                    def ui():
                        if not lst.winfo_exists(): return
                        if not assets: ctk.CTkLabel(lst, text="No tienes servidores guardados en tu cuenta.", text_color="#9CA3AF").pack(pady=40); return
                        for a in assets:
                            row = ctk.CTkFrame(lst, fg_color="#1F1D32", corner_radius=14); row.pack(fill="x", padx=6, pady=4)
                            ctk.CTkLabel(row, text=f"  {a['name']}  ({a.get('size',0)/(1024*1024):.1f} MB)", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=10, pady=8)
                            ctk.CTkButton(row, text="CONTINUAR EN ESTE PC", width=165, height=30, corner_radius=15, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=11, weight="bold"), command=lambda ast=a: download_srv(ast)).pack(side="right", padx=10, pady=6)
                    app.after(0, ui)
                except Exception as e:
                    err = str(e); app.after(0, lambda: lbl_st.configure(text=f"Error: {err}", text_color="#F87171"))
            threading.Thread(target=wk, daemon=True).start()

        def upload_srv():
            if not current_srv: return
            lbl_st.configure(text=f"Subiendo '{current_srv['name']}'...", text_color="#38BDF8")
            def wk():
                try:
                    rel = _ensure_vault(tok, user); zn = f"{current_srv['name']}.zip"; tz = os.path.join(DATA_DIR, zn)
                    json.dump({"type": current_srv.get("type"), "mc_version": current_srv.get("mc_version"), "jar": current_srv.get("jar"), "ram": current_srv.get("ram"), "flags": current_srv.get("flags")}, open(os.path.join(current_srv["path"], ".ignis_meta.json"), "w", encoding="utf-8"))
                    with zipfile.ZipFile(tz, "w", zipfile.ZIP_DEFLATED) as zf:
                        for rd, _, fls in os.walk(current_srv["path"]):
                            for fl in fls:
                                if fl != "session.lock": zf.write(os.path.join(rd, fl), os.path.relpath(os.path.join(rd, fl), current_srv["path"]))
                    for oa in rel.get("assets", []):
                        if oa["name"] == zn: requests.delete(oa["url"], headers=_gh_headers(tok), timeout=15)
                    up_u = rel["upload_url"].split("{")[0] + f"?name={zn}"
                    with open(tz, "rb") as f:
                        ur = requests.post(up_u, headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/zip", "User-Agent": "IgnisClover-Cloud"}, data=f, timeout=300)
                    os.remove(tz)
                    if ur.status_code not in (200, 201): raise ValueError("Fallo al subir.")
                    app.after(0, lambda: (lbl_st.configure(text=f"Sesi\u00f3n activa: @{user}", text_color="#34D399"), messagebox.showinfo(APP_NAME, f"'{current_srv['name']}' guardado en tu cuenta!"), load_list()))
                except Exception as e:
                    err = str(e); app.after(0, lambda: lbl_st.configure(text=f"Error: {err}", text_color="#F87171"))
            threading.Thread(target=wk, daemon=True).start()

        brow = ctk.CTkFrame(body_m, fg_color="transparent"); brow.pack(pady=(6, 8))
        if current_srv:
            ctk.CTkButton(brow, text=f"\u2601  GUARDAR '{current_srv['name'].upper()}' EN MI CUENTA", width=310, height=40, corner_radius=20, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=12, weight="bold"), command=upload_srv).pack(side="left", padx=6)
        ctk.CTkButton(brow, text="ACTUALIZAR", width=140, height=40, corner_radius=20, fg_color="#28263E", hover_color="#3A365C", font=ctk.CTkFont(size=12, weight="bold"), command=load_list).pack(side="left", padx=6)
        load_list()

    render_vault() if get_session() else render_login()
def auto_sync_to_cloud(srv, on_log=None):
    sess = get_session()
    if not sess or not srv or not os.path.isdir(srv.get("path", "")):
        return False
    tok, user = sess["token"], sess["user"]
    def wk():
        try:
            if on_log: on_log(f"[Nube @{user}] Sincronizando '{srv['name']}' automáticamente...")
            rel = _ensure_vault(tok, user)
            zn = f"{srv['name']}.zip"
            tz = os.path.join(DATA_DIR, f"sync_{zn}")
            json.dump({"type": srv.get("type"), "mc_version": srv.get("mc_version"), "jar": srv.get("jar"), "ram": srv.get("ram"), "flags": srv.get("flags")}, open(os.path.join(srv["path"], ".ignis_meta.json"), "w", encoding="utf-8"))
            with zipfile.ZipFile(tz, "w", zipfile.ZIP_DEFLATED) as zf:
                for rd, _, fls in os.walk(srv["path"]):
                    for fl in fls:
                        if fl == "session.lock": continue
                        zf.write(os.path.join(rd, fl), os.path.relpath(os.path.join(rd, fl), srv["path"]))
            for oa in rel.get("assets", []):
                if oa["name"] == zn:
                    requests.delete(oa["url"], headers=_gh_headers(tok), timeout=15)
            up_u = rel["upload_url"].split("{")[0] + f"?name={zn}"
            with open(tz, "rb") as f:
                requests.post(up_u, headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/zip", "User-Agent": "IgnisClover-Cloud"}, data=f, timeout=300)
            if os.path.isfile(tz): os.remove(tz)
            if on_log: on_log(f"[Nube @{user}] '{srv['name']}' respaldado en la nube con éxito.")
        except Exception as e:
            if on_log: on_log(f"[Nube] No se pudo sincronizar: {e}")
    t = threading.Thread(target=wk, daemon=False)
    t.start()
    return t
