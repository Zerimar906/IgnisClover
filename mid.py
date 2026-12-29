from modern_ui import messagebox
    def view_console(self):
        self.clear_body(); s = self.srv
        self.banner.configure(text=f"Gestor de servidores: '{s['name']}'", fg_color=P["red"])
        self.lbl_crumb.configure(text=f"  Inicio  ›  {s['name']}  ›  Iniciar")
        pill = ctk.CTkFrame(self.body, fg_color=P["card"], corner_radius=24, border_width=1, border_color=P["bdr"]); pill.pack(pady=(12, 8))
        ctk.CTkLabel(pill, text=f"  {s['name']}", font=ctk.CTkFont(size=15, weight="bold")).grid(row=0, column=0, padx=(18, 24), pady=(8, 0), sticky="w")
        self.btn_ip = ctk.CTkButton(pill, text=f"> {self.playit_ip or 'localhost:25565'}", height=20, fg_color="transparent", hover_color=P["elev"], text_color="#C084FC", font=ctk.CTkFont(size=11, weight="bold"), command=self.copy_ip)
        self.btn_ip.grid(row=1, column=0, padx=(14, 24), pady=(0, 8), sticky="w")
        ctk.CTkLabel(pill, text=f"{s['type'].lower()}\n{s.get('mc_version','1.20.1')}", text_color=P["mut"], font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=1, rowspan=2, padx=(12, 20))

        mrow = ctk.CTkFrame(self.body, fg_color="transparent"); mrow.pack(fill="x", padx=24, pady=4); mrow.grid_columnconfigure((0, 2), weight=1); mrow.grid_columnconfigure(1, weight=2)
        c1 = ctk.CTkFrame(mrow, fg_color=P["card"], corner_radius=14, border_width=1, border_color=P["bdr"]); c1.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        ctk.CTkLabel(c1, text="tiempo de actividad", text_color=P["mut"], font=ctk.CTkFont(size=11, slant="italic")).pack(pady=(8, 0))
        self.lbl_up = ctk.CTkLabel(c1, text="00:00:00:00", font=ctk.CTkFont(size=14, weight="bold")); self.lbl_up.pack()
        ctk.CTkLabel(c1, text="capacidad\n0 / 10", text_color=P["mut"], font=ctk.CTkFont(size=11, slant="italic")).pack(pady=(4, 8))
        c2 = ctk.CTkFrame(mrow, fg_color=P["card"], corner_radius=14, border_width=1, border_color=P["bdr"]); c2.grid(row=0, column=1, sticky="nsew", padx=6)
        ctk.CTkLabel(c2, text="jugadores conectados", text_color=P["mut"], font=ctk.CTkFont(size=11, slant="italic")).pack(pady=(8, 16))
        ctk.CTkLabel(c2, text="*silencio*", text_color=P["mut"], font=ctk.CTkFont(size=12, slant="italic")).pack()
        c3 = ctk.CTkFrame(mrow, fg_color=P["card"], corner_radius=14, border_width=1, border_color=P["bdr"]); c3.grid(row=0, column=2, sticky="nsew", padx=(6, 0))
        r_cpu = ctk.CTkFrame(c3, fg_color="transparent"); r_cpu.pack(fill="x", padx=14, pady=(10, 4))
        self.bar_cpu = ctk.CTkProgressBar(r_cpu, progress_color=P["purp_l"], fg_color=P["elev"], height=8); self.bar_cpu.set(0); self.bar_cpu.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.lbl_cpu = ctk.CTkLabel(r_cpu, text="0 %\nCPU", font=ctk.CTkFont(size=11, weight="bold"), text_color="#C084FC"); self.lbl_cpu.pack(side="right")
        r_ram = ctk.CTkFrame(c3, fg_color="transparent"); r_ram.pack(fill="x", padx=14, pady=(4, 10))
        self.bar_ram = ctk.CTkProgressBar(r_ram, progress_color=P["red_l"], fg_color=P["elev"], height=8); self.bar_ram.set(0); self.bar_ram.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.lbl_ram = ctk.CTkLabel(r_ram, text="0 %\nRAM", font=ctk.CTkFont(size=11, weight="bold"), text_color="#F87171"); self.lbl_ram.pack(side="right")

        cbox = ctk.CTkFrame(self.body, fg_color="#11101B", corner_radius=14, border_width=1, border_color=P["bdr"]); cbox.pack(fill="both", expand=True, padx=24, pady=(6, 4))
        self.con = ctk.CTkTextbox(cbox, fg_color="transparent", text_color="#E2E8F0", font=ctk.CTkFont(family="Consolas", size=12), wrap="word"); self.con.pack(fill="both", expand=True, padx=10, pady=10)
        self.con.tag_config("TS", background="#2B2942", foreground="#C4B5FD")
        self.con.tag_config("INFO", background="#6E11B0", foreground="#FFFFFF")
        self.con.tag_config("WARN", background="#B45309", foreground="#FEF3C7")
        self.con.tag_config("ERR", background="#9F0712", foreground="#FFFFFF")
        self.con.tag_config("INIT", background="#0369A1", foreground="#FFFFFF")
        self.con.tag_config("CMD", background="#BE185D", foreground="#FFFFFF")
        for ts, lvl, msg in self.logs_cache[-300:]: self._write_line(ts, lvl, msg)
        self.con.configure(state="disabled")

        self.btn_big_start = ctk.CTkButton(cbox, text="   INICIAR", image=self.ico["play"], compound="left", width=210, height=42, corner_radius=21, fg_color=P["card"], hover_color=P["purp"], border_width=1, border_color=P["bdr"], font=ctk.CTkFont(size=13, weight="bold"), command=self.start_srv); self.bind_zoom(self.btn_big_start)
        self.mini_ctrl = ctk.CTkFrame(cbox, fg_color=P["card"], corner_radius=16, border_width=1, border_color=P["bdr"])
        ctk.CTkButton(self.mini_ctrl, text="", image=self.ico["restart"], width=32, height=28, fg_color="transparent", hover_color=P["elev"], command=self.restart_srv).pack(side="left", padx=3, pady=3)
        ctk.CTkButton(self.mini_ctrl, text="", image=self.ico["stop"], width=32, height=28, fg_color=P["red"], hover_color=P["red_l"], command=self.stop_srv).pack(side="left", padx=3, pady=3)
        cmd_row = ctk.CTkFrame(self.body, fg_color="transparent"); cmd_row.pack(fill="x", padx=24, pady=(2, 4))
        self.ent_cmd = ctk.CTkEntry(cmd_row, placeholder_text=">>  introduce el comando...", height=36, corner_radius=18, fg_color=P["card"], border_width=1, border_color=P["bdr"]); self.ent_cmd.pack(fill="x"); self.ent_cmd.bind("<Return>", lambda e: self.send_cmd())
        if self.running: self.mini_ctrl.place(relx=0.985, rely=0.03, anchor="ne")
        else: self.btn_big_start.place(relx=0.5, rely=0.5, anchor="center")

    def _write_line(self, ts, lvl, msg):
        tag = "ERR" if lvl=="ERROR" else ("WARN" if lvl=="WARN" else ("INIT" if lvl=="INIT" else ("CMD" if lvl=="CMD" else "INFO")))
        self.con.insert("end", f" {ts} ", "TS"); self.con.insert("end", " "); self.con.insert("end", f" {lvl:<5} ", tag); self.con.insert("end", f"  {msg}")

    def copy_ip(self):
        ip = self.playit_ip or "localhost:25565"; self.clipboard_clear(); self.clipboard_append(ip)
        self.btn_ip.configure(text=f"> Copiado: {ip}"); self.after(2000, lambda: self.btn_ip.configure(text=f"> {self.playit_ip or 'localhost:25565'}"))

    def log(self, line):
        clean = ANSI_RE.sub("", line); ts = datetime.now().strftime("%I:%M:%S %p")
        lvl = "WARN" if "WARN" in clean else ("ERROR" if "ERROR" in clean else ("INIT" if "IgnisClover" in clean else ("CMD" if clean.startswith(">>") else "INFO")))
        self.logs_cache.append((ts, lvl, clean))
        if hasattr(self, "con") and self.con.winfo_exists():
            self.con.configure(state="normal"); self._write_line(ts, lvl, clean); self.con.see("end"); self.con.configure(state="disabled")
    def start_srv(self):
        if self.running or not self.srv: return
        jp = os.path.join(self.srv["path"], self.srv["jar"])
        if not os.path.isfile(jp): messagebox.showerror(APP_NAME, f"No existe {jp}"); return
        lk = os.path.join(self.srv["path"], "world", "session.lock")
        if os.path.isfile(lk):
            try: os.remove(lk)
            except Exception: pass
        self.btn_big_start.place_forget(); self.mini_ctrl.place(relx=0.985, rely=0.03, anchor="ne")
        ram = self.srv.get("ram", 4); flg = [x for x in self.srv.get("flags", "").split(" ") if x]
        cmd = [self.srv["java"], f"-Xms{max(1,ram//2)}G", f"-Xmx{ram}G"] + flg + ["-jar", self.srv["jar"], "nogui"]
        self.log(f"[IgnisClover] Launching '{self.srv['name']}', please wait...\n")
        try:
            self.proc = subprocess.Popen(cmd, cwd=self.srv["path"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            self.ps = psutil.Process(self.proc.pid); self.running = True; self.t0 = time.time(); threading.Thread(target=self.read_out, daemon=True).start()
        except Exception as e: messagebox.showerror(APP_NAME, str(e))

    def read_out(self):
        try:
            for l in self.proc.stdout: self.after(0, self.log, l)
        except Exception: pass
        finally: self.after(0, self.on_exit)

    def on_exit(self):
        rst = getattr(self, "_rst", False); self._rst = False; self.running = False; self.proc = None; self.ps = None; self.t0 = None
        if hasattr(self, "mini_ctrl") and self.mini_ctrl.winfo_exists(): self.mini_ctrl.place_forget(); self.btn_big_start.place(relx=0.5, rely=0.5, anchor="center")
        self.log("[IgnisClover] Servidor detenido.\n")
        if rst: self.after(1000, self.start_srv)

    def send_raw(self, c):
        if self.running and self.proc:
            try: self.proc.stdin.write(c + "\n"); self.proc.stdin.flush(); self.log(f">> {c}\n")
            except Exception as e: self.log(f"Error: {e}\n")

    def send_cmd(self):
        c = self.ent_cmd.get().strip()
        if c: self.ent_cmd.delete(0, "end"); self.send_raw(c)

    def stop_srv(self): self.send_raw("stop")
    def restart_srv(self):
        if self.running: self._rst = True; self.stop_srv()

    def tick(self):
        if self.running and self.ps and hasattr(self, "lbl_up") and self.lbl_up.winfo_exists():
            try:
                mb = self.ps.memory_info().rss / (1024*1024); max_mb = self.srv.get("ram", 6) * 1024
                cpu = min(100.0, self.ps.cpu_percent(None) / max(1, psutil.cpu_count())); ram_p = min(100.0, (mb / max_mb) * 100)
                el = int(time.time() - self.t0); d, r = divmod(el, 86400); h, r = divmod(r, 3600); m, s = divmod(r, 60)
                self.lbl_up.configure(text=f"{d:02d}:{h:02d}:{m:02d}:{s:02d}")
                self.bar_cpu.set(cpu / 100.0); self.lbl_cpu.configure(text=f"{cpu:.1f} %\nCPU")
                self.bar_ram.set(ram_p / 100.0); self.lbl_ram.configure(text=f"{ram_p:.1f} %\nRAM")
            except Exception: pass
        self.after(1200, self.tick)

