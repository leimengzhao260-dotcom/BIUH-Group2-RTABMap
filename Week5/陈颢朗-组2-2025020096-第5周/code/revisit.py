"""用里程计叠合已存的关键帧，独立于相邻帧 ICP。"""
import csv
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import matplotlib.pyplot as plt
from prepare import save

out = Path(__file__).resolve().parents[1] / 'results'
with (out / 'topics.csv').open() as f:
    topics = list(csv.DictReader(f))
zero = min(int(r['bag_first_ns']) for r in topics)
end = max(int(r['bag_last_ns']) for r in topics)
with (out / 'frames.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['decision'] in ('keep', 'short')]
time = np.array([(int(r['scan_ns'])-zero)/1e9 for r in rows])
xy = np.array([[float(r['x']), float(r['y'])] for r in rows])
dist = np.linalg.norm(xy-xy[0], axis=1)
print(zero, (end-zero)/1e9, len(rows), time[[0,-1]], dist.max(), dist[time>=49].min(), dist[time>=49].max())

def world(r, points):
    a = float(r['yaw'])
    c, s = np.cos(a), np.sin(a)
    return points[:, :2] @ [[c,s],[-s,c]] + [float(r['x']),float(r['y'])]

records = []
with np.load(out/'scans.npz') as scans:
    first = world(rows[0], scans[rows[0]['id']+'_xyz'])
    tree = cKDTree(first)
    best = -1
    for r,t,d in zip(rows,time,dist):
        if r['decision'] != 'keep' or t <= 10:
            continue
        points = world(r, scans[r['id']+'_xyz'])
        hits = int((tree.query(points)[0] <= 0.20).sum())
        ratio = hits/len(points)
        records.append(dict(reference=rows[0]['id'],frame=r['id'],time_s=round(t,4),
                            distance_m=round(d,4),hits=hits,total=len(points),percent=round(100*ratio,2)))
        if t >= 49 and ratio > best:
            best, sample, label = ratio, points, r['id']
if best < 0:
    raise ValueError('缺少末段关键帧')
save(out/'revisit.csv', records)
fig,(a,b) = plt.subplots(1,2,figsize=(10,4),layout='constrained')
a.plot(time,dist,color='#174a72')
a.axvspan(0,10,color='#168878',alpha=.15)
a.axvspan(49,(end-zero)/1e9,color='#ed7c37',alpha=.22)
a.set(title='Distance from first valid pose',xlabel='Time from bag start (s)',ylabel='Distance (m)',xlim=(0,59))
for p,name,color in [(first,rows[0]['id'],'#174a72'),(sample,label,'#df6217')]:
    b.scatter(*p.T,s=5,color=color,label=name,alpha=.8)
b.set(title='Laser returns in odom coordinates',xlabel='x (m)',ylabel='y (m)')
b.set_aspect('equal',adjustable='datalim')
b.legend()
for ax in (a,b):
    ax.grid(alpha=.18)
fig.savefig(out/'revisit.png',dpi=140)
