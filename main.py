# -*- coding: utf-8 -*-
"""
GAMEAI OPTIMIZER UNIVERSAL - MVP
Monitoramento externo de jogos e hardware no Windows.
"""
import os
import sys
import time
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

try:
    import psutil
except Exception:
    psutil = None

APP_NAME = "GAMEAI OPTIMIZER UNIVERSAL"
VERSION = "0.3.0"

# Lista auxiliar; a detecção principal não depende exclusivamente dela.
GAME_HINTS = (
    "game", "shipping", "win64", "win32", "client", "launcher",
    "gta", "valorant", "fortnite", "eldenring", "cyberpunk",
    "readyornot", "bodycam", "arcraiders", "sons of the forest",
    "r5apex", "cs2", "counter-strike", "witcher", "farcry",
    "assassinscreed", "starfield", "helldivers", "minecraft",
    "rpcs3", "pcsx2", "yuzu", "ryujinx"
)
IGNORE_HINTS = (
    "crash", "report", "helper", "overlay", "anticheat",
    "redist", "uninstall", "setup", "updater", "benchmark"
)

def fmt_bytes(value):
    value = float(value or 0)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"

def is_likely_game(proc):
    try:
        name = (proc.info.get("name") or "").lower()
        exe = (proc.info.get("exe") or "").lower()
        cmd = " ".join(proc.info.get("cmdline") or []).lower()
        combined = f"{name} {exe} {cmd}"
        if not name or any(x in combined for x in IGNORE_HINTS):
            return False
        if any(x in combined for x in GAME_HINTS):
            return True
        # Heurística conservadora: executáveis em pastas comuns de jogos.
        return any(x in exe for x in (
            r"\steamapps\common\\", r"\epic games\\",
            r"\ xboxgames\\", r"\gog galaxy\games\\"
        ))
    except (psutil.AccessDenied, psutil.NoSuchProcess, AttributeError):
        return False

class GameAIApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} - v{VERSION}")
        self.root.geometry("940x650")
        self.root.minsize(820, 580)
        self.root.configure(bg="#10151f")
        self.running = True
        self.last_games = []
        self._build_ui()
        self.refresh()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#182231", foreground="#e7edf5",
                        fieldbackground="#182231", rowheight=27, borderwidth=0)
        style.configure("Treeview.Heading", background="#243449",
                        foreground="#ffffff", font=("Segoe UI", 9, "bold"))
        style.configure("TProgressbar", troughcolor="#243449",
                        background="#28c7a5", bordercolor="#243449")
        header = tk.Frame(self.root, bg="#10151f")
        header.pack(fill="x", padx=24, pady=(20, 8))
        tk.Label(header, text="GAMEAI", fg="#35d6b0", bg="#10151f",
                 font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(header, text=" OPTIMIZER UNIVERSAL", fg="#f1f5fa",
                 bg="#10151f", font=("Segoe UI", 18, "bold")).pack(side="left", pady=(7,0))
        tk.Label(self.root, text="Monitoramento inteligente de jogos e hardware",
                 fg="#9aabc0", bg="#10151f", font=("Segoe UI", 10)).pack(anchor="w", padx=27)

        self.status = tk.Label(self.root, text="● MONITORAMENTO ATIVO",
                               fg="#35d6b0", bg="#10151f",
                               font=("Segoe UI", 10, "bold"))
        self.status.pack(anchor="w", padx=27, pady=(14, 8))

        cards = tk.Frame(self.root, bg="#10151f")
        cards.pack(fill="x", padx=20)
        self.metric_vars = {}
        metrics = [("cpu", "CPU"), ("ram", "MEMÓRIA RAM"),
                   ("disk", "DISCO"), ("gamecpu", "CPU DO JOGO")]
        for key, label in metrics:
            card = tk.Frame(cards, bg="#1a2636", padx=15, pady=12)
            card.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(card, text=label, bg="#1a2636", fg="#91a5bd",
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            var = tk.StringVar(value="--")
            self.metric_vars[key] = var
            tk.Label(card, textvariable=var, bg="#1a2636", fg="#ffffff",
                     font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(5,0))

        section = tk.Frame(self.root, bg="#10151f")
        section.pack(fill="x", padx=26, pady=(20, 8))
        tk.Label(section, text="JOGOS DETECTADOS", fg="#f1f5fa", bg="#10151f",
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self.game_count = tk.Label(section, text="0", fg="#35d6b0", bg="#10151f",
                                   font=("Segoe UI", 11, "bold"))
        self.game_count.pack(side="left", padx=10)

        table_frame = tk.Frame(self.root, bg="#10151f")
        table_frame.pack(fill="both", expand=True, padx=25)
        self.tree = ttk.Treeview(table_frame, columns=("pid", "name", "cpu", "memory"),
                                 show="headings", height=8)
        for col, label, width in (
            ("pid", "PID", 80), ("name", "PROCESSO / JOGO", 440),
            ("cpu", "CPU %", 120), ("memory", "MEMÓRIA", 150)
        ):
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor="w" if col == "name" else "center")
        self.tree.pack(fill="both", expand=True)

        self.selected_game = tk.StringVar(value="Nenhum jogo identificado")
        tk.Label(self.root, textvariable=self.selected_game, fg="#35d6b0",
                 bg="#10151f", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=27, pady=(12, 2))
        self.advice = tk.StringVar(value="Abra um jogo para iniciar a análise automática.")
        tk.Label(self.root, textvariable=self.advice, fg="#aebed0", bg="#10151f",
                 font=("Segoe UI", 9), wraplength=880, justify="left").pack(anchor="w", padx=27)

        footer = tk.Frame(self.root, bg="#10151f")
        footer.pack(fill="x", padx=25, pady=16)
        tk.Button(footer, text="ATUALIZAR AGORA", command=self.refresh,
                  bg="#1e9f85", fg="white", activebackground="#28c7a5",
                  relief="flat", padx=16, pady=8, font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Label(footer, text=f"v{VERSION}  |  Windows 10/11 64 bits",
                 fg="#667b93", bg="#10151f", font=("Segoe UI", 8)).pack(side="right")

    def refresh(self):
        if not psutil:
            self.advice.set("Biblioteca de monitoramento indisponível. Recompile com requirements.txt.")
            return
        try:
            cpu = psutil.cpu_percent(interval=0.15)
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage(os.environ.get("SystemDrive", "C:") + "\\")
            self.metric_vars["cpu"].set(f"{cpu:.0f}%")
            self.metric_vars["ram"].set(f"{mem.percent:.0f}%")
            self.metric_vars["disk"].set(f"{disk.percent:.0f}%")
            self.metric_vars["gamecpu"].set("--")

            found = []
            for proc in psutil.process_iter(["pid", "name", "exe", "cmdline", "memory_info"]):
                if is_likely_game(proc):
                    try:
                        proc.cpu_percent(None)
                        found.append(proc)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass

            rows = []
            for proc in found:
                try:
                    info = proc.info
                    cpu_pct = proc.cpu_percent(None)
                    mem_info = info.get("memory_info")
                    mem_text = fmt_bytes(mem_info.rss if mem_info else 0)
                    rows.append((info["pid"], info.get("name") or "Processo",
                                 cpu_pct, mem_text))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            for item in self.tree.get_children():
                self.tree.delete(item)
            rows.sort(key=lambda x: x[2], reverse=True)
            for pid, name, cpu_pct, mem_text in rows:
                self.tree.insert("", "end", values=(pid, name, f"{cpu_pct:.1f}%", mem_text))
            self.game_count.config(text=str(len(rows)))

            if rows:
                pid, name, cpu_pct, mem_text = rows[0]
                self.metric_vars["gamecpu"].set(f"{cpu_pct:.1f}%")
                self.selected_game.set(f"JOGO PRINCIPAL: {name}  |  PID: {pid}")
                if cpu > 90:
                    msg = "Uso total de CPU muito alto. Verifique processos em segundo plano e limite de FPS."
                elif mem.percent > 90:
                    msg = "Memória RAM quase esgotada. Feche programas desnecessários antes de jogar."
                else:
                    msg = "Jogo detectado. Monitoramento externo ativo; nenhum ajuste será aplicado sem sua autorização."
                self.advice.set(msg)
            else:
                self.selected_game.set("Nenhum jogo identificado")
                self.advice.set("Abra um jogo. A detecção é automática, mas alguns títulos podem exigir inclusão de uma regra de identificação.")
        except Exception as exc:
            self.advice.set(f"Falha no monitoramento: {exc}")
        if self.running:
            self.root.after(1800, self.refresh)

    def close(self):
        self.running = False
        self.root.destroy()

def main():
    if psutil is None:
        messagebox.showerror(APP_NAME, "Dependência psutil não encontrada.")
        return
    root = tk.Tk()
    GameAIApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
