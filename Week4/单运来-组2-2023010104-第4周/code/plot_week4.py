"""Plot simulation geometry and two selections from the generated CSV files."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from week4 import ODOM_FIELDS, PAIR_FIELDS, read_csv


def plot(data, output):
    output.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.unicode_minus':False,'figure.dpi':150})
    route = read_csv(data/'odom.csv', ODOM_FIELDS)
    xs = [float(p['x_m']) for p in route]
    ys = [float(p['y_m']) for p in route]
    fig, ax = plt.subplots(figsize=(8,5.8))
    ax.add_patch(Rectangle((0,0),6,4,fill=False,lw=2,color='#293649'))
    ax.plot(xs,ys,'o-',ms=4,color='#047b81',label='Simulated odometry')
    ax.annotate('90° CCW turn in place',(1.6,1.2),(2.2,.63),arrowprops={'arrowstyle':'->'})
    ax.annotate('',(1.46,1.2),(1.25,1.2),arrowprops={'arrowstyle':'->','color':'#047b81','lw':2})
    ax.annotate('',(1.6,2.13),(1.6,1.69),arrowprops={'arrowstyle':'->','color':'#047b81','lw':2})
    ax.annotate('Origin (0, 0)',(0,0),(.35,-.22),arrowprops={'arrowstyle':'->'})
    ax.text(3,4.12,'North wall, y = 4 m',ha='center')
    ax.text(3,.06,'South wall, y = 0 m',ha='center',va='bottom')
    ax.text(.08,2,'West wall, x = 0 m',rotation=90,va='center',ha='left')
    ax.text(5.91,2,'East wall, x = 6 m',rotation=90,va='center',ha='right')
    for x,y,label in [(1.1,4,'Left 2.80 m'),(6,1.2,'Front 4.90 m'),(1.1,0,'Right 1.20 m')]:
        ax.plot([1.1,x],[1.2,y],'--',color='#b86a36',alpha=.8)
        ax.text((1.1+x)/2+.07,(1.2+y)/2+.08,label,color='#83431e')
    ax.set(xlim=(-.28,6.3),ylim=(-.38,4.4),xlabel='X / m →',ylabel='Y / m →',title='Simulated room and three scan rays at t = 1000 ms')
    ax.set_aspect('equal')
    ax.legend(loc='upper right')
    fig.savefig(output/'room.png',bbox_inches='tight')
    plt.close(fig)

    fig, axes = plt.subplots(1,2,figsize=(10,6),sharex=True,sharey=True)
    for ax,threshold,name in zip(axes,('0.50','0.30'),('keyframes_050.csv','keyframes.csv')):
        frames = read_csv(data/name,PAIR_FIELDS)
        ax.plot(xs,ys,'o-',ms=3,color='#83939f',label='Odometry positions')
        ax.scatter([float(r['x_m']) for r in frames],[float(r['y_m']) for r in frames],
                   s=69,color='#047b81',edgecolor='white',zorder=3,label='Kept keyframes')
        for r in frames:
            x,y = (float(r[k]) for k in ('x_m','y_m'))
            ax.annotate(str(r['scan_t_ms']),(x,y),xytext=(7,4),textcoords='offset points',fontsize=8)
        ax.set(title=f'Threshold {threshold} m | {len(frames)} kept',xlabel='X / m',
               xlim=(.98,1.85),ylim=(1.08,2.43))
        ax.set_aspect('equal')
        ax.grid(alpha=.25)
        ax.legend(loc='upper left',fontsize=8)
    axes[0].set_ylabel('Y / m')
    fig.suptitle('Same paired input, independent thresholds (scan time in ms)')
    fig.tight_layout(rect=(0,0,1,.93))
    fig.savefig(output/'keyframe-comparison.png',bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    plot(args.data,args.output)
    print('Generated room.png and keyframe-comparison.png.')
