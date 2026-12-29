from modern_ui import ModernDropdown
import os, time, threading
from modern_ui import messagebox
import customtkinter as ctk
from core import APP_NAME, DATA_DIR, search_modrinth, download_modrinth_project, download_server_core

class CreateServerModal(ctk.CTkToplevel):
    def __init__(self, master, on_created):
        super().__init__(master)
        self.on_created = on_created
        self.title("Crear Nuevo Servidor")
        self.geometry("460x400")
        self.configure(fg_color="#130F17")
        self.grab_set()
        ctk.CTkLabel(self, text="Crear Nueva Instancia", font=ctk.CTkFont(size=19, weight="bold"), text_color="#10B981").pack(pady=(18, 12))
        self.e_name = ctk.CTkEntry(self, placeholder_text="Nombre (ej: ValleTrebol)", width=360, height=36, fg_color="#251E2E", border_width=0); self.e_name.pack(pady=6)
        self.opt_type = ModernDropdown(self, values=["Arclight", "Paper", "Purpur", "Vanilla"], width=360, height=36, fg_color="#251E2E", button_color="#EF4444"); self.opt_type.pack(pady=6)
        self.e_ver = ctk.CTkEntry(self, placeholder_text="Version MC (ej: 1.20.1)", width=360, height=36, fg_color="#251E2E", border_width=0); self.e_ver.insert(0, "1.20.1"); self.e_ver.pack(pady=6)
        self.e_ram = ctk.CTkEntry(self, placeholder_text="RAM en GB (ej: 6)", width=360, height=36, fg_color="#251E2E", border_width=0); self.e_ram.insert(0, "6"); self.e_ram.pack(pady=6)
        self.lbl_status = ctk.CTkLabel(self, text="Listo para instalar", text_color="#94A3B8"); self.lbl_status.pack(pady=8)
        self.btn_go = ctk.CTkButton(self, text="Crear e Instalar", width=210, height=38, fg_color="#10B981", hover_color="#059669", text_color="#052E16", font=ctk.CTkFont(weight="bold"), command=self._start_create); self.btn_go.pack(pady=8)

    def _start_create(self):
        name = self.e_name.get().strip() or f"Server_{int(time.time())}"
        stype = self.opt_type.get(); ver = self.e_ver.get().strip() or "1.20.1"
        try: ram = int(self.e_ram.get().strip())
        except ValueError: ram = 4
        dest = os.path.join(DATA_DIR, "servers", name)
        self.btn_go.configure(state="disabled")
        self.lbl_status.configure(text=f"Descargando {stype} {ver}...", text_color="#10B981")
        def worker():
            try:
                download_server_core(stype, ver, dest)
                j17 = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "java", "oracle-java17", "bin", "java.exe")
                srv = {"id": str(int(time.time()*1000)), "name": name, "path": dest, "type": stype, "mc_version": ver, "jar": "server.jar", "java": j17 if os.path.isfile(j17) else "java", "ram": ram, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"}
                self.after(0, lambda: (self.on_created(srv), self.destroy()))
            except Exception as e:
                self.after(0, lambda: (self.lbl_status.configure(text=f"Error: {e}", text_color="#EF4444"), self.btn_go.configure(state="normal")))
        threading.Thread(target=worker, daemon=True).start()
class ModrinthModal(ctk.CTkToplevel):
    def __init__(self, master, server_obj, folder, on_installed):
        super().__init__(master)
        self.srv = server_obj; self.folder = folder; self.on_installed = on_installed
        self.kind = "plugin" if folder == "plugins" else "mod"
        self.loader = "paper" if folder == "plugins" else "forge"
        self.mc_ver = self.srv.get("mc_version", "1.20.1")
        self.title(f"Modrinth - {folder.capitalize()} ({self.mc_ver})")
        self.geometry("740x560"); self.configure(fg_color="#130F17"); self.grab_set()
        top = ctk.CTkFrame(self, fg_color="transparent"); top.pack(fill="x", padx=16, pady=(14, 8))
        self.q_ent = ctk.CTkEntry(top, placeholder_text=f"Buscar {folder} ({self.loader} {self.mc_ver})...", height=36, fg_color="#251E2E", border_width=0)
        self.q_ent.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.q_ent.bind("<Return>", lambda e: self._run_search())
        ctk.CTkButton(top, text="Buscar", width=95, height=36, fg_color="#EF4444", hover_color="#DC2626", font=ctk.CTkFont(weight="bold"), command=self._run_search).pack(side="right")
        self.lbl_info = ctk.CTkLabel(self, text="Cargando...", text_color="#94A3B8"); self.lbl_info.pack(anchor="w", padx=18)
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="#09070B"); self.scroll.pack(fill="both", expand=True, padx=16, pady=(6, 14))
        self._run_search()

    def _run_search(self):
        for w in self.scroll.winfo_children(): w.destroy()
        q = self.q_ent.get().strip()
        self.lbl_info.configure(text="Buscando en Modrinth...", text_color="#10B981")
        def worker():
            try:
                hits = search_modrinth(q, kind=self.kind, loader=self.loader, mc_ver=self.mc_ver)
                def render():
                    self.lbl_info.configure(text=f"Resultados: {len(hits)} ({self.loader} {self.mc_ver})", text_color="#94A3B8")
                    for h in hits:
                        row = ctk.CTkFrame(self.scroll, fg_color="#1C1622", corner_radius=10); row.pack(fill="x", padx=6, pady=4)
                        box = ctk.CTkFrame(row, fg_color="transparent"); box.pack(side="left", fill="both", expand=True, padx=12, pady=8)
                        ctk.CTkLabel(box, text=f"{h['title']} (by {h.get('author', '?')})", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
                        ctk.CTkLabel(box, text=(h.get("description") or "")[:85], font=ctk.CTkFont(size=11), text_color="#94A3B8").pack(anchor="w")
                        btn = ctk.CTkButton(row, text="Instalar", width=95, height=32, fg_color="#10B981", hover_color="#059669", text_color="#052E16", font=ctk.CTkFont(weight="bold"))
                        btn.configure(command=lambda pid=h["project_id"], b=btn: self._install(pid, b))
                        btn.pack(side="right", padx=12)
                self.after(0, render)
            except Exception as e:
                self.after(0, lambda: self.lbl_info.configure(text=f"Error: {e}", text_color="#EF4444"))
        threading.Thread(target=worker, daemon=True).start()

    def _install(self, pid, btn):
        btn.configure(text="Bajando...", state="disabled")
        dest = os.path.join(self.srv["path"], self.folder)
        def worker():
            try:
                download_modrinth_project(pid, dest, loader=self.loader, mc_ver=self.mc_ver)
                self.after(0, lambda: (btn.configure(text="Instalado", fg_color="#251E2E", text_color="#10B981"), self.on_installed()))
            except Exception as e:
                self.after(0, lambda: (btn.configure(text="Error", fg_color="#EF4444", state="normal"), messagebox.showerror(APP_NAME, str(e))))
        threading.Thread(target=worker, daemon=True).start()
