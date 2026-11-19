"""Standalone historical replay. Reads frozen CSV files; no robot/network access."""
from pathlib import Path
import argparse,csv,math,time,tkinter as tk
from bisect import bisect_right

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'knowledge-base/square-corner-fix-20261112'

def load(trial,model):
    filename='old_plant_trace.csv' if model=='old' else 'refitted_plant_trace.csv'
    with (DATA/filename).open(encoding='utf-8-sig') as f:
        rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(f) if int(r['trial'])==trial]
    if not rows:raise ValueError('No archived trace for selected trial')
    return rows

class Replay:
    def __init__(self,trial=5):
        self.rows=load(trial,'old');self.times=[r['elapsed_ms']/1000 for r in self.rows]
        self.root=tk.Tk();self.root.title(f'HISTORICAL V2 — BEFORE tuning — trial {trial} (OFFLINE REPLAY)')
        self.root.geometry('950x760+40+30');self.running=True;self.elapsed=0.;self.previous=time.monotonic()
        tk.Label(self.root,text='调试前 / BEFORE tuning — historical V2 replay',font=('Arial',15,'bold')).pack()
        tk.Label(self.root,text='Archived model result + recorded wheel odometry. No Wi-Fi, motor commands or current robot control.').pack()
        tk.Label(self.root,text='历史结果回放；橙线是编码器里程计，并非外部测量的真实位置。',fg='#a05000').pack()
        self.info=tk.StringVar();tk.Label(self.root,textvariable=self.info,font=('Consolas',11)).pack()
        self.canvas=tk.Canvas(self.root,bg='white');self.canvas.pack(fill='both',expand=True)
        self.canvas.bind('<Configure>',lambda e:self.draw())
        bar=tk.Frame(self.root);bar.pack(fill='x')
        self.button=tk.Button(bar,text='Pause / 暂停',command=self.toggle);self.button.pack(side='left')
        tk.Button(bar,text='Replay from start / 从头回放',command=self.restart).pack(side='left')
        tk.Label(bar,text='Grey dashed: target | Orange: recorded odometry | Blue: OLD model').pack(side='left',padx=15)
        self.slider=tk.Scale(self.root,from_=0,to=self.times[-1],resolution=.01,orient='horizontal',label='Elapsed archived device time (s) / 历史设备时间',command=self.seek)
        self.slider.pack(fill='x');self.updating=False
        self.root.after(40,self.tick)
    def toggle(self):
        self.running=not self.running;self.button.config(text='Pause / 暂停' if self.running else 'Play / 播放');self.previous=time.monotonic()
    def restart(self):
        self.elapsed=0;self.running=True;self.previous=time.monotonic();self.button.config(text='Pause / 暂停');self.draw()
    def seek(self,value):
        if not self.updating:self.elapsed=float(value);self.previous=time.monotonic();self.draw()
    def draw(self):
        if not hasattr(self,'canvas'):return
        c=self.canvas;c.delete('all');w,h=c.winfo_width(),c.winfo_height();s=max(.1,min((w-100)/250,(h-80)/250));ox=w/2-100*s;oy=35+25*s
        def xy(x,y):return ox+x*s,oy-y*s
        def line(points,**kw):
            if len(points)>1:c.create_line(*[v for p in points for v in xy(*p)],**kw)
        line([(0,0),(200,0),(200,-200),(0,-200),(0,0)],fill='#666',dash=(7,5),width=2)
        idx=max(0,bisect_right(self.times,self.elapsed)-1);shown=self.rows[:idx+1]
        for prefix,colour in [('real','#d87513'),('model','#2266bf')]:
            points=[(r[prefix+'_x_mm'],r[prefix+'_y_mm']) for r in shown]
            line(points,fill=colour,width=3)
            x,y=xy(*points[-1]);c.create_oval(x-5,y-5,x+5,y+5,fill=colour,outline='white')
        c.create_text(*xy(100,15),text='200 mm target square',font=('Arial',10))
        r=shown[-1];gap=math.hypot(r['model_x_mm']-r['real_x_mm'],r['model_y_mm']-r['real_y_mm'])
        self.info.set(f'Trial {int(r["trial"])} | t={self.elapsed:.2f}/{self.times[-1]:.2f} s | same-time gap={gap:.2f} mm')
    def tick(self):
        now=time.monotonic()
        if self.running:
            self.elapsed=min(self.times[-1],self.elapsed+now-self.previous)
            if self.elapsed>=self.times[-1]:self.running=False;self.button.config(text='Play / 播放')
            self.updating=True;self.slider.set(self.elapsed);self.updating=False;self.draw()
        self.previous=now;self.root.after(40,self.tick)
    def run(self):self.root.mainloop()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--trial',type=int,default=5)
    Replay(p.parse_args().trial).run()
