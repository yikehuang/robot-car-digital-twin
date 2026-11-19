"""Plot frozen before/after model replays. Read-only; never connects to robot."""
from pathlib import Path
import csv,hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'knowledge-base/square-corner-fix-20261112'
OUT=ROOT/'docs/debugging-evidence-20261119'

def read(name,trial=5):
    with (SOURCE/name).open(encoding='utf-8-sig',newline='') as f:
        return [r for r in csv.DictReader(f) if int(r['trial'])==trial]

def nominal_distance(xy):
    vertices=np.array([[0,0],[200,0],[200,-200],[0,-200],[0,0]],float)
    distances=[]
    for a,b in zip(vertices[:-1],vertices[1:]):
        v=b-a;t=np.clip(((xy-a)@v)/(v@v),0,1)
        distances.append(np.linalg.norm(xy-a-t[:,None]*v,axis=1))
    return np.min(distances,axis=0)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    fit=json.loads((SOURCE/'fit.json').read_text())
    assert hashlib.sha256((SOURCE/'source_square_v2.csv').read_bytes()).hexdigest()==fit['source_sha256']
    old=read('old_plant_trace.csv');new=read('refitted_plant_trace.csv')
    assert len(old)==len(new)
    assert all(a[k]==b[k] for a,b in zip(old,new) for k in ('elapsed_ms','real_x_mm','real_y_mm','real_theta_rad'))
    time=np.array([float(r['elapsed_ms']) for r in old])/1000
    real=np.array([[float(r['real_x_mm']),float(r['real_y_mm'])] for r in old])
    old_xy=np.array([[float(r['model_x_mm']),float(r['model_y_mm'])] for r in old])
    new_xy=np.array([[float(r['model_x_mm']),float(r['model_y_mm'])] for r in new])
    old_error=np.linalg.norm(old_xy-real,axis=1);new_error=np.linalg.norm(new_xy-real,axis=1)
    # Trace coordinates are rounded to 0.001 mm; metrics use evaluator precision.
    old_m=read('old_plant_metrics.csv')[0];new_m=read('refitted_plant_metrics.csv')[0]
    # The historical evaluator includes terminal position in the trace but
    # excludes that final row from its RUNNING-only RMSE denominator.
    assert abs(np.sqrt(np.mean(old_error[:-1]**2))-float(old_m['position_rmse_mm']))<.01
    assert abs(np.sqrt(np.mean(new_error[:-1]**2))-float(new_m['position_rmse_mm']))<.01
    nominal=np.array([[0,0],[200,0],[200,-200],[0,-200],[0,0]])
    fig,axes=plt.subplots(1,2,figsize=(10.8,5.1),layout='constrained',sharex=True,sharey=True)
    for ax,model,title in zip(axes,[old_xy,new_xy],['Before: original motor model','After: refitted motor model']):
        ax.plot(*nominal.T,'--',color='#666666',lw=1.5,label='Nominal square (200 mm sides)')
        ax.plot(*real.T,color='#d87513',lw=2,label='Recorded wheel odometry (V2)')
        ax.plot(*model.T,color='#2266bf',lw=1.8,label='Independent model replay (blue)')
        ax.scatter([0],[0],c='black',s=20,zorder=5)
        ax.set(title=title,xlabel='x (mm)',ylabel='y (mm)');ax.set_aspect('equal');ax.grid(alpha=.18)
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,fontsize=8,loc='outside lower center',ncol=3)
    fig.suptitle('Historical trial 5: same V2 controller; model parameters changed only\nRecorded path is encoder odometry, not external ground truth',fontsize=11)
    for ext in ['png','svg']:fig.savefig(OUT/f'before_after_paths.{ext}',dpi=190)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(9.2,4),layout='constrained')
    ax.plot(time,old_error,color='#2266bf',label='Original model vs odometry')
    ax.plot(time,new_error,color='#008c69',label='Refitted model vs odometry')
    ax.set(xlabel='Elapsed device time (s)',ylabel='Same-time position gap (mm)',title='Path phase error reduces, but does not vanish')
    ax.grid(alpha=.2);ax.legend()
    for ext in ['png','svg']:fig.savefig(OUT/f'error_over_time.{ext}',dpi=190)
    plt.close(fig)
    result={'trial':5,'evaluation':'Frozen historical V2 model replay; NOT a new physical before/after test',
      'old_position_rmse_mm':float(old_m['position_rmse_mm']),'refitted_position_rmse_mm':float(new_m['position_rmse_mm']),
      'rmse_reduction_percent':100*(1-float(new_m['position_rmse_mm'])/float(old_m['position_rmse_mm'])),
      'old_max_same_time_gap_mm':float(old_error.max()),'refitted_max_same_time_gap_mm':float(new_error.max()),
      'old_gap_at_robot_stop_mm':float(old_m['endpoint_error_mm']),'refitted_gap_at_robot_stop_mm':float(new_m['endpoint_error_mm']),
      'old_heading_gap_at_robot_stop_deg':float(old_m['heading_error_deg']),'refitted_heading_gap_at_robot_stop_deg':float(new_m['heading_error_deg']),
      'recorded_odom_nearest_nominal_edge_rmse_mm':float(np.sqrt(np.mean(nominal_distance(real)**2))),
      'old_model_nearest_nominal_edge_rmse_mm':float(np.sqrt(np.mean(nominal_distance(old_xy)**2))),
      'refitted_model_nearest_nominal_edge_rmse_mm':float(np.sqrt(np.mean(nominal_distance(new_xy)**2))),
      'nominal_edge_metric_limit':'Nearest-segment distance ignores timing, direction and progress; not equivalent to same-time tracking error.',
      'fit_trials':[1,4],'parameter_holdout_trial':5,'holdout_limit':'Trial 5 inspected in diagnosis; not blind prospective validation',
      'source_sha256':fit['source_sha256']}
    (OUT/'metrics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    manifest={n:hashlib.sha256((SOURCE/n).read_bytes()).hexdigest() for n in ['source_square_v2.csv','old_plant_trace.csv','refitted_plant_trace.csv','old_plant_metrics.csv','refitted_plant_metrics.csv','fit.json']}
    (OUT/'sources-sha256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
