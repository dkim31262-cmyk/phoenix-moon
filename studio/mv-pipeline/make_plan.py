import os, json, numpy as np
MV=os.environ.get('MV_DIR','/tmp/mv'); os.chdir(MV)
T0=102.12
b=np.load('src/beats.npy')-T0
def snap(t): return float(round(b[np.argmin(abs(b-t))],3)) if t>0 else 0.0
S=[ # t0, img, move, extras
(0,'m07',dict(z0=1.0,z1=1.10,y0=0.02,y1=-0.03,par=45,par_dir=0),dict(energy=0.9,leak=True)),
(3.71,'m04',dict(z0=1.12,z1=1.22,y0=-0.06,y1=-0.09,par=30,par_dir=90),dict(energy=1)),
(5.56,'m03',dict(z0=1.05,z1=1.15,x0=0.03,x1=-0.02,y0=-0.04,y1=-0.06,par=35,par_dir=180),dict(energy=0.9)),
(7.42,'m06',dict(z0=1.18,z1=1.02,y0=-0.06,y1=0.0,par=40,par_dir=0),dict(energy=1,flash=True,leak=True,sparkle=1.0)),
(11.13,'m02',dict(z0=1.04,z1=1.16,x0=-0.03,x1=0.0,y0=-0.03,y1=-0.07,par=35,par_dir=0),dict(energy=0.8)),
(14.84,'m01',dict(z0=1.0,z1=1.14,y0=0.0,y1=-0.06,par=30,par_dir=270),dict(energy=0.9,sparkle=1.0)),
(18.55,'m05',dict(z0=1.02,z1=1.20,x0=0.0,x1=0.02,y0=0.0,y1=0.02,par=40,par_dir=0),dict(energy=0.9,sparkle=1.1,leak=True)),
(24.11,'m04',dict(z0=1.0,z1=1.10,y0=0.04,y1=-0.02,par=45,par_dir=180),dict(energy=1,flash=True)),
(27.82,'m09',dict(z0=1.04,z1=1.18,x0=-0.02,x1=-0.04,y0=0.0,y1=-0.02,par=35,par_dir=90),dict(energy=0.9,sparkle=1.2)),
(31.53,'m07',dict(z0=1.20,z1=1.0,y0=-0.08,y1=0.0,par=40,par_dir=270),dict(energy=0.8,leak=True)),
(35.24,'m06',dict(z0=1.0,z1=1.12,x0=0.02,x1=-0.02,y0=0.0,y1=-0.05,par=35,par_dir=0),dict(energy=1,confetti=True)),
(38.95,'m01',dict(z0=1.16,z1=1.04,y0=-0.06,y1=-0.02,par=35,par_dir=0),dict(energy=1,flash=True,confetti=True,sparkle=1.0)),
(42.66,'m03',dict(z0=1.15,z1=1.25,x0=0.0,x1=0.03,y0=-0.09,y1=-0.10,par=30,par_dir=0),dict(energy=1)),
(46.37,'m09',dict(z0=1.04,z1=1.16,x0=0.02,x1=-0.01,y0=-0.06,y1=-0.08,par=30,par_dir=180),dict(energy=0.9,leak=True)),
(50.08,'m02',dict(z0=1.12,z1=1.24,x0=-0.03,x1=-0.05,y0=-0.08,y1=-0.10,par=30,par_dir=90),dict(energy=0.9)),
(53.79,'m04',dict(z0=1.10,z1=1.32,y0=-0.08,y1=-0.12,par=25,par_dir=0),dict(energy=1,flash=True,sparkle=1.0)),
]
shots=[]
for t,img,mv,ex in S:
    d=dict(t0=snap(t),img=img,move=mv); d.update(ex); shots.append(d)
uses={}
for d in shots:
    k=uses.get(d['img'],0); d['aoff']=[0.0,1.7,3.1][k]; uses[d['img']]=k+1
for i in (5, 7, 14):  # punchline lines: full-strength faces
    shots[i]['strong'] = True
shots.append(dict(t0=56.8,endcard=True,sparkle=1.0))
P=json.load(open('lyrics.json'))  # private: lyrics, floats, title (not in the public repo)
plan=dict(start=T0,duration=60,shots=shots,lyrics=P['lyrics'],floats=P['floats'],
 endcard=dict(card=MV+'/src/cover.png',title=P['title'],meta=P['meta']))
json.dump(plan,open('plan.json','w'),ensure_ascii=False,indent=1)
print([s['t0'] for s in shots])
