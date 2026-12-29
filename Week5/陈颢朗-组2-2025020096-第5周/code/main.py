"""从 Week4 数据和实车包生成 Week5 结果。"""
import argparse
from pathlib import Path
from math import atan2,cos,sin,hypot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree
from prepare import read_bag, room, save


def rotation(a):
    return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])


def initial(i,j):
    delta = np.array([j['x']-i['x'],j['y']-i['y']])
    return rotation(j['yaw']-i['yaw']),rotation(-i['yaw'])@delta


def angle(R):
    return atan2(R[1,0],R[0,0])


def rigid(a,b):
    x,y = a.mean(0),b.mean(0)
    u,_,vt = np.linalg.svd((a-x).T@(b-y))
    R = vt.T@u.T
    if np.linalg.det(R)<0:
        vt[-1] *= -1
        R = vt.T@u.T
    return R,y-R@x


def register(old,new,guess,gate):
    R,t = guess
    tree = cKDTree(old)
    def match(R,t):
        q = new@R.T+t
        d,index = tree.query(q)
        mask = d<=gate
        return q[mask],old[index[mask]],d[mask]
    converged = False
    for step in range(1,81):
        a,b,_ = match(R,t)
        if len(a)<3:
            break
        dr,dt = rigid(a,b)
        R,t = dr@R,dr@t+dt
        if np.linalg.norm(dt)<1e-4 and abs(angle(dr))<1e-4:
            converged = True
            break
    _,_,d = match(R,t)
    ratio = len(d)/len(new)
    rms = float(np.sqrt(np.mean(d**2))) if len(d) else None
    reasons = []
    if len(d)<60: reasons.append('few_matches')
    if ratio<.65: reasons.append('low_overlap')
    if rms is not None and rms>.06: reasons.append('large_rmse')
    if not converged: reasons.append('not_converged')
    return dict(init_x=guess[1][0],init_y=guess[1][1],init_yaw=angle(guess[0]),
                x=t[0],y=t[1],yaw=angle(R),iterations=step,gate_m=gate,
                matches=len(d),source_count=len(new),overlap=ratio,rmse_m=rms,
                decision='reject' if reasons else 'accept',reason='|'.join(reasons) or 'ok')


def compare(keys,pts,root,gate):
    folder = root/'results'
    runs = []
    for name,limit in [('baseline',.20),('retest',gate)]:
        dst = folder/name
        dst.mkdir(exist_ok=True)
        edges = []
        for n,(i,j) in enumerate(zip(keys,keys[1:])):
            result = register(pts[n],pts[n+1],initial(i,j),limit)
            edges.append(dict(i=i['id'],j=j['id'],**result))
        assert len(edges)==len(keys)-1
        save(dst/'edges.csv',edges)
        passed = [e for e in edges if e['decision']=='accept']
        with (dst/'week6.csv').open('w') as f:
            import csv
            writer = csv.DictWriter(f,fieldnames=edges[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(passed)
        print(name,len(passed),'/',len(edges))
        runs.append(edges)
    n = next((k for k,(a,b) in enumerate(zip(*runs)) if a['decision']!=b['decision']),0)
    e = runs[0][n]
    print('illustrated pair',e['i'],e['j'])
    R,t = initial(keys[n],keys[n+1])
    bad = register(pts[n],pts[n+1],(R,t+[200,0]),.20)
    save(folder/'artificial_failure.csv',[dict(i=e['i'],j=e['j'],offset_m=200,**bad)])
    assert bad['decision']=='reject'
    for name,edges in zip(['baseline','retest'],runs):
        e = edges[n]
        fig,axes = plt.subplots(1,2,figsize=(11,5),sharex=True,sharey=True)
        for ax,prefix,label in zip(axes,('init_',''),('Odometry','ICP')):
            moved = pts[n+1]@rotation(e[prefix+'yaw']).T+[e[prefix+'x'],e[prefix+'y']]
            for cloud,c,tag in [(pts[n],'#186997',e['i']),(moved,'#da5521',e['j'])]:
                ax.scatter(*cloud.T,s=6,color=c,label=tag,alpha=.75)
            ax.set(aspect='equal',title=label,xlabel='x (m)',xlim=(-5,5),ylim=(-5,5))
            ax.grid(alpha=.18)
        axes[0].set_ylabel('y (m)')
        axes[0].legend()
        fig.suptitle(f"{e['j']} to {e['i']}   /   gate {e['gate_m']:.2f} m   /   {e['matches']} matches   /   {e['decision']}")
        fig.tight_layout()
        fig.savefig(folder/name/'overlay.png',dpi=135)
        plt.close(fig)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('bag',type=Path)
    parser.add_argument('--gate',type=float,default=.08)
    args = parser.parse_args()
    if not 0<args.gate<10:
        parser.error('复测门限应在 0 和 10 米之间')
    code = Path(__file__).resolve().parent
    root = code.parent
    for sub in ('results','imgs'):
        (root/sub).mkdir(exist_ok=True)
    room(code/'keyframes.csv',root/'results',root/'imgs')
    keys,points = read_bag(args.bag,root/'results')
    compare(keys,points,root,args.gate)
