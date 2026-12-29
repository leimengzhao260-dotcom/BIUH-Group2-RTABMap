"""检查固定输入下的几何、选帧、边方向和质量统计。"""
import csv
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from main import rotation, register, rigid
from prepare import valid, nearest

root = Path(__file__).resolve().parents[1]/'results'


def rows(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))


def verify():
    assert nearest([1,3],2)==1
    assert valid(np.array([0,1,2,3,np.inf,np.nan]),1,2).tolist()==[1,2]
    a = np.array([[0,0],[1,2],[2,-1],[4,1]],float)
    b = a@rotation(.42).T+[.3,-.5]
    R,t = rigid(a,b)
    assert np.allclose(a@R.T+t,b)
    assert register(a,b,(np.eye(2),np.ones(2)*200),.20)['decision']=='reject'
    rays = rows('rays.csv')
    assert len(rays)==24 and all(r['on_segment']=='True' for r in rays)
    frames,keys = rows('frames.csv'),rows('real_keyframes.csv')
    assert len(frames)==582 and len(keys)==40
    assert [f for f in frames if f['decision']=='keep']==keys
    assert 'missing' in frames[0]['decision'] and 'missing' in frames[1]['decision']
    z = np.load(root/'scans.npz')
    ref = None
    for f in frames:
        assert len(z[f['id']+'_idx'])==int(f['valid'])
        if 'missing' in f['decision']:
            continue
        for name in ('base_link','laser_frame'):
            assert int(f[name+'_before_ns'])<=int(f['scan_ns'])<=int(f[name+'_after_ns'])
        assert abs(int(f['scan_ns'])-int(f['odom_ns']))==int(f['dt_ns'])<=100000000
        p = np.array([float(f['x']),float(f['y'])])
        keep = ref is None or np.linalg.norm(p-ref)>=.30
        assert keep==(f['decision']=='keep')
        if keep:
            ref=p
            k=f['id']
            angles=float(f['angle_min'])+z[k+'_idx']*float(f['step'])+.06
            xy=z[k+'_ranges'][:,None]*np.column_stack((np.cos(angles),np.sin(angles)))+[.19,0]
            assert np.allclose(xy,z[k+'_xyz'][:,:2])
    for folder in ('baseline','retest'):
        edges=rows(folder+'/edges.csv')
        assert len(edges)==len(keys)-1
        assert rows(folder+'/week6.csv')==[e for e in edges if e['decision']=='accept']
        for e,i,j in zip(edges,keys,keys[1:]):
            assert (e['i'],e['j'])==(i['id'],j['id'])
            old,new=[z[f['id']+'_xyz'][:,:2] for f in (i,j)]
            q=new@rotation(float(e['yaw'])).T+[float(e['x']),float(e['y'])]
            d=cdist(q,old).min(1)
            d=d[d<=float(e['gate_m'])]
            assert len(d)==int(e['matches']) and len(d)/len(q)==float(e['overlap'])
            if len(d):
                assert abs(np.sqrt(np.mean(d*d))-float(e['rmse_m']))<1e-9
    print('PASS: 24 rays, 582 scans, 40 keyframes, 78 edge checks')


if __name__=='__main__':
    verify()
