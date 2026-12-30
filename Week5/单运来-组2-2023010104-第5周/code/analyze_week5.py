#!/usr/bin/env python3
"""Week5 room-beam projection and adjacent-frame point-to-point ICP."""
import argparse
import csv
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def rows(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi


def ray_box(x, y, yaw, distance, width=6.0, height=4.0):
    dx, dy = math.cos(yaw), math.sin(yaw)
    options = []
    if dx > 1e-12: options.append(((width-x)/dx,'x=6'))
    if dx < -1e-12: options.append(((0-x)/dx,'x=0'))
    if dy > 1e-12: options.append(((height-y)/dy,'y=4'))
    if dy < -1e-12: options.append(((0-y)/dy,'y=0'))
    positive = [(d,w) for d,w in options if d >= -1e-10]
    hit, wall = min(positive, key=lambda z:z[0])
    endx, endy = x + distance*dx, y + distance*dy
    if wall.startswith('x='):
        err=abs(endx-float(wall[2:])); along=endy
        span_ok=-1e-8 <= along <= height+1e-8
    else:
        err=abs(endy-float(wall[2:])); along=endx
        span_ok=-1e-8 <= along <= width+1e-8
    return endx,endy,wall,err,span_ok,hit


def project_three_beams(keyframes, output):
    checks=[]; plot=[]
    angles=(('left',90),('front',0),('right',-90))
    for row in keyframes:
        x,y=float(row['x_m']),float(row['y_m']); yaw=math.radians(float(row['yaw_deg']))
        plot.append((x,y,row['scan_id'],yaw))
        for direction,rel in angles:
            dist=float(row['r_'+direction+'_m']); world=yaw+math.radians(rel)
            ex,ey,wall,err,span,first=ray_box(x,y,world,dist)
            checks.append({'scan_id':row['scan_id'],'direction':direction,'start_x_m':f'{x:.6f}','start_y_m':f'{y:.6f}',
                           'end_x_m':f'{ex:.6f}','end_y_m':f'{ey:.6f}','target_wall':wall,'wall_distance_m':f'{abs(dist-first):.9f}',
                           'hitpoint_wall_error_m':f'{err:.9f}','on_wall_segment':str(span).lower(),'first_wall':first})
    with open(output/'task1_beam_check.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(checks[0]));w.writeheader();w.writerows(checks)
    fig,ax=plt.subplots(figsize=(8,6)); ax.plot([0,6,6,0,0],[0,0,4,4,0],color='black',lw=2)
    colors={'left':'#1976d2','front':'#2e7d32','right':'#d32f2f'}
    for row in keyframes:
        x,y=float(row['x_m']),float(row['y_m']); yaw=math.radians(float(row['yaw_deg']))
        ax.scatter([x],[y],s=26,color='#222222');ax.annotate(row['scan_id'],(x,y),xytext=(4,4),textcoords='offset points',fontsize=8)
        for direction,rel in angles:
            d=float(row['r_'+direction+'_m']); a=yaw+math.radians(rel); ex=x+d*math.cos(a);ey=y+d*math.sin(a)
            ax.plot([x,ex],[y,ey],color=colors[direction],alpha=.68,lw=1.2);ax.scatter([ex],[ey],s=14,color=colors[direction])
    ax.set(xlim=(-.2,6.2),ylim=(-.2,4.2),xlabel='X (m)',ylabel='Y (m)',title='Week4 three-beam projections into the 6 × 4 m room')
    ax.set_aspect('equal');ax.grid(True,alpha=.2);fig.tight_layout();fig.savefig(output/'task1_room_beams.png',dpi=170);plt.close(fig)
    return checks


def load_scan(path):
    out=[]
    with open(path,newline='',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['valid']=='1': out.append((float(r['x_base_m']),float(r['y_base_m'])))
    return np.asarray(out,dtype=float)


def transform(points, pose):
    x,y,a=pose;c,s=math.cos(a),math.sin(a)
    return points @ np.array([[c,s],[-s,c]]) + np.array([x,y])


def pose_between(old,new):
    dx,dy=new['x_m']-old['x_m'],new['y_m']-old['y_m']; a=float(old['yaw_rad'])
    c,s=math.cos(a),math.sin(a)
    return np.array([c*dx+s*dy,-s*dx+c*dy,wrap(float(new['yaw_rad'])-a)])


def nearest_grid(source, target, max_distance):
    cell=max_distance
    grid={}
    for i,p in enumerate(target): grid.setdefault((math.floor(p[0]/cell),math.floor(p[1]/cell)),[]).append(i)
    src_i=[]; dst_i=[]; lim2=max_distance*max_distance
    for i,p in enumerate(source):
        gx,gy=math.floor(p[0]/cell),math.floor(p[1]/cell); best=lim2; bi=None
        for xx in range(gx-1,gx+2):
            for yy in range(gy-1,gy+2):
                for j in grid.get((xx,yy),()):
                    d=target[j]-p; d2=float(d@d)
                    if d2 < best: best,bi=d2,j
        if bi is not None: src_i.append(i);dst_i.append(bi)
    return np.asarray(src_i,dtype=int),np.asarray(dst_i,dtype=int)


def rigid_delta(source,target):
    cs=source.mean(axis=0);ct=target.mean(axis=0)
    h=(source-cs).T@(target-ct);u,_,vt=np.linalg.svd(h);r=vt.T@u.T
    if np.linalg.det(r)<0: vt[-1,:]*=-1;r=vt.T@u.T
    t=ct-r@cs; angle=math.atan2(r[1,0],r[0,0])
    return np.array([t[0],t[1],angle])


def icp(old_points,new_points,initial,max_distance,max_iter=80):
    pose=np.array(initial,dtype=float);converged=False;iterations=0
    for it in range(1,max_iter+1):
        moved=transform(new_points,pose);si,ti=nearest_grid(moved,old_points,max_distance)
        if len(si)<3: break
        delta=rigid_delta(moved[si],old_points[ti]); pose=transform(pose[:2][None,:],delta)[0].tolist()+[wrap(pose[2]+delta[2])]
        pose=np.asarray(pose);iterations=it
        if math.hypot(delta[0],delta[1])<1e-5 and abs(delta[2])<1e-5:
            converged=True;break
    final=transform(new_points,pose);si,ti=nearest_grid(final,old_points,max_distance)
    err=final[si]-old_points[ti] if len(si) else np.empty((0,2))
    rmse=float(np.sqrt(np.mean(np.sum(err*err,axis=1)))) if len(si) else float('inf')
    # Each source beam contributes at most one match, so this is source-frame coverage.
    overlap=len(si)/float(max(1,len(new_points)))
    return {'pose':pose,'iterations':iterations,'converged':converged,'matches':len(si),'overlap':overlap,'rmse':rmse,'aligned':final}


def read_frames(data):
    frames=rows(data/'keyframes.csv')
    for r in frames:
        for k in ('x_m','y_m','yaw_rad'):r[k]=float(r[k])
        r['points']=load_scan(data/r['scan_file'])
    return frames


def register_all(data,out,max_distance):
    frames=read_frames(data);results=[];overlay=[]
    for i in range(len(frames)-1):
        old,new=frames[i],frames[i+1];init=pose_between(old,new)
        res=icp(old['points'],new['points'],init,max_distance)
        reason=[]
        if not res['converged']:reason.append('not_converged')
        if res['matches']<30:reason.append('matches_below_30')
        if res['overlap']<0.20:reason.append('overlap_below_0.20')
        if res['rmse']>0.18:reason.append('rmse_above_0.18m')
        accepted=not reason
        results.append({'old_scan_id':old['scan_id'],'new_scan_id':new['scan_id'],'initial_x_m':f'{init[0]:.9f}','initial_y_m':f'{init[1]:.9f}','initial_yaw_rad':f'{init[2]:.12f}',
                        'relative_x_m':f'{res["pose"][0]:.9f}','relative_y_m':f'{res["pose"][1]:.9f}','relative_yaw_rad':f'{res["pose"][2]:.12f}',
                        'iterations':res['iterations'],'converged':str(res['converged']).lower(),'correspondences':res['matches'],'overlap_ratio':f'{res["overlap"]:.6f}',
                        'rmse_m':f'{res["rmse"]:.9f}','max_nn_distance_m':f'{max_distance:.3f}','decision':'accept' if accepted else 'reject','reason':'accepted' if accepted else ';'.join(reason),
                        'old_point_count':len(old['points']),'new_point_count':len(new['points']),'overlap_denominator':'new_point_count'})
        overlay.append((old,new,init,res))
    out.mkdir(parents=True,exist_ok=True)
    write_results(out/'constraints.csv',results)
    accepted=[r for r in results if r['decision']=='accept']
    write_results(out/'accepted_edges_week6.csv',accepted)
    return frames,results,overlay


def write_results(path,records):
    if not records:return
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)


def plot_overlay(pairs,path,title):
    n=len(pairs)
    chosen=sorted(set(i for i in (0,n//2,n-1) if 0 <= i < n))
    shown=[pairs[i] for i in chosen]
    nshow=len(shown);cols=3 if nshow>=3 else max(1,nshow);rows_n=math.ceil(nshow/cols)
    fig,axs=plt.subplots(rows_n,cols,figsize=(15,5*rows_n));axs=np.asarray(axs).reshape(-1)
    for ax,(old,new,init,res) in zip(axs,shown):
        target=old['points'];before=transform(new['points'],init);after=res['aligned']
        ax.scatter(target[:,0],target[:,1],s=2,label='old i',alpha=.7);ax.scatter(before[:,0],before[:,1],s=2,label='new j initial',alpha=.45);ax.scatter(after[:,0],after[:,1],s=2,label='new j registered',alpha=.5)
        ax.set_aspect('equal');ax.grid(alpha=.2);ax.set_title(f"{old['scan_id']} ← {new['scan_id']} | RMSE {res['rmse']:.3f} m / {res['matches']} pairs")
    for ax in axs[nshow:]:ax.axis('off')
    if nshow:axs[0].legend(markerscale=3)
    fig.suptitle(title);fig.tight_layout();fig.savefig(path,dpi=160);plt.close(fig)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',default='data');ap.add_argument('--out',default='results');ap.add_argument('--max-distance',type=float,default=.50)
    a=ap.parse_args();data=Path(a.data);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    key=rows(data/'week4_keyframes.csv');checks=project_three_beams(key,out)
    print('Task1 rows',len(checks),'expected',3*len(key),'max wall error',max(float(x['hitpoint_wall_error_m']) for x in checks))
    frames,results,pairs=register_all(data,out/'baseline',a.max_distance)
    plot_overlay(pairs,out/'icp_before_after.png','ICP: odometry initial pose vs registered adjacent scans')
    print('ICP keyframes',len(frames),'candidate constraints',len(results),'accepted',sum(r['decision']=='accept' for r in results),'rejected',sum(r['decision']=='reject' for r in results))
    print('baseline',[(x['old_scan_id'],x['new_scan_id'],x['decision'],x['reason'],x['correspondences'],x['rmse_m']) for x in results])


if __name__=='__main__':main()
