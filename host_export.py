import os, re, shutil, zipfile, threading, webbrowser, requests
from io import BytesIO
from urllib.parse import urljoin
from PIL import Image
import customtkinter as ctk
from tkinter import filedialog
from core import APP_NAME, ICONS_DIR, HEADERS
from modern_ui import messagebox

HOSTS = [
    ("Sparked Host",     "sparkedhost.com",          "#EA580C", "https://sparkedhost.com",          "zip"),
    ("Exaroton",         "exaroton.com",             "#16A34A", "https://exaroton.com",             "zip"),
    ("Pterodactyl",      "pterodactyl.io",           "#0284C7", "https://pterodactyl.io",           "zip"),
    ("Apex Hosting",     "apexminecrafthosting.com", "#DC2626", "https://apexminecrafthosting.com", "zip"),
    ("Shockbyte",        "shockbyte.com",            "#0EA5E9", "https://shockbyte.com",            "zip"),
    ("BisectHosting",    "bisecthosting.com",        "#4F46E5", "https://bisecthosting.com",        "zip"),
    ("Modrinth Servers", "modrinth.com",             "#10B981", "https://modrinth.com",             "zip"),
    ("Carpeta en PC",    "",                         "#6E11B0", "",                                   "dir"),
]

def _fetch_site_logo(domain):
    cached = os.path.join(ICONS_DIR, f"site_{domain.replace('.', '_')}.png")
    if os.path.isfile(cached) and os.path.getsize(cached) > 100:
        return cached
    base = f"https://{domain}"
    candidates = []
    try:
        html = requests.get(base, headers=HEADERS, timeout=7).text
        for tag in re.findall(r"<link[^>]+rel=[\"'][^\"']*icon[^\"']*[\"'][^>]*>", html, re.IGNORECASE):
            m = re.search(r"href=[\"']([^\"']+)[\"']", tag, re.IGNORECASE)
            if m:
                candidates.append(urljoin(base, m.group(1)))
    except Exception:
        pass
    candidates += [f"{base}/apple-touch-icon.png", f"{base}/favicon.png", f"{base}/favicon.ico"]
    for u in candidates:
        try:
            r = requests.get(u, headers=HEADERS, timeout=7)
            if r.status_code == 200 and len(r.content) > 80:
                img = Image.open(BytesIO(r.content)).convert("RGBA").resize((28, 28), Image.LANCZOS)
                img.save(cached)
                return cached
        except Exception:
            continue
    return None

def open_host_exporter(app, srv):
    win = ctk.CTkToplevel(app)
    win.overrideredirect(True)
    chroma = "#FF00FF"
    win.configure(fg_color=chroma)
    try: win.wm_attributes("-transparentcolor", chroma)
    except Exception: pass
    w, h = 650, 515
    win.geometry(f"{w}x{h}+{(win.winfo_screenwidth()-w)//2}+{(win.winfo_screenheight()-h)//2}")
    win.attributes("-topmost", True)
    win.grab_set()

    card = ctk.CTkFrame(win, fg_color="#1E1C2E", bg_color=chroma, corner_radius=26, border_width=2, border_color="#9333EA")
    card.pack(fill="both", expand=True, padx=4, pady=4)

    hdr = ctk.CTkFrame(card, fg_color="transparent")
    hdr.pack(fill="x", padx=22, pady=(16, 4))
    ctk.CTkLabel(hdr, text=f"Exportar '{srv['name']}' a un Hosting", font=ctk.CTkFont(size=16, weight="bold"), text_color="#F8FAFC").pack(side="left")
    ctk.CTkButton(hdr, text="\u2715", width=30, height=30, corner_radius=15, fg_color="#28263E", hover_color="#DC2626", font=ctk.CTkFont(size=12, weight="bold"), command=win.destroy).pack(side="right")

    ctk.CTkLabel(card, text="Elige tu proveedor de hosting para generar el paquete listo para subir:", font=ctk.CTkFont(size=12), text_color="#9CA3AF").pack(pady=(0, 8))

    grid = ctk.CTkFrame(card, fg_color="transparent")
    grid.pack(fill="both", expand=True, padx=20, pady=(2, 14))
    grid.grid_columnconfigure((0, 1), weight=1, uniform="hcol")

    def export_for(name, url, mode):
        win.destroy()
        if mode == "dir":
            out_dir = filedialog.askdirectory(title="Selecciona la carpeta donde exportar el servidor")
            if not out_dir: return
            dst = os.path.join(out_dir, srv["name"])
            def wk_d():
                try:
                    if os.path.exists(dst): shutil.rmtree(dst)
                    shutil.copytree(srv["path"], dst, ignore=shutil.ignore_patterns("session.lock"))
                    app.after(0, lambda: messagebox.showinfo(APP_NAME, f"Servidor copiado en:\n{dst}"))
                except Exception as e:
                    err = str(e); app.after(0, lambda: messagebox.showerror(APP_NAME, f"Error al exportar: {err}"))
            threading.Thread(target=wk_d, daemon=True).start()
            return

        slug = name.lower().replace(" ", "_")
        out_zip = filedialog.asksaveasfilename(title=f"Guardar paquete para {name}", initialfile=f"{srv['name']}_{slug}.zip", defaultextension=".zip", filetypes=[("Paquete ZIP", "*.zip")])
        if not out_zip: return
        def wk_z():
            try:
                with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
                    for rd, _, fls in os.walk(srv["path"]):
                        for fl in fls:
                            if fl == "session.lock": continue
                            fp = os.path.join(rd, fl)
                            zf.write(fp, os.path.relpath(fp, srv["path"]))
                def done_ui():
                    if url and messagebox.askyesno(APP_NAME, f"Paquete para {name} generado:\n{out_zip}\n\n\u00bfAbrir la web de {name} ahora para subirlo?"):
                        webbrowser.open(url)
                app.after(0, done_ui)
            except Exception as e:
                err = str(e); app.after(0, lambda: messagebox.showerror(APP_NAME, f"Error al exportar ZIP: {err}"))
        threading.Thread(target=wk_z, daemon=True).start()

    logo_btns = []
    for i, (hname, domain, col, url, mode) in enumerate(HOSTS):
        btn = ctk.CTkButton(
            grid, text=f"   {hname}", height=52, corner_radius=18,
            fg_color="#28263E", hover_color=col, border_width=1, border_color="#3A365C",
            font=ctk.CTkFont(size=13, weight="bold"), anchor="w",
            command=lambda n=hname, u=url, m=mode: export_for(n, u, m)
        )
        btn.grid(row=i // 2, column=i % 2, padx=8, pady=5, sticky="ew")
        if domain:
            logo_btns.append((btn, domain))

    def load_logos():
        for b, dom in logo_btns:
            fp = _fetch_site_logo(dom)
            if fp and os.path.isfile(fp):
                img = ctk.CTkImage(Image.open(fp), size=(26, 26))
                app.after(0, lambda bt=b, im=img: bt.configure(image=im, compound="left") if bt.winfo_exists() else None)
    threading.Thread(target=load_logos, daemon=True).start()
