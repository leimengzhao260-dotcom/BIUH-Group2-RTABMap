"""Week5: 房间投影与 DT-mini 录包读取。长度 m，角度 rad，时间 ns。"""
import csv
from bisect import bisect_left
from collections import defaultdict
from math import atan2, cos, sin, radians, hypot
import numpy as np
from scipy.spatial.transform import Rotation
from rosbags.rosbag1 import Reader
from rosbags.typesys import Stores, get_typestore, get_types_from_msg
import matplotlib.pyplot as plt


def save(path, rows):
    if not rows:
        raise ValueError(f'无数据: {path}')
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def room(src, out, images):
    with src.open() as f:
        frames = list(csv.DictReader(f))
    checks = []
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot([0,6,6,0,0], [0,0,4,4,0], color='#24394e', lw=2)
    for row in frames:
        x, y, yaw = map(float, (row['x_m'],row['y_m'],row['yaw_deg']))
        if not (0<x<6 and 0<y<4):
            raise ValueError('车体超出房间')
        ax.scatter(x,y,s=30,c='#172538',zorder=4)
        for side,offset,color in [('left',90,'#007865'),('front',0,'#225ec0'),('right',-90,'#cb551f')]:
            a = radians(yaw+offset)
            u,v = cos(a),sin(a)
            options = []
            if abs(u)>1e-12:
                options.append(((6-x)/u,'east') if u>0 else (-x/u,'west'))
            if abs(v)>1e-12:
                options.append(((4-y)/v,'north') if v>0 else (-y/v,'south'))
            expected,wall = min(options)
            d = float(row[f'r_{side}_m'])
            if not np.isfinite(d) or d<0:
                raise ValueError('测距无效')
            X,Y = x+d*u,y+d*v
            error = abs({'east':X-6,'west':X,'north':Y-4,'south':Y}[wall])
            inside = (-1e-9<=Y<=4+1e-9 if wall in ('east','west') else -1e-9<=X<=6+1e-9)
            checks.append(dict(scan_id=row['scan_id'],beam=side,yaw_deg=yaw,angle_rad=a,
                               x_m=x,y_m=y,range_m=d,end_x_m=X,end_y_m=Y,wall=wall,
                               expected_m=expected,error_m=error,on_segment=inside and error<=1e-9))
            ax.plot([x,X],[y,Y],color=color,alpha=.64,lw=1.5,label=side if len(checks)<=3 else None)
            ax.scatter(X,Y,color=color,s=50,marker='x',zorder=5)
    ax.plot([float(r['x_m']) for r in frames],[float(r['y_m']) for r in frames],
            'k--',label='path',lw=1.5)
    ax.set(aspect='equal',xlabel='x (m)',ylabel='y (m)',title=f'6 m x 4 m     /     {len(frames)} poses     /     {len(checks)} rays')
    ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,-.12))
    fig.savefig(images/'room.png',dpi=150,bbox_inches='tight')
    plt.close(fig)
    save(out/'rays.csv',checks)
    print('rays',len(checks),'max error',max(r['error_m'] for r in checks))


def stamp(m):
    t = m.header.stamp
    return t.sec*10**9+t.nanosec


def pose(p,q):
    return (p.x,p.y,atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z)))


def nearest(times,t):
    k = bisect_left(times,t)
    return min(times[max(0,k-1):k+1], key=lambda u:(abs(u-t),u))


def valid(r,lo,hi):
    return np.flatnonzero(np.isfinite(r) & (r>=lo) & (r<=hi))


def read_bag(path,out):
    store = get_typestore(Stores.ROS1_NOETIC)
    groups = defaultdict(list)
    counts = []
    with Reader(path) as reader:
        for conn in reader.connections:
            store.register(get_types_from_msg(conn.msgdef.data,conn.msgtype))
        for conn,record,b in reader.messages():
            msg = store.deserialize_ros1(b,conn.msgtype)
            for m in msg.transforms if conn.topic.startswith('/tf') else [msg]:
                key = (conn.topic,m.header.frame_id,getattr(m,'child_frame_id',''),conn.msgtype)
                groups[key].append((stamp(m),record,m))
    tf,scans,odom = {},[],{}
    transforms = []
    for (topic,parent,child,kind),rows in groups.items():
        rows.sort(key=lambda r:r[0])
        counts.append(dict(topic=topic,type=kind,parent=parent,child=child,count=len(rows),
                           first_ns=rows[0][0],last_ns=rows[-1][0],bag_first_ns=rows[0][1],bag_last_ns=rows[-1][1]))
        a,b = parent.lstrip('/'),child.lstrip('/')
        if topic=='/scan' and a=='laser_frame':
            scans = rows
        elif topic=='/odom' and (a,b)==('odom','base_link'):
            odom = {t:pose(m.pose.pose.position,m.pose.pose.orientation) for t,_,m in rows}
        elif topic in ('/tf','/tf_static'):
            tf[a,b] = [r[0] for r in rows]
            if topic=='/tf_static' or b=='laser_frame':
                for t,_,m in rows:
                    p,q = m.transform.translation,m.transform.rotation
                    transforms.append(dict(topic=topic,parent=a,child=b,t_ns=t,x=p.x,y=p.y,z=p.z,
                                           qx=q.x,qy=q.y,qz=q.z,qw=q.w))
    save(out/'topics.csv',counts)
    save(out/'extrinsics.csv',transforms)
    laser = [r for r in transforms if (r['parent'],r['child'])==('base_link','laser_frame')]
    if not laser or not scans or not odom:
        raise ValueError('缺少扫描、里程计或雷达外参')
    values = np.array([[r[k] for k in ('x','y','z','qx','qy','qz','qw')] for r in laser])
    if not np.all(values==values[0]):
        raise ValueError('该包外参发生变化，不能采用常量外参')
    offset = values[0,:3]
    rot = Rotation.from_quat(values[0,3:]).as_matrix()
    times = sorted(odom)
    start = odom[times[0]]
    track = [(u,*odom[u],hypot(odom[u][0]-start[0],odom[u][1]-start[1])) for u in times]
    near = [r for r in track if r[0]-times[0]>40e9 and r[-1]<=.65]
    if near:
        print('candidate return (s)', (near[0][0]-times[0])/1e9, (near[-1][0]-times[0])/1e9,
              'closest m',min(r[-1] for r in near))
    save(out/'trajectory.csv',[dict(t_ns=t,x=x,y=y,yaw=a,from_start=d) for t,x,y,a,d in track[::10]])
    audit,keys,points,archive = [],[],[],{}
    ref = None
    for num,(t,record,m) in enumerate(scans,1):
        sid = f'L{num:04d}'
        u = nearest(times,t)
        x,y,yaw = odom[u]
        idx = valid(m.ranges,m.range_min,m.range_max)
        gaps = []
        brackets = {}
        for edge in [('odom','base_link'),('base_link','laser_frame')]:
            ticks = tf.get(edge,[])
            if not ticks or not ticks[0]<=t<=ticks[-1]:
                gaps.append('missing_'+'_'.join(edge))
            else:
                k = bisect_left(ticks,t)
                brackets[edge[1]+'_before_ns'] = ticks[k] if ticks[k]==t else ticks[k-1]
                brackets[edge[1]+'_after_ns'] = ticks[k]
        if abs(u-t)>100_000_000:
            gaps.append('timeout')
        if not len(idx):
            gaps.append('no_beams')
        dist = hypot(x-ref['x'],y-ref['y']) if ref else None
        if not gaps and dist is not None and dist<.30:
            gaps.append('short')
        row = dict(id=sid,seq=m.header.seq,scan_ns=t,odom_ns=u,dt_ns=abs(u-t),bag_ns=record,
                   x=x,y=y,yaw=yaw,world='odom',body='base_link',laser=m.header.frame_id,
                   ref=ref['id'] if ref else '',distance_m=dist,valid=len(idx),total=len(m.ranges),
                   angle_min=m.angle_min,step=m.angle_increment,lo=m.range_min,hi=m.range_max,
                   origin_x=offset[0] if not gaps or gaps==['short'] else '',
                   origin_y=offset[1] if not gaps or gaps==['short'] else '',
                   origin_z=offset[2] if not gaps or gaps==['short'] else '',
                   decision='|'.join(gaps) or 'keep')
        for frame in ('base_link','laser_frame'):
            for suffix in ('_before_ns','_after_ns'):
                row[frame+suffix] = brackets.get(frame+suffix,'')
        audit.append(row)
        archive[sid+'_idx'] = idx.astype(np.int32)
        if gaps and gaps!=['short']:
            continue
        angles = m.angle_min+idx*m.angle_increment
        r = m.ranges[idx]
        xyz = np.column_stack((r*np.cos(angles),r*np.sin(angles),np.zeros(len(r))))@rot.T+offset
        if not gaps:
            archive[sid+'_ranges'] = r
            archive[sid+'_xyz'] = xyz
            keys.append(row)
            points.append(xyz[:,:2])
            ref = row
    save(out/'frames.csv',audit)
    save(out/'real_keyframes.csv',keys)
    np.savez_compressed(out/'scans.npz',**archive)
    print('scans',len(audit),'kept',len(keys),'extrinsic',values[0])
    return keys,points
