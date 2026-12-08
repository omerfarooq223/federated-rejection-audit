"""Generate a vector plot from the largest archived exact-trace cost gap."""
from pathlib import Path
import argparse
import json
import math

from binary_trace_ambiguity import load, ROOT


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    summary=json.loads((ROOT/'analysis/binary_trace_archived_v1/summary.json').read_text())
    witness=summary['witnesses'][0]
    curves=[]
    for label in ('low','high'):
        row=witness[label]
        path=ROOT/'experiments/results/proxy_confirmation_brae_v1'/row['case']/'outcomes.csv.gz'
        accuracy={(int(r['omitted']),int(r['horizon'])):float(r['accuracy']) for r in load(path) if r['policy']=='brae' and int(r['client_id'])==row['client']}
        points=[(h,(math.fsum(accuracy[j,h] for j in range(6) if j!=row['client'])/5-accuracy[row['client'],h])*100) for h in range(1,11)]
        assert abs(math.fsum(y for _,y in points)/1000-row['U'])<1e-14
        curves.append(' '.join(f'({x},{y:.10g})' for x,y in points))
    content=r'''\begin{tikzpicture}
\begin{axis}[width=\columnwidth,height=4.7cm,xlabel={Post-omission round},ylabel={Accuracy cost (pp)},xmin=1,xmax=10,xtick={1,3,5,7,10},legend style={font=\footnotesize,at={(.5,1.02)},anchor=south,legend columns=2},grid=major]
\addplot[black,thick,mark=o] coordinates {'''+curves[0]+r'''};
\addlegendentry{Seed family 1}
\addplot[black,thick,dashed,mark=square*] coordinates {'''+curves[1]+r'''};
\addlegendentry{Seed family 2}
\end{axis}
\end{tikzpicture}
'''
    with args.output.open('x') as stream:
        stream.write(content)


if __name__=='__main__':
    main()
