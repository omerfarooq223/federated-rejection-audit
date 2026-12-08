"""Deterministic first qualifying historical example and publication figure source."""
from pathlib import Path
import argparse,json,hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();args.out.mkdir(exist_ok=False)
 cases=pd.read_csv(ROOT/'analysis/proxy_membership_v1/all_client_cases.csv',float_precision='round_trip')
 selected=cases[(cases.rule=='brae') & cases.strict_cost & cases.all_clients_membership_identical].sort_values(['seed','cohort','participant']).iloc[0]
 seed=int(selected.seed);cohort=int(selected.cohort);person=int(selected.participant)
 path=ROOT/f'experiments/results/har_utility_external_v1/seed{seed}_cohort{cohort}/outcomes.csv'
 raw=pd.read_csv(path,float_precision='round_trip');raw=raw[(raw.policy=='brae') & (raw.omitted>=0)]
 cid=int(raw[raw.participant==person].client_id.iloc[0]);rows=[]
 assert raw.groupby(['horizon','client_id']).rejected.nunique().eq(1).all()
 for h in range(1,11):
  row=raw[(raw.horizon==h)&(raw.client_id==cid)].set_index('omitted')
  own=float(row.loc[cid,'accuracy']);peer=float(row.drop(cid).accuracy.mean());ownR=int(row.loc[cid,'rejected']);peerR=float(row.drop(cid).rejected.mean());assert ownR==peerR
  rows.append(dict(horizon=h,own_accuracy=own,peer_accuracy=peer,U=peer-own,rejection=ownR))
 pd.DataFrame(rows).to_csv(args.out/'trajectory.csv',index=False)
 report=dict(seed=seed,cohort=cohort,participant=person,client_id=cid,mean_U=sum(x['U'] for x in rows)/10,selection='First lexicographic(seed,cohort,participant) in the23 historical all-client-membership-invariant strict-cost counterexamples; post-hoc illustration',all_client_membership_identical=True,raw_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
 (args.out/'summary.json').write_text(json.dumps(report,indent=2))
 # PGFPlots is a native vector scientific plotting tool. Coordinates are measured accuracies.
 own=' '.join(f"({r['horizon']},{r['own_accuracy']:.12g})" for r in rows)
 peer=' '.join(f"({r['horizon']},{r['peer_accuracy']:.12g})" for r in rows)
 figure=r'''\begin{tikzpicture}
\begin{axis}[width=\columnwidth,height=4.4cm,xlabel={Post-omission round},ylabel={Held-out accuracy},xmin=1,xmax=10,ymin=0,ymax=1,xtick={1,3,5,7,10},ytick={0,.25,.5,.75,1},tick label style={font=\footnotesize},label style={font=\footnotesize},legend style={font=\scriptsize,at={(.5,1.02)},anchor=south,legend columns=1},grid=major]
\addplot[black,thick,mark=o] coordinates {'''+own+r'''};
\addlegendentry{Own omission}
\addplot[black,thick,dashed,mark=square*] coordinates {'''+peer+r'''};
\addlegendentry{Mean peer omission}
\end{axis}
\end{tikzpicture}
'''
 (args.out/'proxy_example.tex').write_text(figure);print(json.dumps(report,indent=2))
if __name__=='__main__':main()
