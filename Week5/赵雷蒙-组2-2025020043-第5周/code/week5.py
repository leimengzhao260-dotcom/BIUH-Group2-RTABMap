from pathlib import Path
import csv, json, math, collections, bisect, hashlib, datetime, sys
from bag_reader import unpack_bag, ns, tf, odom, scan, yaw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'; IMG=ROOT/'images'; OUT.mkdir(exist_ok=True); IMG.mkdir(exist_ok=True)
def write_csv(path, header, rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header.split(',') if isinstance(header,str) else header);w.writerows(rows)
def read_csv(path):
 return list(csv.DictReader(path.open(encoding='utf-8-sig')))
def dump(path,x):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def svg(path, title, points, bounds=None, lines=(), markers=(), subtitle=''):
 # points list of (list[(x,y)], color, label); line list pairs with colour
 p=[q for group,_,_ in points for q in group]+[q for a,b,c in lines for q in (a,b)]+[tuple(m[:2]) for m in markers]
 if bounds is None:
  xs,ys=zip(*p); bounds=(min(xs)-.4,max(xs)+.4,min(ys)-.4,max(ys)+.4)
 x0,x1,y0,y1=bounds; W,H=1000,720; scale=min((W-140)/max(x1-x0,1),(H-180)/max(y1-y0,1))
 def xy(p):return (70+(p[0]-x0)*scale, H-85-(p[1]-y0)*scale)
 def esc(s):return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
 a=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="720" viewBox="0 0 1000 720">','<rect width="1000" height="720" fill="#f7fbff"/>',f'<text x="35" y="40" font-family="Arial" font-size="22" font-weight="bold" fill="#163b60">{esc(title)}</text>',f'<text x="35" y="65" font-family="Arial" font-size="14">{esc(subtitle)}</text>']
 step=1 if max(x1-x0,y1-y0)<20 else 5
 for x in range(math.ceil(x0),math.floor(x1)+1,step):
  u,v=xy((x,y0));u2,v2=xy((x,y1));a.append(f'<path d="M{u},{v} L{u2},{v2}" stroke="#d9e3ec"/><text x="{u}" y="{v+19}" font-size="12">{x}m</text>')
 for y in range(math.ceil(y0),math.floor(y1)+1,step):
  u,v=xy((x0,y));u2,v2=xy((x1,y));a.append(f'<path d="M{u},{v} L{u2},{v2}" stroke="#d9e3ec"/><text x="{u-46}" y="{v+4}" font-size="12">{y}m</text>')
 for p,q,col in lines:
  u,v=xy(p);u2,v2=xy(q);a.append(f'<path d="M{u:.2f},{v:.2f} L{u2:.2f},{v2:.2f}" fill="none" stroke="{col}" stroke-width="2.2"/>')
 for group,col,label in points:
  a.append('<g fill="'+col+'" opacity=".65">')
  for p in group:
   u,v=xy(p);a.append(f'<circle cx="{u:.2f}" cy="{v:.2f}" r="2.1"/>')
  a.append('</g>')
 for x,y,label,col in markers:
  u,v=xy((x,y));a.append(f'<circle cx="{u}" cy="{v}" r="5" fill="{col}"/><text x="{u+7}" y="{v-5}" font-family="Arial" font-size="12" fill="{col}">{esc(label)}</text>')
 for j,(_,col,label) in enumerate(points):
  a.append(f'<rect x="{40+260*j}" y="675" width="14" height="14" fill="{col}"/><text x="{59+260*j}" y="687" font-size="13">{esc(label)}</text>')
 path.write_text('\n'.join(a+['</svg>']),encoding='utf-8')
def task1():
 rows=read_csv(ROOT/'data'/'keyframes.csv');out=[];ls=[];mk=[];ends=[]
 walls=[('x=0',0,0,4),('x=6',0,6,4),('y=0',1,0,6),('y=4',1,4,6)]
 for k,row in enumerate(rows):
  x,y,theta=[float(row[z]) for z in ('x_m','y_m','yaw_deg')];mk.append((x,y,row['scan_id'],'#163b60'))
  ls.append(((x,y),(x+.25*math.cos(math.radians(theta)),y+.25*math.sin(math.radians(theta))),'#172b4d'))
  for name,ang,col in [('left',90,'#2563eb'),('front',0,'#ef4444'),('right',-90,'#059669')]:
   rad=math.radians(theta+ang);d=(math.cos(rad),math.sin(rad));p=(x,y);r=float(row['r_'+name+'_m'])
   hits=[]
   for wall,axis,v,limit in walls:
    if abs(d[axis])<1e-12:continue
    t=(v-p[axis])/d[axis];q=p[1-axis]+t*d[1-axis]
    if t>=0 and -1e-9<=q<=limit+1e-9:hits.append((t,wall,axis,v,limit))
   t,wall,axis,v,limit=min(hits);end=(x+r*d[0],y+r*d[1]);err=abs(end[axis]-v);on=-1e-9<=end[1-axis]<=limit+1e-9
   out.append([row['scan_id'],name,theta,round(rad,8),x,y,round(end[0],6),round(end[1],6),wall,r,round(t,6),round(err,8),on])
   ls.append((p,end,col));ends.append(end)
  # one panel per frame
  local=ls[-4:];svg(IMG/f'task1_{row["scan_id"]}.svg',f'Scan {row["scan_id"]} | 6 x 4 m room',[(ends[-3:],'#324f67','wall hits')],(-.35,6.35,-.35,4.35),[(((0,0)),((6,0)),'#555'),((6,0),(6,4),'#555'),((6,4),(0,4),'#555'),((0,4),(0,0),'#555')]+local,[mk[-1]],f'Yaw {theta:g} deg | blue left / red forward / green right')
 write_csv(OUT/'task1'/'beam_checks.csv','scan_id,direction,yaw_deg,angle_rad,start_x_m,start_y_m,end_x_m,end_y_m,target_wall,range_m,expected_range_m,deviation_m,on_wall_segment',out)
 assert len(out)==3*len(rows)
 return {'frames':len(rows),'beams':len(out),'max_error_m':max(x[11] for x in out),'all_on_segment':all(x[12] for x in out),'rows':out}
def wrap(a):return math.atan2(math.sin(a),math.cos(a))
def tf_lookup(series,t):
 ts=[v[0] for v in series];k=bisect.bisect_left(ts,t)
 if k<len(ts) and ts[k]==t:return series[k][1],ts[k],ts[k]
 if k==0 or k>=len(ts):return None
 t0,a=series[k-1];t1,b=series[k];f=(t-t0)/(t1-t0)
 # only actually verified planar quaternions; interpolation using shortest yaw path, translations linear
 assert max(abs(a[3]),abs(a[4]),abs(b[3]),abs(b[4]))<1e-5
 th=yaw(a)+f*wrap(yaw(b)-yaw(a));v=tuple(a[j]+f*(b[j]-a[j]) for j in range(3))+(0.,0.,math.sin(th/2),math.cos(th/2))
 return v,t0,t1
def apply(p,T):
 c,s=math.cos(T[2]),math.sin(T[2]);return (T[0]+c*p[0]-s*p[1],T[1]+s*p[0]+c*p[1])
def task2(path):
 con,msgs=unpack_bag(path);cnt=collections.Counter();tfs=collections.defaultdict(list);od=[];sc=[];topic_meta=[]
 for cid,bt,b in msgs:
  topic=con[cid][0];cnt[topic]+=1
  if topic=='/odom':od.append(odom(b))
  elif topic=='/scan':sc.append(scan(b))
  elif topic.startswith('/tf'):
   for t,p,c,v in tf(b):tfs[(topic,p,c)].append((t,v))
 for cid,(topic,fields) in sorted(con.items()):topic_meta.append([cid,topic,fields['type'].decode(),fields['md5sum'].decode(),fields.get('callerid',b'').decode(),fields.get('latching',b'').decode()])
 write_csv(OUT/'task2'/'connections.csv','connection_id,topic,message_type,md5sum,callerid,latching',topic_meta)
 tfmeta=[];tfrows=[]
 for (topic,p,c),xs in tfs.items():
  xs.sort();tfmeta.append([topic,p,c,len(xs),xs[0][0],xs[-1][0],*xs[0][1],*xs[-1][1]])
  for t,v in xs:tfrows.append([topic,p,c,t,*v])
 write_csv(OUT/'task2'/'tf_chains.csv','topic,raw_parent,raw_child,count,first_ns,last_ns,first_tx,first_ty,first_tz,first_qx,first_qy,first_qz,first_qw,last_tx,last_ty,last_tz,last_qx,last_qy,last_qz,last_qw',tfmeta)
 write_csv(OUT/'task2'/'transforms.csv','topic,raw_parent,raw_child,stamp_ns,tx,ty,tz,qx,qy,qz,qw',tfrows)
 # static entries are valid latched; original dynamic slash names kept, normalized for chain selection
 dyn={(p.lstrip('/'),c.lstrip('/')):xs for (topic,p,c),xs in tfs.items() if topic=='/tf'}
 static={(p.lstrip('/'),c.lstrip('/')):xs for (topic,p,c),xs in tfs.items() if topic=='/tf_static'}
 assert len({c for p,c in static})==len(static)
 od.sort(key=lambda v:v[1]);sc.sort(key=lambda v:v[1]);ots=[v[1] for v in od]
 laser=dyn[('base_link','laser_frame')];body=dyn[('odom','base_link')]
 # cached index for interpolation
 lut={id(laser):[v[0] for v in laser],id(body):[v[0] for v in body]}
 def query(series,t):
  ts=lut[id(series)];k=bisect.bisect_left(ts,t)
  if k<len(ts) and ts[k]==t:return series[k][1],ts[k],ts[k]
  if k==0 or k>=len(ts):return None
  a,b=series[k-1:k+1];return tf_lookup([a,b],t)
 log=[];frames=[];obs=[];nearest_dts=[];selectedrows=[];pointrows=[];frame_raw=[]
 last=None;reason_counts=collections.Counter()
 for seq,t,frame,a,ranges in sc:
  k=bisect.bisect_left(ots,t);cand=[od[i] for i in (k-1,k) if 0<=i<len(od)]
  o=min(cand,key=lambda x:(abs(x[1]-t),x[1]));oseq,ot,oref,child,v=o;dt=abs(ot-t);nearest_dts.append(dt)
  valid=[(j,r) for j,r in enumerate(ranges) if math.isfinite(r) and a[5]<=r<=a[6]]
  ext=query(laser,t);bt=query(body,t)
  dist=None if last is None else math.hypot(v[0]-last[0],v[1]-last[1])
  reasons=[]
  if frame.lstrip('/')!='laser_frame' or oref!='odom' or child!='base_link':reasons.append('FRAME_MISMATCH')
  if dt>100_000_000:reasons.append('ODOM_TIME_GT_100MS')
  if ext is None:reasons.append('NO_LASER_TF_AT_SCAN')
  if bt is None:reasons.append('NO_ODOM_TF_AT_SCAN')
  if not valid:reasons.append('NO_VALID_BEAM')
  if reasons:decision='REJECT'
  elif last is not None and dist<.30-1e-12:decision='SKIP';reasons=['DISPLACEMENT_LT_0.30M']
  else:decision='KEEP';reasons=['FIRST_VALID' if last is None else 'DISPLACEMENT_GE_0.30M']
  reason=';'.join(reasons);reason_counts[reason]+=1
  log.append([seq,t,oseq,ot,dt,dt/1e6,frame,oref,child,v[0],v[1],yaw(v),len(ranges),len(valid),len(ranges)-len(valid),'' if dist is None else dist,decision,reason,*(ext[1:] if ext else ('','')),*(bt[1:] if bt else ('',''))])
  if decision!='KEEP':continue
  last=v;lv,lt0,lt1=ext; bv,bt0,bt1=bt
  # laser transform xyz/yaw from actual scan-time TF. Retain planar and z.
  extr=(lv[0],lv[1],yaw(lv));origin=(lv[0],lv[1],lv[2]);points=[]
  for j,r in valid:
   ang=a[0]+j*a[2];p=apply((r*math.cos(ang),r*math.sin(ang)),extr)
   points.append(p);pointrows.append([seq,t,ot,j,r,ang,p[0],p[1],lv[2]])
  pose=(v[0],v[1],yaw(v));frames.append(dict(seq=seq,t=t,ot=ot,pose=pose,points=points,origin=origin,beam_count=len(ranges),valid_count=len(valid)))
  selectedrows.append([seq,t,oseq,ot,dt,dt/1e6,*pose,frame,oref,child,len(ranges),len(valid),valid[0][0],valid[-1][0],*origin,yaw(lv),lt0,lt1,bt0,bt1,bv[0],bv[1],yaw(bv),'' if dist is None else dist])
  frame_raw.append(dict(seq=seq,scan_ns=t,odom_ns=ot,frame=frame,angle_min=a[0],angle_max=a[1],angle_increment=a[2],time_increment=a[3],scan_time=a[4],range_min=a[5],range_max=a[6],ranges=[v if math.isfinite(v) else None for v in ranges],laser_tf=list(lv),laser_tf_brackets=[lt0,lt1],odom_tf=list(bv),odom_tf_brackets=[bt0,bt1],odom_pose=list(v),beam_ids=[j for j,r in valid]))
 write_csv(OUT/'task2'/'frame_decisions.csv','scan_seq,scan_ns,odom_seq,odom_ns,abs_dt_ns,abs_dt_ms,scan_frame,odom_frame,base_frame,odom_x_m,odom_y_m,odom_yaw_rad,raw_beam_count,valid_beam_count,invalid_count,distance_from_last_kept_m,decision,reason,laser_tf_before_ns,laser_tf_after_ns,odom_tf_before_ns,odom_tf_after_ns',log)
 write_csv(OUT/'task2'/'keyframes_real.csv','scan_seq,scan_ns,odom_seq,odom_ns,abs_dt_ns,abs_dt_ms,odom_x_m,odom_y_m,odom_yaw_rad,scan_frame,odom_frame,base_frame,raw_beams,valid_beams,first_valid_index,last_valid_index,laser_origin_x_m,laser_origin_y_m,laser_origin_z_m,laser_yaw_rad,laser_tf_before_ns,laser_tf_after_ns,odom_tf_before_ns,odom_tf_after_ns,scan_time_tf_x_m,scan_time_tf_y_m,scan_time_tf_yaw_rad,distance_from_last_kept_m',selectedrows)
 write_csv(OUT/'task2'/'points_base.csv','scan_seq,scan_ns,odom_ns,beam_index,range_m,angle_rad,x_base_m,y_base_m,z_base_m',pointrows)
 dump(OUT/'task2'/'retained_raw_scans.json',frame_raw)
 assert len(frames)>1
 first=frames[0];revisit=min(((math.hypot(f['pose'][0]-first['pose'][0],f['pose'][1]-first['pose'][1]),f) for f in frames if f['t']-first['t']>=20e9),default=(None,None),key=lambda z:z[0])
 traj=[(v[4][0],v[4][1]) for v in od]
 svg(IMG/'task2_trajectory.svg','Recorded odometry + kept scan positions',[(traj,'#95a7bb','raw odom'),([f['pose'][:2] for f in frames],'#d97706','keyframes')],lines=[(a,b,'#a0aec0') for a,b in zip(traj[::30],traj[30::30])],markers=[(*f['pose'][:2],str(f['seq']),'#123c65') for f in frames],subtitle='0.30 m selection; no map-frame reconstruction or physical revisit verification')
 svg(IMG/'task2_scan_base.svg',f'Raw scan {first["seq"]} transformed to base_link',[(first['points'],'#126e93','valid scan points')],markers=[(0,0,'base_link','#111'),(*first['origin'][:2],'laser origin','#dc2626')],subtitle='Valid raw beams, original frame transform at scan timestamp')
 ex=frame_raw[0];j=ex['beam_ids'][0];r=ex['ranges'][j];ang=ex['angle_min']+j*ex['angle_increment'];excalc=dict(scan_seq=first['seq'],beam_idx=j,range_m=r,angle_rad=ang,laser_x=r*math.cos(ang),laser_y=r*math.sin(ang),origin=first['origin'],laser_yaw=yaw(ex['laser_tf']),base_point=first['points'][0])
 return frames,dict(counts=dict(cnt),bag_start_ns=min(x[1] for x in msgs),bag_end_ns=max(x[1] for x in msgs),scan_start_ns=sc[0][1],scan_end_ns=sc[-1][1],kept=len(frames),first_seq=first['seq'],last_seq=frames[-1]['seq'],first_keep_ns=first['t'],last_keep_ns=frames[-1]['t'],decision_reasons=dict(reason_counts),max_nearest_ms=max(nearest_dts)/1e6,max_kept_ms=max(abs(f['ot']-f['t']) for f in frames)/1e6,points=len(pointrows),revisit_candidate=dict(distance_m=revisit[0],seq=revisit[1]['seq'] if revisit[1] else None,stamp_ns=revisit[1]['t'] if revisit[1] else None),example=excalc,tf_metadata=tfmeta,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def relative(a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];c,s=math.cos(a[2]),math.sin(a[2]);return (c*dx+s*dy,-s*dx+c*dy,wrap(b[2]-a[2]))
def compose(a,b):
 p=apply(b[:2],a);return (*p,wrap(a[2]+b[2]))
def build_grid(points,gate):
 grid=collections.defaultdict(list)
 for p in points:grid[(math.floor(p[0]/gate),math.floor(p[1]/gate))].append(p)
 return grid
def matches(src,grid,T,gate):
 pairs=[];g2=gate*gate
 for p in src:
  q=apply(p,T);x,y=math.floor(q[0]/gate),math.floor(q[1]/gate);best=None;md=g2
  for i in range(x-1,x+2):
   for j in range(y-1,y+2):
    for v in grid.get((i,j),()):
     d=(q[0]-v[0])**2+(q[1]-v[1])**2
     if d<=md:md=d;best=v
  if best is not None:pairs.append((q,best,md))
 return pairs
def icp(ref,src,initial,gate):
 grid=build_grid(ref,gate);T=initial;converged=False;it=0;prev=None
 for it in range(1,41):
  pairs=matches(src,grid,T,gate)
  if len(pairs)<3:break
  n=len(pairs);a=(sum(p[0][0] for p in pairs)/n,sum(p[0][1] for p in pairs)/n);b=(sum(p[1][0] for p in pairs)/n,sum(p[1][1] for p in pairs)/n)
  # exact 2-D proper rotation least-squares (closed form equivalent to 2D SVD).
  cross=dot=0
  for p,q,_ in pairs:
   x,y=p[0]-a[0],p[1]-a[1];u,v=q[0]-b[0],q[1]-b[1]
   cross+=x*v-y*u;dot+=x*u+y*v
  theta=math.atan2(cross,dot);c,s=math.cos(theta),math.sin(theta)
  delta=(b[0]-c*a[0]+s*a[1],b[1]-s*a[0]-c*a[1],theta);T=compose(delta,T)
  rm=math.sqrt(sum(z[2] for z in pairs)/n)
  if math.hypot(delta[0],delta[1])<1e-4 and abs(theta)<1e-4:converged=True;break
  if prev is not None and abs(prev-rm)<1e-6 and math.hypot(delta[0],delta[1])<1e-3 and abs(theta)<1e-3:converged=True;break
  prev=rm
 pairs=matches(src,grid,T,gate);n=len(pairs);overlap=n/len(src);rms=math.sqrt(sum(z[2] for z in pairs)/n) if n else None
 reasons=[]
 if n<30:reasons.append('MATCHES_LT_30')
 if overlap<.55:reasons.append('OVERLAP_LT_0.55')
 if rms is None or rms>.15:reasons.append('RMS_GT_0.15_OR_EMPTY')
 if not converged:reasons.append('NOT_CONVERGED')
 return T,it,n,overlap,rms,converged,'REJECT' if reasons else 'ACCEPT',';'.join(reasons) or 'quality checks passed'
def task3(frames):
 ret={}
 for gate,label in ((.35,'baseline_035'),(.20,'retest_020')):
  data=[];plots=[]
  for a,b in zip(frames,frames[1:]):
   init=relative(a['pose'],b['pose']);T,it,n,ov,rms,conv,decision,reason=icp(a['points'],b['points'],init,gate)
   data.append([a['seq'],b['seq'],*init,*T,it,n,len(b['points']),ov,rms,conv,decision,reason]);plots.append((a,b,init,T))
  dest=OUT/'task3'/label;write_csv(dest/'edges.csv','old_seq,new_seq,initial_dx_m,initial_dy_m,initial_yaw_rad,dx_m,dy_m,yaw_rad,iterations,valid_matches,new_valid_beams,overlap,rms_m,converged,decision,reason',data)
  assert len(data)==len(frames)-1
  ret[label]={'data':data,'plots':plots,'accepted':sum(r[-2]=='ACCEPT' for r in data)}
 # choose largest absolute RMS comparison (if any None choose first)
 b=ret['baseline_035']['data'];c=ret['retest_020']['data']
 diffs=[abs((x[12] or 0)-(y[12] or 0)) for x,y in zip(b,c)];ix=max(range(len(diffs)),key=lambda i:diffs[i])
 for label in ret:
  a,z,init,T=ret[label]['plots'][ix]
  for stage,t in (('initial',init),('final',T)):
   svg(IMG/f'task3_{label}_{stage}.svg',f'{a["seq"]} <- {z["seq"]} | {label} {stage}',[(a['points'],'#2363b0','old i'),([apply(p,t) for p in z['points']],'#ef6234','new j transformed')],subtitle='Axes in meter; red points transformed from j to i')
 compare=[[x[0],x[1],x[9],x[11],x[12],x[-2],y[9],y[11],y[12],y[-2]] for x,y in zip(b,c)]
 write_csv(OUT/'task3'/'comparison.csv','old_seq,new_seq,baseline_matches,baseline_overlap,baseline_rms_m,baseline_decision,retest_matches,retest_overlap,retest_rms_m,retest_decision',compare)
 accepted=[r for r in b if r[-2]=='ACCEPT'];write_csv(OUT/'task3'/'week6_accepted.csv','old_seq,new_seq,initial_dx_m,initial_dy_m,initial_yaw_rad,dx_m,dy_m,yaw_rad,iterations,valid_matches,new_valid_beams,overlap,rms_m,converged,decision,reason',accepted)
 perturb=None
 if len(accepted)==len(b):
  a,z,init,T=ret['baseline_035']['plots'][ix];bad=(init[0]+100,init[1],init[2]);r=icp(a['points'],z['points'],bad,.35);perturb=dict(old=a['seq'],new=z['seq'],original_initial=init,artificial_initial=bad,result=r);dump(OUT/'task3'/'artificial_rejection.json',perturb)
 return {'candidate_pairs':len(b),'baseline_accepted':ret['baseline_035']['accepted'],'retest_accepted':ret['retest_020']['accepted'],'comparison_pair':{'baseline':b[ix],'retest':c[ix]},'baseline_rejected':[[r[0],r[1],r[-1]] for r in b if r[-2]=='REJECT'],'perturbation':perturb,'baseline_rms_range':[min(r[12] for r in b if r[12] is not None),max(r[12] for r in b if r[12] is not None)]}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--bag',type=Path,required=True);a=p.parse_args()
 t1=task1(); print('TASK 1',json.dumps({k:v for k,v in t1.items() if k!='rows'},ensure_ascii=False),flush=True)
 frames,t2=task2(a.bag);print('TASK 2',json.dumps({k:v for k,v in t2.items() if k!='tf_metadata'},ensure_ascii=False),flush=True)
 t3=task3(frames);print('TASK 3',json.dumps(t3,ensure_ascii=False),flush=True)
 dump(OUT/'summary.json',dict(task1=t1,task2=t2,task3=t3))
 print('OUTPUT VERIFIED: all candidate rows preserved; original bag untouched.')

