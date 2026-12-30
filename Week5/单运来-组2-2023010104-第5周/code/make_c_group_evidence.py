#!/usr/bin/env python3
"""Build a concise evidence figure from the real bag-derived audit CSV."""
import csv
from datetime import datetime, timezone, timedelta
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    root=Path(__file__).resolve().parent
    data=root/'data'; out=root.parent/'imgs'/'c_group_start_0_10s.png'
    summary={}
    for line in (data/'bag_summary.txt').read_text(encoding='utf-8').splitlines():
        if '=' in line:
            k,v=line.split('=',1);summary[k]=v
    audit=list(csv.DictReader((data/'scan_audit.csv').open(encoding='utf-8')))
    first=min(int(r['scan_stamp_ns']) for r in audit)
    selected=[]
    for r in audit:
        elapsed=(int(r['scan_stamp_ns'])-first)/1e9
        if 0 <= elapsed <= 10.0:
            selected.append((elapsed,float(r['x_m']),float(r['y_m']),int(r['valid_beams']),r['decision']))
    rec_start=datetime.fromtimestamp(int(summary['bag_record_start_ns'])/1e9,timezone.utc).astimezone(timezone(timedelta(hours=8)))
    fig,(ax,ay)=plt.subplots(2,1,figsize=(10,7),sharex=True)
    t=[r[0] for r in selected];xs=[r[1] for r in selected];ys=[r[2] for r in selected];v=[r[3] for r in selected]
    ax.plot(t,xs,color='#1565c0',lw=1.5,label='odom x (m)');ax.scatter(t,xs,s=10,color='#1565c0')
    ax.plot(t,ys,color='#ef6c00',lw=1.5,label='odom y (m)');ax.scatter(t,ys,s=10,color='#ef6c00')
    ax.set_ylabel('position (m)');ax.set_title('Recorded odometry in the first 10 seconds');ax.grid(alpha=.25);ax.legend(ncol=2,fontsize=9)
    ay.plot(t,v,color='#6a1b9a',lw=1.3);ay.scatter(t,v,s=10,color='#6a1b9a');ay.set_xlim(0,10);ay.set_xlabel('seconds from first /scan header stamp');ay.set_ylabel('valid ranges / 1000 beams');ay.grid(alpha=.25);ay.set_title(f'{len(selected)} scans; {sum(v)} valid ranges total')
    fig.suptitle(f'C group evidence · bag recording starts {rec_start:%Y-%m-%d %H:%M:%S.%f} CST\nfirst scan header is the 0 s reference; startup TF gaps are listed in scan_audit.csv',fontsize=11)
    fig.tight_layout(rect=(0,0,1,.91));fig.savefig(out,dpi=180);plt.close(fig)
    print('saved',out,'scans',len(selected),'t_last',selected[-1][0],'valid_ranges',sum(v))


if __name__=='__main__':main()
