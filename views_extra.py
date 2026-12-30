import os, sys, math, shutil, threading
from concurrent.futures import ThreadPoolExecutor
from tkinter import filedialog
from PIL import Image
import customtkinter as ctk
from core import APP_NAME, install_core, search_addons, download_addon, resolve_jar_icon, fetch_icon_file
from modern_ui import ModernDropdown, messagebox

_BASE = getattr(sys, "_MEIPASS", os.path.abspath("."))
def _asset(p): return os.path.join(_BASE, p)

P = {"bg": "#141322", "card": "#1F1D32", "elev": "#28263E", "bdr": "#3A365C", "red": "#9F0712", "red_l": "#DC2626", "purp": "#6E11B0", "purp_l": "#9333EA", "txt": "#F8FAFC", "mut": "#9CA3AF"}

class AddonsIntegratedView:
    def __init__(self, app, folder, title):
        self.app = app; self.srv = app.srv; self.folder = folder; self.title = title
        self.tab = "INSTALADOS"; self.src = "Modrinth"; self.page = 0; self.per_page = 12
        self.kind = "plugin" if folder == "plugins" else "mod"
        self.loader = "paper" if folder == "plugins" else "forge"
        self.ver = self.srv.get("mc_version", "1.20.1")
        self.def_ico = ctk.CTkImage(Image.open(_asset(f"assets/{'plugins' if folder=='plugins' else 'addons'}.png")), size=(34, 34))
        self.build()

    def build(self):
        self.app.clear_body()
        self.app.banner.configure(text=f"{self.title}: '{self.srv['name']}'", fg_color=P["purp"])
        self.app.lbl_crumb.configure(text=f"  Inicio  ›  {self.srv['name']}  ›  {self.folder.capitalize()}")

        bar = ctk.CTkFrame(self.app.body, fg_color="transparent", border_width=0)
        bar.pack(pady=(12, 6))
        ctk.CTkButton(bar, text="  INSTALADOS", image=self.app.ico["folder"], compound="left", width=165, height=34, corner_radius=17, fg_color=P["purp"] if self.tab=="INSTALADOS" else "transparent", hover_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: self.switch("INSTALADOS")).pack(side="left", padx=5, pady=5)
        ctk.CTkButton(bar, text="  DESCARGAR (MODRINTH / CURSEFORGE)", image=self.app.ico["download"], compound="left", width=290, height=34, corner_radius=17, fg_color=P["red"] if self.tab=="DESCARGAR" else "transparent", hover_color=P["red_l"], font=ctk.CTkFont(size=12, weight="bold"), command=lambda: self.switch("DESCARGAR")).pack(side="left", padx=5, pady=5)
        ctk.CTkButton(bar, text="  IMPORTAR .JAR", image=self.app.ico["import"], compound="left", width=148, height=34, corner_radius=17, fg_color="transparent", hover_color=P["elev"], font=ctk.CTkFont(size=12, weight="bold"), command=self.imp).pack(side="left", padx=5, pady=5)

        self.content = ctk.CTkFrame(self.app.body, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=36, pady=(0, 4))
        self.render_installed() if self.tab == "INSTALADOS" else self.render_store()

    def switch(self, t): self.tab = t; self.page = 0; self.build()

    def imp(self):
        fs = filedialog.askopenfilenames(filetypes=[("JAR", "*.jar")])
        if not fs: return
        d = os.path.join(self.srv["path"], self.folder); os.makedirs(d, exist_ok=True)
        for f in fs: shutil.copy2(f, os.path.join(d, os.path.basename(f)))
        self.build()

    def render_installed(self):
        act = os.path.join(self.srv["path"], self.folder); dis = os.path.join(self.srv["path"], f"disabled-{self.folder}")
        items = []
        if os.path.isdir(act): items += [(f, os.path.join(act, f), True) for f in sorted(os.listdir(act), key=str.lower) if f.endswith(".jar")]
        if os.path.isdir(dis): items += [(f, os.path.join(dis, f), False) for f in sorted(os.listdir(dis), key=str.lower) if f.endswith(".jar")]
        pages = max(1, math.ceil(len(items) / self.per_page))
        self.page = max(0, min(self.page, pages - 1))
        chunk = items[self.page * self.per_page : (self.page + 1) * self.per_page]

        top_info = ctk.CTkFrame(self.content, fg_color="transparent"); top_info.pack(fill="x", pady=(2, 4))
        ctk.CTkLabel(top_info, text=f"{self.folder.capitalize()} instalados: {len(items)}  •  Página {self.page+1} de {pages}", text_color=P["mut"], font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=8)
        if pages > 1:
            navp = ctk.CTkFrame(top_info, fg_color="transparent"); navp.pack(side="right", padx=8)
            ctk.CTkButton(navp, text="< Anterior", width=90, height=28, corner_radius=14, fg_color=P["card"], hover_color=P["purp"], state="normal" if self.page>0 else "disabled", command=lambda: (setattr(self, "page", self.page-1), self.build())).pack(side="left", padx=3)
            ctk.CTkButton(navp, text="Siguiente >", width=90, height=28, corner_radius=14, fg_color=P["card"], hover_color=P["purp"], state="normal" if self.page<pages-1 else "disabled", command=lambda: (setattr(self, "page", self.page+1), self.build())).pack(side="left", padx=3)

        grid = ctk.CTkScrollableFrame(self.content, fg_color="transparent", scrollbar_button_color="#2D2B45", scrollbar_button_hover_color="#6E11B0"); grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure((0, 1), weight=1, uniform="col")
        lbls = []
        for i, (nm, full, en) in enumerate(chunk):
            card = ctk.CTkFrame(grid, fg_color=P["card"], corner_radius=16, border_width=1, border_color=P["bdr"], height=64)
            card.grid(row=i//2, column=i%2, padx=6, pady=5, sticky="ew"); card.pack_propagate(False)
            ilbl = ctk.CTkLabel(card, text="", image=self.def_ico, width=42, height=42); ilbl.pack(side="left", padx=(12, 10))
            lbls.append((ilbl, full))
            inf = ctk.CTkFrame(card, fg_color="transparent"); inf.pack(side="left", fill="both", expand=True, pady=10)
            ctk.CTkLabel(inf, text=nm[:30], font=ctk.CTkFont(size=12, weight="bold"), text_color=P["txt"] if en else P["mut"]).pack(anchor="w")
            ctk.CTkLabel(inf, text="● Activo" if en else "○ Desactivado", font=ctk.CTkFont(size=10, weight="bold"), text_color="#C084FC" if en else P["mut"]).pack(anchor="w")
            ctk.CTkButton(card, text="", image=self.app.ico["trash"], width=30, height=28, corner_radius=14, fg_color=P["red"], hover_color=P["red_l"], command=lambda p=full: (os.remove(p), self.build())).pack(side="right", padx=(4, 10))
            ctk.CTkButton(card, text="ON" if en else "OFF", width=46, height=28, corner_radius=14, fg_color=P["purp"] if en else P["elev"], hover_color=P["purp_l"], text_color="#FFFFFF", font=ctk.CTkFont(size=11, weight="bold"), command=lambda n=nm, e=en: self.tog(n, e)).pack(side="right", padx=3)

        def load_parallel():
            def one(pair):
                ilbl, fp = pair
                if not ilbl.winfo_exists(): return
                icp = resolve_jar_icon(fp)
                if icp:
                    img = ctk.CTkImage(Image.open(icp), size=(40, 40))
                    self.app.after(0, lambda l=ilbl, im=img: l.configure(image=im) if l.winfo_exists() else None)
            with ThreadPoolExecutor(max_workers=12) as ex: ex.map(one, lbls)
        threading.Thread(target=load_parallel, daemon=True).start()

    def tog(self, nm, en):
        b = self.srv["path"]; s = os.path.join(b, self.folder if en else f"disabled-{self.folder}"); d = os.path.join(b, f"disabled-{self.folder}" if en else self.folder); os.makedirs(d, exist_ok=True)
        shutil.move(os.path.join(s, nm), os.path.join(d, nm)); self.build()
    def render_store(self):
        srow = ctk.CTkFrame(self.content, fg_color="transparent"); srow.pack(fill="x", padx=12, pady=(4, 6))
        opt = ModernDropdown(srow, values=["Modrinth", "CurseForge", "Ambos"], width=140, height=36, corner_radius=18, fg_color=P["card"], button_color=P["purp"], font=ctk.CTkFont(weight="bold"), command=lambda v: setattr(self, "src", v))
        opt.set(self.src); opt.pack(side="left", padx=(0, 8))
        self.q = ctk.CTkEntry(srow, placeholder_text=f"Buscar {self.folder} para {self.loader} {self.ver} en Modrinth o CurseForge...", height=36, corner_radius=18, fg_color=P["card"], border_width=1, border_color=P["bdr"])
        self.q.pack(side="left", fill="x", expand=True, padx=(0, 8)); self.q.bind("<Return>", lambda e: self.do_search())
        ctk.CTkButton(srow, text="BUSCAR", width=105, height=36, corner_radius=18, fg_color=P["red"], hover_color=P["red_l"], font=ctk.CTkFont(weight="bold"), command=self.do_search).pack(side="right")
        self.st_lbl = ctk.CTkLabel(self.content, text="", text_color=P["mut"]); self.st_lbl.pack()
        self.res_grid = ctk.CTkScrollableFrame(self.content, fg_color="transparent", scrollbar_button_color="#2D2B45", scrollbar_button_hover_color="#6E11B0"); self.res_grid.pack(fill="both", expand=True)
        self.res_grid.grid_columnconfigure((0, 1), weight=1, uniform="col")
        self.do_search()

    def do_search(self):
        for w in self.res_grid.winfo_children(): w.destroy()
        self.st_lbl.configure(text=f"Buscando en {self.src}...", text_color="#C084FC")
        q = self.q.get().strip(); src = self.src
        def wk():
            try:
                hits = search_addons(q, self.kind, self.loader, self.ver, src)[:12]
                def ui():
                    if not self.res_grid.winfo_exists(): return
                    self.st_lbl.configure(text=f"Mostrando {len(hits)} mejores resultados ({src})", text_color=P["mut"]); ilbls = []
                    for i, it in enumerate(hits):
                        card = ctk.CTkFrame(self.res_grid, fg_color=P["card"], corner_radius=16, border_width=1, border_color=P["bdr"], height=64)
                        card.grid(row=i//2, column=i%2, padx=6, pady=5, sticky="ew"); card.pack_propagate(False)
                        il = ctk.CTkLabel(card, text="", image=self.def_ico, width=42, height=42); il.pack(side="left", padx=(12, 10)); ilbls.append((il, it))
                        tx = ctk.CTkFrame(card, fg_color="transparent"); tx.pack(side="left", fill="both", expand=True, pady=10)
                        bcol = "#F87171" if it["source"]=="CurseForge" else "#C084FC"
                        ctk.CTkLabel(tx, text=f"{it['title'][:24]}  •  {it['source']}", font=ctk.CTkFont(size=12, weight="bold"), text_color=bcol).pack(anchor="w")
                        ctk.CTkLabel(tx, text=(it["desc"] or "")[:42], font=ctk.CTkFont(size=10), text_color=P["mut"]).pack(anchor="w")
                        btn = ctk.CTkButton(card, text="INSTALAR", width=86, height=30, corner_radius=15, fg_color=P["purp"], hover_color=P["purp_l"], text_color="#FFFFFF", font=ctk.CTkFont(size=11, weight="bold"))
                        btn.configure(command=lambda x=it, b=btn: self.dl(x, b)); btn.pack(side="right", padx=10)
                    def load_thumbs():
                        def one(pair):
                            il, it = pair
                            if not il.winfo_exists(): return
                            p = fetch_icon_file(it["source"]+it["id"], it["icon_url"])
                            if p:
                                im = ctk.CTkImage(Image.open(p), size=(40, 40))
                                self.app.after(0, lambda l=il, m=im: l.configure(image=m) if l.winfo_exists() else None)
                        with ThreadPoolExecutor(max_workers=12) as ex: ex.map(one, ilbls)
                    threading.Thread(target=load_thumbs, daemon=True).start()
                self.app.after(0, ui)
            except Exception as e: self.app.after(0, lambda: self.st_lbl.configure(text=f"Error: {e}", text_color="#F87171"))
        threading.Thread(target=wk, daemon=True).start()

    def dl(self, item, btn):
        btn.configure(text="...", state="disabled")
        def wk():
            try:
                download_addon(item, os.path.join(self.srv["path"], self.folder), self.loader, self.ver)
                self.app.after(0, lambda: btn.configure(text="LISTO", fg_color=P["elev"], text_color="#C084FC"))
            except Exception as e:
                self.app.after(0, lambda: (btn.configure(text="ERROR", fg_color=P["red"], state="normal"), messagebox.showerror(APP_NAME, str(e))))
        threading.Thread(target=wk, daemon=True).start()

class CoreSwitchDialog(ctk.CTkToplevel):
    def __init__(self, master, srv, on_done):
        super().__init__(master); self.srv = srv; self.on_done = on_done
        self.overrideredirect(True)
        chroma = "#FF00FF"
        self.configure(fg_color=chroma)
        try: self.wm_attributes("-transparentcolor", chroma)
        except Exception: pass
        w, h = 540, 360
        self.geometry(f"{w}x{h}+{(self.winfo_screenwidth()-w)//2}+{(self.winfo_screenheight()-h)//2}")
        self.attributes("-topmost", True); self.grab_set()
        card = ctk.CTkFrame(self, fg_color="#1E1C2E", bg_color=chroma, corner_radius=26, border_width=2, border_color="#9333EA")
        card.pack(fill="both", expand=True, padx=4, pady=4)
        hdr = ctk.CTkFrame(card, fg_color="transparent"); hdr.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(hdr, text="Cambiar núcleo del servidor", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        ctk.CTkButton(hdr, text="✕", width=30, height=30, corner_radius=15, fg_color="#28263E", hover_color="#DC2626", font=ctk.CTkFont(size=12, weight="bold"), command=self.destroy).pack(side="right")
        grid = ctk.CTkFrame(card, fg_color="transparent"); grid.pack(pady=6)
        self.sel = ctk.StringVar(value=srv.get("type", "Arclight"))
        for i, name in enumerate(["Arclight", "Paper", "Purpur", "Forge", "NeoForge", "Fabric", "Quilt", "Vanilla", "Spigot"]):
            ctk.CTkRadioButton(grid, text=name, variable=self.sel, value=name, fg_color=P["purp_l"], font=ctk.CTkFont(size=12, weight="bold")).grid(row=i//3, column=i%3, padx=16, pady=8)
        self.ver = ctk.CTkEntry(card, width=220, height=36, corner_radius=18, fg_color=P["elev"], border_width=1, border_color=P["bdr"], justify="center")
        self.ver.insert(0, srv.get("mc_version", "1.20.1")); self.ver.pack(pady=8)
        self.lbl = ctk.CTkLabel(card, text="", text_color=P["mut"]); self.lbl.pack()
        ctk.CTkButton(card, text="INSTALAR Y CAMBIAR", width=190, height=38, corner_radius=19, fg_color=P["purp"], hover_color=P["purp_l"], font=ctk.CTkFont(weight="bold"), command=self.apply).pack(pady=(6, 16))

    def apply(self):
        st = self.sel.get(); v = self.ver.get().strip() or "1.20.1"
        self.lbl.configure(text=f"Instalando {st} {v}...", text_color="#C084FC")
        def wk():
            try:
                install_core(st, v, self.srv["path"])
                self.srv["type"] = st; self.srv["mc_version"] = v; self.srv["jar"] = "server.jar"
                self.after(0, lambda: (self.on_done(), self.destroy()))
            except Exception as e: self.after(0, lambda: self.lbl.configure(text=f"Error: {e}", text_color="#F87171"))
        threading.Thread(target=wk, daemon=True).start()
