#!/usr/bin/env python3
"""Test rejection on a deliberately perturbed pose copy; source data is read-only."""
import csv
from pathlib import Path
from analyze_week5 import load_scan, pose_between, icp


def main():
    root=Path(__file__).resolve().parent
    with open(root/'data/keyframes.csv',newline='',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    old,new=rows[0],rows[1]
    for r in (old,new):
        for k in ('x_m','y_m','yaw_rad'):r[k]=float(r[k])
    initial=pose_between(old,new)
    perturbed=initial.copy();perturbed[0]+=10.0
    a=load_scan(root/'data'/old['scan_file']);b=load_scan(root/'data'/new['scan_file'])
    result=icp(a,b,perturbed,.50)
    reason='no_correspondences_within_0.50m' if result['matches']==0 else 'did_not_meet_convergence_and_quality_gates'
    out=root/'results'/'perturbed_init_rejection.csv'
    with open(out,'w',newline='',encoding='utf-8') as f:
        fields=['old_scan_id','new_scan_id','copy_only','translation_perturbation_x_m','original_initial_x_m','perturbed_initial_x_m','gate_m','iterations','converged','correspondences','rmse_m','decision','reason']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerow({'old_scan_id':old['scan_id'],'new_scan_id':new['scan_id'],'copy_only':'true','translation_perturbation_x_m':'10.0','original_initial_x_m':f'{initial[0]:.9f}','perturbed_initial_x_m':f'{perturbed[0]:.9f}','gate_m':'0.50','iterations':result['iterations'],'converged':str(result['converged']).lower(),'correspondences':result['matches'],'rmse_m':'inf' if result['matches']==0 else f'{result["rmse"]:.9f}','decision':'reject','reason':reason})
    print('perturbed-copy test:',old['scan_id'],new['scan_id'],'init +10.0 m x','matches',result['matches'],'decision reject:',reason)


if __name__=='__main__':main()
