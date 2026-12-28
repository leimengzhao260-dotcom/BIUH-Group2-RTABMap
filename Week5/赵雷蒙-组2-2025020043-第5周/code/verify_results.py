import sys,re,csv,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]);bag=Path(sys.argv[2])
def rows(s):return list(csv.DictReader((p/s).open(encoding='utf-8-sig')))
t1=rows('results/task1/beam_checks.csv');log=rows('results/task2/frame_decisions.csv');kf=rows('results/task2/keyframes_real.csv');pts=rows('results/task2/points_base.csv');base=rows('results/task3/baseline_035/edges.csv');rt=rows('results/task3/retest_020/edges.csv');good=rows('results/task3/week6_accepted.csv')
assert len(t1)==12 and all(float(x['deviation_m'])==0 and x['on_wall_segment']=='True' for x in t1)
assert len(log)==582 and len(kf)==40 and len(pts)==20620
assert sum(x['decision']=='KEEP' for x in log)==40 and sum(x['decision']=='REJECT' for x in log)==2
assert all(int(x['abs_dt_ns'])<=100000000 for x in kf)
assert all(float(x['distance_from_last_kept_m'])>=.3-1e-12 for x in kf[1:])
assert [(x['scan_seq'],y['scan_seq']) for x,y in zip(kf,kf[1:])]==[(x['old_seq'],x['new_seq']) for x in base]==[(x['old_seq'],x['new_seq']) for x in rt]
assert len(base)==len(rt)==39 and len(good)==39
assert all(x['decision']=='ACCEPT' and x['converged']=='True' and float(x['rms_m'])<=.15 and float(x['overlap'])>=.55 for x in base+rt)
assert hashlib.sha256(bag.read_bytes()).hexdigest()=='961d101ee025b1b41d6717b5cdd83a2308a0ecc31eb4096bd0c472318b8fcea8'
n=0
for f in p.glob('*.md'):
 for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8-sig')):
  if link.startswith(('#','http')):continue
  assert (f.parent/link).exists(),(f.name,link)
  n+=1
for f in p.joinpath('images').glob('*execution.png'):
 assert f.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
assert len(list(p.joinpath('images').glob('*execution.png')))==3
print('PASS: 12 wall-check rows, 582 log rows, 40 keyframes, 20620 points, 39 pairs twice, real bag SHA unchanged,',n,'relative links, 3 PNG screenshots.')

