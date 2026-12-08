"""Fixed eligible-cohort descriptive trajectories; no per-round significance tests."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path('experiments/results/fsdd_availability_confirmation_v1');s=pd.read_csv(root/'scenario_summary.csv');frames=[]
for r in s[s.status=='triggered'].itertuples():
    f=pd.read_csv(root/r.scenario/'outcomes.csv');f['seed']=r.seed;frames.append(f)
f=pd.concat(frames,ignore_index=True);assert f.seed.nunique()==154
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(7,2.5))
styles={'reject':('Natural rejection','#222222','-'),'swap_random':('Matched random swap','#1874b4','--'),'random_exclude':('Random omission','#bb7222',':')}
for a,(label,color,style) in styles.items():
    g=f[f.arm==a].groupby('horizon')[['shadow_rejected','minority_accuracy']].mean()
    axes[0].plot(g.index,g.shadow_rejected,label=label,color=color,linestyle=style,lw=1.7)
    axes[1].plot(g.index,g.minority_accuracy,label=label,color=color,linestyle=style,lw=1.7)
axes[0].set_ylabel('Mean focal rejection');axes[1].set_ylabel('Mean focal utterance accuracy')
for ax in axes:ax.set_xlabel('Rounds after one intervention');ax.set_ylim(0,1);ax.set_xlim(1,30);ax.grid(alpha=.18)
axes[0].legend(frameon=False,fontsize=7,loc='lower right');fig.tight_layout()
for ext in ['pdf','png']:
    p=Path('paper/figures/confirmation_trajectories.'+ext);assert not p.exists();fig.savefig(p,dpi=200,bbox_inches='tight')
Path('analysis/fsdd_availability_confirmation_v1/plotted_trajectories.csv').write_text(f[f.arm.isin(styles)].groupby(['arm','horizon'])[['shadow_rejected','minority_accuracy']].mean().to_csv())
