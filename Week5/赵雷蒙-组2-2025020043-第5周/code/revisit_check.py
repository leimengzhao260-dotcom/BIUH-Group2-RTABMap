"""Compare early and late recorded scans in odom; not a loop-closure solver."""
import csv, math
from pathlib import Path
r=Path(__file__).resolve().parents[1]; t0=1797390472883329130
with (r/'results/task2/keyframes_real.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
def t(a): return (int(a['scan_ns'])-t0)/1e9
def pose(a): return [float(a[k]) for k in ('scan_time_tf_x_m','scan_time_tf_y_m','scan_time_tf_yaw_rad')]
first=[a for a in rows if 0<=t(a)<=10]; late=[a for a in rows if 49<=t(a)<=58.2]; ids={a['scan_seq'] for a in first+late}; pts={s:[] for s in ids}
with (r/'results/task2/points_base.csv').open(encoding='utf-8-sig') as f:
 for p in csv.DictReader(f):
  if p['scan_seq'] in ids: pts[p['scan_seq']].append((float(p['x_base_m']),float(p['y_base_m'])))
def world(a):
 x,y,a0=pose(a); c=math.cos(a0); s=math.sin(a0); return [(x+c*u-s*v,y+s*u+c*v) for u,v in pts[a['scan_seq']]]
with (r/'results/task2/revisit_check.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f); w.writerow(['early_scan','late_scan','early_seconds_from_bag_start','late_seconds_from_bag_start','odom_position_distance_m','yaw_delta_deg','nearest_within_0.35m','late_valid_points','overlap_fraction','rms_for_matches_m'])
 for a in first:
  A=world(a)
  for b in late:
   B=world(b); nearest=[min((x-u)**2+(y-v)**2 for u,v in A) for x,y in B]; accepted=[z for z in nearest if z<=0.35**2]; rms=math.sqrt(sum(accepted)/len(accepted)) if accepted else float('nan'); x,y,h=pose(a); u,v,k=pose(b); w.writerow([a['scan_seq'],b['scan_seq'],round(t(a),9),round(t(b),9),round(math.hypot(x-u,y-v),6),round(math.degrees(math.atan2(math.sin(k-h),math.cos(k-h))),6),len(accepted),len(B),round(len(accepted)/len(B),6),round(rms,6)])
print('Compared',len(first)*len(late),'candidate pairs; no new adjacent edges added.')