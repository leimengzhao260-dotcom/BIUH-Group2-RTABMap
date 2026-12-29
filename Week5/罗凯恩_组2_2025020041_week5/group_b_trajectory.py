"""Week 5 B group: offline scan/odometry trajectory evidence, from task2 CSVs.
The ROS1 bag record time origin is the earliest ROSBAG chunk start timestamp.
Only the plot is cropped. The source point data are unchanged.
Uses Python standard library only.
"""
from pathlib import Path
from collections import defaultdict
from bisect import bisect_left
from html import escape
import argparse
import csv
import math

ROOT = Path(__file__).resolve().parent
BAG_START_NS = 1797390472883329130
BAG_END_NS = 1797390531053028805
XMIN, XMAX, YMIN, YMAX = -16.0, -6.0, -9.0, 1.0

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def time_s(row):
    return (int(row["scan_bag_ns"]) - BAG_START_NS) / 1e9

def valid(row):
    return bool(row["tf_method"]) and int(row["valid_beams"]) > 0 and int(row["dt_ns"]) <= 100000000

def build(input_dir, outdir):
    frames = read_rows(input_dir / "real_frame_log.csv")
    frames = sorted(frames, key=time_s)
    keys = {r["scan_id"]: r for r in read_rows(input_dir / "real_keyframes.csv")}
    rays = read_rows(input_dir / "real_scan_points.csv")
    good = [r for r in frames if valid(r)]
    traj = [(time_s(r), float(r["x_m"]), float(r["y_m"])) for r in frames]
    times = [row[0] for row in traj]

    def nearest(s):
        i = bisect_left(times, s)
        ix = min((k for k in (i-1, i) if 0 <= k < len(times)),
                 key=lambda k: abs(times[k]-s))
        return traj[ix]

    early = [p for p in traj if p[0] <= 10]
    late = [p for p in traj if p[0] >= 49]
    gap = math.dist(traj[0][1:], traj[-1][1:])
    length = sum(math.dist(a[1:], b[1:]) for a,b in zip(traj,traj[1:]))
    # Transform each retained scan's hit points from base_link to odom
    # at its paired odometry pose. This is not a SLAM-corrected map.
    points = []
    for beam in rays:
        f = keys[beam["scan_id"]]
        a = float(f["yaw_rad"])
        bx,by = float(beam["base_x_m"]),float(beam["base_y_m"])
        x = float(f["x_m"]) + math.cos(a)*bx - math.sin(a)*by
        y = float(f["y_m"]) + math.sin(a)*bx + math.cos(a)*by
        if XMIN <= x <= XMAX and YMIN <= y <= YMAX:
            points.append((x,y))

    outdir.mkdir(parents=True, exist_ok=True)
    W,H = 1220,890
    left,top,size = 98,112,650
    scale=size/(XMAX-XMIN)
    px=lambda x:left+(x-XMIN)*scale
    py=lambda y:top+(YMAX-y)*scale
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="890" viewBox="0 0 1220 890">',
       '<rect width="1220" height="890" fill="white"/>',
       '<g font-family="Noto Sans CJK SC, Microsoft YaHei, Arial, sans-serif" fill="#17283a">']
    def txt(x,y,t,fs=16,fill="#17283a",extra=""):
        s.append(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{fill}" {extra}>{escape(t)}</text>')
    def line(x1,y1,x2,y2,color,width=1,dash=""):
        s.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{width}" {dash}/>')
    def circle(x,y,r,fill,other=""):
        s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" {other}/>')
    txt(35,42,"Week 5 · B组：通道与行驶轨迹核对",27,extra='font-weight="bold"')
    txt(35,75,"week5_laser.bag  |  录包相对时间  |  odom 平面坐标（米）",16,"#52677b")
    s.append(f'<rect x="{left}" y="{top}" width="{size}" height="{size}" fill="#f8fafc" stroke="#a4b2bf"/>')
    for v in range(int(XMIN),int(XMAX)+1,2):
        line(px(v),top,px(v),top+size,"#d9e0e7")
        txt(px(v),top+size+23,str(v),14,extra='text-anchor="middle"')
    for v in range(-8,1,2):
        line(left,py(v),left+size,py(v),"#d9e0e7")
        txt(left-13,py(v)+5,str(v),14,extra='text-anchor="end"')
    txt(left+size/2,top+size+47,"odom x / m",15,extra='text-anchor="middle"')
    txt(left-64,top+size/2,"odom y / m",15,extra=f'transform="rotate(-90 {left-64} {top+size/2})" text-anchor="middle"')
    s.append('<g fill="#8191a1" fill-opacity="0.40">')
    for x,y in points:
        s.append(f'<circle cx="{px(x):.2f}" cy="{py(y):.2f}" r="1.45"/>')
    s.append('</g>')
    for a,b in zip(traj,traj[1:]):
        color="#007e95" if b[0]<=10 else "#d97706" if b[0]>=49 else "#315ca8"
        line(px(a[1]),py(a[2]),px(b[1]),py(b[2]),color,3.7,'stroke-linecap="round"')
    # Mark the direction at several well-separated times with arrows.
    for t in [12,21,32,44,50.5]:
        a=nearest(t-0.5); b=nearest(t+0.5)
        x1,y1,x2,y2=px(a[1]),py(a[2]),px(b[1]),py(b[2])
        ang=math.atan2(y2-y1,x2-x1)
        c="#d97706" if t>=49 else "#315ca8"
        p1=(x2-10*math.cos(ang-.45),y2-10*math.sin(ang-.45))
        p2=(x2-10*math.cos(ang+.45),y2-10*math.sin(ang+.45))
        s.append(f'<polygon points="{x2:.2f},{y2:.2f} {p1[0]:.2f},{p1[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}" fill="{c}"/>')
    # Points and labels anchored near representative times.
    for t,dx,dy in [(0,12,-15),(10,-45,-14),(16,-64,25),(25,-63,-5),(35,-13,-17),(45,13,-7),(49,13,18),(58.2,-1,28)]:
        a=nearest(t)
        color="#007e95" if t<=10 else "#d97706" if t>=49 else "#315ca8"
        circle(px(a[1]),py(a[2]),4.5,color,'stroke="white" stroke-width="1.5"')
        label= ("起点" if t==0 else "终点" if t==58.2 else f"{t:g} s")
        txt(px(a[1])+dx,py(a[2])+dy,label,14,color,extra='font-weight="bold" paint-order="stroke" stroke="white" stroke-width="3" stroke-linejoin="round"')
    # Right-side explanatory evidence panel.
    x=795
    txt(x,140,"图例",21,extra='font-weight="bold"')
    circle(x+7,175,4,"#8191a1");txt(x+23,180,"40 个关键帧的有效激光点",15)
    line(x,211,x+25,211,"#007e95",4);txt(x+37,216,"起始 0–10 s",15)
    line(x,242,x+25,242,"#315ca8",4);txt(x+37,247,"中间行驶段 10–49 s",15)
    line(x,273,x+25,273,"#d97706",4);txt(x+37,278,"回访观察段 49–58.2 s",15)
    line(x,300,1180,300,"#d5dee6")
    txt(x,338,"记录与轨迹核查",21,extra='font-weight="bold"')
    for i,t in enumerate([
        f"录包时长：{(BAG_END_NS-BAG_START_NS)/1e9:.3f} s",
        f"原始扫描：{len(frames)} 帧；有效：{len(good)} 帧",
        f"有效扫描记录：{time_s(good[0]):.3f}–{time_s(good[-1]):.3f} s",
        f"里程计折线路径长约 {length:.2f} m",
        f"起终点里程计距离约 {gap:.2f} m",
    ]):
        txt(x,374+i*30,t,16)
    line(x,519,1180,519,"#d5dee6")
    txt(x,557,"通道与轨迹判断",21,extra='font-weight="bold"')
    for i,t in enumerate([
        "约 10–16 s：沿 x 负方向行驶；",
        "下方可见近似水平的边界点带。",
        "约 18–25 s：沿 y 正方向行驶；",
        "左侧可见近似竖直的边界点带。",
        "随后转向并回到起始区域附近，",
        "但不能据此认定完全闭环。",
    ]):
        txt(x,594+i*27,t,16)
    txt(38,840,"说明：灰点为有效激光点经对应里程计位姿投影后的局部裁剪，仅用于对照；不是全局优化后的地图。",15,"#52677b")
    txt(38,865,"边界形态与行驶方向可核对，但场地具体结构、通道宽度和真实定位误差未独立确认。",15,"#52677b")
    s += ['</g>','</svg>']
    svg=outdir/'group_b_trajectory.svg'
    svg.write_text('\n'.join(s),encoding='utf-8')
    print("Bag record duration:",(BAG_END_NS-BAG_START_NS)/1e9)
    print("All scans:",len(frames),"valid scans:",len(good),"keyframes:",len(keys))
    print("Valid scan BAG relative time:",time_s(good[0]),time_s(good[-1]))
    print("Valid original header ns:",good[0]['scan_ns'],good[-1]['scan_ns'])
    print("Early window scans:",len(early),"late window scans:",len(late))
    print("Approx. trajectory length (m):",length,"end-start gap (m):",gap)
    print("Saved:",svg)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--input-dir",type=Path,default=ROOT/"task2")
    parser.add_argument("--output-dir",type=Path,default=ROOT/"images")
    args=parser.parse_args()
    build(args.input_dir,args.output_dir)
