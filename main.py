# -*- coding: utf-8 -*-
import os, tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
try:
    import psutil
except Exception:
    psutil=None
VERSION="0.4.0"
BG="#0b1020"; SIDE="#10182b"; PANEL="#151f35"; PANEL2="#1b2943"
TEXT="#edf4ff"; MUTED="#8ea3c2"; CYAN="#31d7e8"; BLUE="#5587ff"
PURPLE="#9b72ff"; GREEN="#32d6a0"; ORANGE="#ffb454"; RED="#ff647c"
IGNORE={"opera.exe","chrome.exe","msedge.exe","firefox.exe","brave.exe","discord.exe","steamwebhelper.exe","explorer.exe","dwm.exe","searchhost.exe","textinputhost.exe","widgetboard.exe","gameai-optimizer.exe","obs64.exe","spotify.exe"}
HINTS=("gta","valorant","fortnite","eldenring","cyberpunk","readyornot","bodycam","arcraiders","sons of the forest","r5apex","cs2","counter-strike","witcher","farcry","assassinscreed","starfield","helldivers","minecraft","rpcs3","pcsx2","yuzu","ryujinx","shipping.exe")
def likely_game(p):
    try:
        n=(p.info.get("name") or "").lower(); e=(p.info.get("exe") or "").lower()
        if not n or n in IGNORE or any(x in n for x in ("helper","crash","report","overlay","uninstall","updater")): return False
        return any(x in n or x in e for x in HINTS) or any(x in e for x in ("\\steamapps\\common\\","\\epic games\\","\\xboxgames\\","\\gog galaxy\\games\\"))
    except Exception: return False
class App:
 def __init__(self,r):
    self.r=r; r.title("GAMEAI OPTIMIZER UNIVERSAL - v"+VERSION); r.geometry("1260x800"); r.minsize(1050,680); r.configure(bg=BG)
    self.running=True; self.page="Visão geral"; self.cpu_hist=[0]*50; self.ram_hist=[0]*50; self.vars={}
    s=ttk.Style(); s.theme_use("clam"); s.configure("Treeview",background=PANEL,foreground=TEXT,fieldbackground=PANEL,rowheight=32,borderwidth=0,font=("Segoe UI",9)); s.configure("Treeview.Heading",background=PANEL2,foreground=CYAN,relief="flat",font=("Segoe UI",9,"bold"))
    shell=tk.Frame(r,bg=BG); shell.pack(fill="both",expand=True)
    side=tk.Frame(shell,bg=SIDE,width=225); side.pack(side="left",fill="y"); side.pack_propagate(False)
    tk.Label(side,text="GAMEAI",bg=SIDE,fg=CYAN,font=("Segoe UI",22,"bold")).pack(anchor="w",padx=20,pady=(25,0))
    tk.Label(side,text="OPTIMIZER UNIVERSAL",bg=SIDE,fg=TEXT,font=("Segoe UI",9,"bold")).pack(anchor="w",padx=20,pady=(0,28))
    tk.Label(side,text="MENU PRINCIPAL",bg=SIDE,fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="w",padx=20,pady=8)
    self.nav={}
    for n,g in [("Visão geral","◈"),("Desempenho","▥"),("Biblioteca de jogos","▣"),("Otimização","✦"),("Configurações","⚙")]:
        b=tk.Button(side,text=f"  {g}   {n}",anchor="w",command=lambda x=n:self.show(x),bg=SIDE,fg=TEXT,activebackground="#203454",activeforeground=CYAN,relief="flat",bd=0,padx=15,pady=13,font=("Segoe UI",10,"bold"),cursor="hand2"); b.pack(fill="x",padx=10,pady=2); self.nav[n]=b
    tk.Label(side,text="● MONITORAMENTO EXTERNO\nWindows 10/11 • 64 bits",bg=SIDE,fg=GREEN,font=("Segoe UI",8,"bold"),justify="left").pack(side="bottom",anchor="w",padx=20,pady=22)
    content=tk.Frame(shell,bg=BG); content.pack(side="left",fill="both",expand=True)
    top=tk.Frame(content,bg=BG); top.pack(fill="x",padx=28,pady=(23,12))
    self.title=tk.Label(top,text="",bg=BG,fg=TEXT,font=("Segoe UI",20,"bold")); self.title.pack(side="left")
    self.clock=tk.Label(top,text="",bg=BG,fg=MUTED,font=("Segoe UI",9)); self.clock.pack(side="right")
    self.status=tk.Label(content,text="● MONITORAMENTO ATIVO",bg=BG,fg=GREEN,font=("Segoe UI",9,"bold")); self.status.pack(anchor="w",padx=30,pady=(0,14))
    self.area=tk.Frame(content,bg=BG); self.area.pack(fill="both",expand=True,padx=25,pady=(0,20))
    self.show("Visão geral"); psutil.cpu_percent(None) if psutil else None; self.refresh(); r.protocol("WM_DELETE_WINDOW",self.close)
 def card(self,parent,label,key,color,hint):
    f=tk.Frame(parent,bg=PANEL,highlightthickness=1,highlightbackground="#263653"); tk.Frame(f,bg=color,height=3).pack(fill="x")
    q=tk.Frame(f,bg=PANEL,padx=15,pady=12); q.pack(fill="both",expand=True)
    tk.Label(q,text=label.upper(),bg=PANEL,fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="w")
    v=tk.StringVar(value="--"); self.vars[key]=v
    tk.Label(q,textvariable=v,bg=PANEL,fg=TEXT,font=("Segoe UI",22,"bold")).pack(anchor="w",pady=5)
    tk.Label(q,text=hint,bg=PANEL,fg=MUTED,font=("Segoe UI",8)).pack(anchor="w")
    return f
 def clear(self):
    for w in self.area.winfo_children(): w.destroy()
 def show(self,name):
    self.page=name; self.title.config(text=name); self.clear()
    for n,b in self.nav.items(): b.config(bg="#1a2a46" if n==name else SIDE,fg=CYAN if n==name else TEXT)
    if name=="Visão geral":
        row=tk.Frame(self.area,bg=BG); row.pack(fill="x")
        for a,k,c,h in [("Processador","cpu",CYAN,"Uso total"),("Memória RAM","ram",PURPLE,"Memória física"),("Disco do sistema","disk",BLUE,"Unidade Windows"),("CPU do jogo","gamecpu",GREEN,"Processo selecionado")]: self.card(row,a,k,c,h).pack(side="left",fill="both",expand=True,padx=(0,10))
        mid=tk.Frame(self.area,bg=BG); mid.pack(fill="both",expand=True,pady=17)
        p=tk.Frame(mid,bg=PANEL,highlightthickness=1,highlightbackground="#263653"); p.pack(side="left",fill="both",expand=True,padx=(0,12))
        tk.Label(p,text="  ATIVIDADE DO SISTEMA",bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=12,pady=12)
        self.chart=tk.Canvas(p,bg=PANEL,highlightthickness=0,height=230); self.chart.pack(fill="both",expand=True,padx=10,pady=8)
        q=tk.Frame(mid,bg=PANEL,width=290,highlightthickness=1,highlightbackground="#263653"); q.pack(side="right",fill="y"); q.pack_propagate(False)
        tk.Label(q,text="  STATUS DO HARDWARE",bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=12,pady=12)
        for a,b in [("GPU / VRAM","Não disponível nesta versão"),("FPS / Frametime","Não disponível nesta versão"),("Temperaturas","Não disponível nesta versão"),("Detecção de jogos","Ativa (heurística)")]:
            tk.Label(q,text=a,bg=PANEL,fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="w",padx=15,pady=(12,2)); tk.Label(q,text=b,bg=PANEL,fg=TEXT,font=("Segoe UI",9),wraplength=245).pack(anchor="w",padx=15)
        p=tk.Frame(self.area,bg=PANEL); p.pack(fill="x"); tk.Label(p,text="JOGO PRINCIPAL DETECTADO",bg=PANEL,fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="w",padx=15,pady=(10,3)); self.main=tk.StringVar(value="Nenhum jogo identificado"); tk.Label(p,textvariable=self.main,bg=PANEL,fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=15,pady=(0,10))
    elif name=="Biblioteca de jogos":
        tk.Label(self.area,text="PROCESSOS IDENTIFICADOS COMO JOGOS",bg=BG,fg=CYAN,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=10)
        self.tree=ttk.Treeview(self.area,columns=("pid","name","cpu","mem"),show="headings")
        for c,t,w in [("pid","PID",90),("name","PROCESSO / JOGO",500),("cpu","CPU %",120),("mem","MEMÓRIA",150)]: self.tree.heading(c,text=t); self.tree.column(c,width=w,anchor="center" if c!="name" else "w")
        self.tree.pack(fill="both",expand=True)
        self.info("NOTA","Navegadores e processos comuns são excluídos. A detecção usa nome e caminho; alguns jogos podem exigir regras específicas.")
    elif name=="Desempenho":
        tk.Label(self.area,text="MÉTRICAS AVANÇADAS",bg=BG,fg=CYAN,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=10)
        self.info("DISPONÍVEL AGORA","CPU, RAM e disco com atualização automática.")
        self.info("PRÓXIMAS INTEGRAÇÕES","FPS, 1% low, frametime, temperatura, clock, potência e VRAM. Esses dados não são estimados nem inventados.")
    elif name=="Otimização":
        tk.Label(self.area,text="CENTRAL DE RECOMENDAÇÕES",bg=BG,fg=CYAN,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=10)
        self.info("ANÁLISE SEGURA","O aplicativo apresenta recomendações. Nenhuma configuração do Windows, driver ou jogo será alterada sem autorização.")
        self.info("REGRAS ATUAIS","CPU acima de 90%: verificar processos em segundo plano. RAM acima de 90%: avaliar programas abertos.")
    else:
        tk.Label(self.area,text="PREFERÊNCIAS DO APLICATIVO",bg=BG,fg=CYAN,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=10)
        self.info("APARÊNCIA","Tema escuro com detalhes em ciano, azul e roxo.")
        self.info("SEGURANÇA","Monitoramento externo. Sem injeção de código e sem otimizações automáticas.")
 def info(self,t,b):
    p=tk.Frame(self.area,bg=PANEL); p.pack(fill="x",pady=8); tk.Label(p,text=t,bg=PANEL,fg=CYAN,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=16,pady=(13,6)); tk.Label(p,text=b,bg=PANEL,fg=TEXT,font=("Segoe UI",10),wraplength=850,justify="left").pack(anchor="w",padx=16,pady=(0,14))
 def draw(self):
    if not hasattr(self,"chart") or not self.chart.winfo_exists(): return
    c=self.chart; c.delete("all"); w=max(c.winfo_width(),400); h=max(c.winfo_height(),180)
    for i in range(5):
        y=15+i*(h-35)/4; c.create_line(35,y,w-10,y,fill="#273650"); c.create_text(25,y,text=str(100-i*25),fill=MUTED,font=("Segoe UI",8),anchor="e")
    for data,col in [(self.cpu_hist,CYAN),(self.ram_hist,PURPLE)]:
        pts=[]
        for i,v in enumerate(data): pts.extend((38+i*(w-55)/(len(data)-1),h-18-max(0,min(100,v))*(h-38)/100))
        c.create_line(*pts,fill=col,width=2,smooth=True)
 def refresh(self):
    if psutil:
        try:
            cpu=psutil.cpu_percent(None); mem=psutil.virtual_memory(); disk=psutil.disk_usage(os.environ.get("SystemDrive","C:")+"\\")
            rows=[]
            for p in psutil.process_iter(["pid","name","exe","memory_info"]):
                if likely_game(p):
                    try: p.cpu_percent(None); rows.append(p)
                    except Exception: pass
            data=[]
            for p in rows:
                try: data.append((p.info["pid"],p.info.get("name") or "Processo",p.cpu_percent(None),p.info.get("memory_info").rss if p.info.get("memory_info") else 0))
                except Exception: pass
            data.sort(key=lambda x:x[2],reverse=True)
            for k,v in [("cpu",f"{cpu:.0f}%"),("ram",f"{mem.percent:.0f}%"),("disk",f"{disk.percent:.0f}%"),("gamecpu",f"{data[0][2]:.1f}%" if data else "--")]:
                if k in self.vars: self.vars[k].set(v)
            self.cpu_hist=(self.cpu_hist+[cpu])[-50:]; self.ram_hist=(self.ram_hist+[mem.percent])[-50:]
            if hasattr(self,"main"): self.main.set(f"{data[0][1]} • PID {data[0][0]}" if data else "Nenhum jogo identificado")
            if hasattr(self,"tree") and self.tree.winfo_exists():
                self.tree.delete(*self.tree.get_children())
                for pid,n,cp,mb in data: self.tree.insert("","end",values=(pid,n,f"{cp:.1f}%",f"{mb/1048576:.1f} MB"))
            self.status.config(text="● CPU OU RAM EM NÍVEL ALTO" if cpu>90 or mem.percent>90 else "● MONITORAMENTO ATIVO",fg=ORANGE if cpu>90 or mem.percent>90 else GREEN)
            if self.page=="Visão geral": self.draw()
        except Exception as e: self.status.config(text="● FALHA: "+str(e),fg=RED)
    self.clock.config(text=datetime.now().strftime("%d/%m/%Y  •  %H:%M:%S"))
    if self.running: self.r.after(2000,self.refresh)
 def close(self): self.running=False; self.r.destroy()
def main():
    if not psutil: messagebox.showerror("GameAI","Dependência psutil não encontrada."); return
    r=tk.Tk(); App(r); r.mainloop()
if __name__=="__main__": main()
