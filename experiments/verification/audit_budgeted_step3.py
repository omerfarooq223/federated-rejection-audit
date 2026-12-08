"""Independent interval reconstruction, primal/dual audit and observation tests."""
import argparse,gzip,hashlib,itertools,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scipy.stats import t

def estimate(d,s):
    k=len(s);z=d[np.ix_(s,s)];return float((z.sum()-k*np.trace(z))/(k*(k-1)))

def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);(a.out/'auditor_source.py').write_text(Path(__file__).read_text());cfg=json.loads((a.batch/'config.json').read_text());m=json.loads((a.batch/'manifest.json').read_text());assert m['status']=='complete';f=pd.read_csv(a.batch/'subset_intervals.csv.gz',float_precision='round_trip');assert len(f)==15360
    with gzip.open(a.batch/'lp_certificates.json.gz','rt') as z:certs=json.load(z)
    checked=0;maxdual=0.;purity=0;case_frames=[];old=json.loads((ROOT/cfg['previous_config']).read_text())
    for cert in certs:
        b=next(b for b in old['batches'] if b['domain']==cert['domain']);path=ROOT/b['batch']/f"seed{cert['seed']}_cohort{cert['cohort']}"/'outcomes.csv';assert hashlib.sha256(path.read_bytes()).hexdigest()==cfg['input_hashes'][str(path.relative_to(ROOT))];raw=pd.read_csv(path,float_precision='round_trip');matrices=[]
        for policy in [b['policy'],'all']:matrices.append(raw[(raw.policy==policy)&(raw.omitted>=0)].pivot_table(index='client_id',columns='omitted',values='accuracy',aggfunc='mean').reindex(index=range(6),columns=range(6)).to_numpy())
        d=matrices[0]-matrices[1];column=np.array([sum(d[i,j] for i in range(6) if i!=j)/5-d[j,j] for j in range(6)]);truth=float(column.mean());saved=f[(f.domain==cert['domain'])&(f.seed==cert['seed'])&(f.cohort==cert['cohort'])];assert len(saved)==80
        for s in itertools.combinations(range(6),3):
            k=3;x=column[list(s)];u=estimate(d,s);looc=np.array([estimate(d,tuple(j for j in s if j!=i)) for i in s]);pseud=k*u-(k-1)*looc;se=math.sqrt(.5*(2/3)*sum((looc-looc.mean())**2));jack=float(t.ppf(.975,2)*se);bootstrap=[]
            for draw in itertools.product(range(3),repeat=3):bootstrap.append(u+math.sqrt(.5)*(sum(pseud[i] for i in draw)/3-u))
            bootstrap=sorted(bootstrap);bl=bootstrap[math.ceil(.025*27)-1];bh=bootstrap[math.ceil(.975*27)-1];sd=math.sqrt(sum((x-x.mean())**2)/3);r0=4*math.sqrt((2/3)*math.log(40)/6);r1=sd*math.sqrt(2*(2/3)*math.log(200)/3)+(7/3+3/math.sqrt(2))*4*math.log(200)/3;c=float(x.sum()/6)
            intervals=dict(improved_hoeffding=(max(-2,c-1,float(x.mean())-r0),min(2,c+1,float(x.mean())+r0)),empirical_bernstein=(max(-2,c-1,float(x.mean())-r1),min(2,c+1,float(x.mean())+r1)),jackknife_t=(max(-2,u-jack),min(2,u+jack)),pseudovalue_bootstrap=(max(-2,bl),min(2,bh)))
            for method,(lo,hi) in intervals.items():
                row=saved[(saved.method==method)&(saved.subset=='-'.join(map(str,s)))].iloc[0];assert abs(row.estimate-u)<3e-14 and abs(row.target-truth)<3e-14;assert abs(row.lower-lo)<3e-13 and abs(row.upper-hi)<3e-13;assert bool(row.covered)==bool(lo<=truth+1e-12 and truth<=hi+1e-12);checked+=1
        targets=np.asarray(cert['targets']);expected=[truth]
        for j in range(6):expected.extend([truth+(-2-column[j])/6,truth+(2-column[j])/6])
        np.testing.assert_allclose(targets,expected,rtol=0,atol=3e-14);ints=cert['intervals'];sets=cert['subsets'];nv=len(ints);variables=np.zeros(20*nv)
        for index,v in cert['solution_sparse']:variables[index]=v
        cover=np.array([[0 if lo is None else float(lo<=theta<=hi) for lo,hi in ints] for theta in targets]);eq=np.zeros((20,len(variables)));ineq=np.zeros((13,len(variables)));cost=np.zeros(len(variables))
        for si,s in enumerate(sets):
            start=si*nv;eq[si,start:start+nv]=1;ineq[0,start:start+nv]=-cover[0]/20
            for j in range(6):
                if j not in s:ineq[1+2*j:3+2*j,start:start+nv]=-cover[1+2*j:3+2*j]/20
            for vi,(lo,hi) in enumerate(ints):cost[start+vi]=0 if lo is None else (hi-lo)/20
        rhs=-np.array([.95]+[.45]*12);yeq=np.asarray(cert['dual_eq']);yineq=np.asarray(cert['dual_ineq']);assert np.max(np.abs(eq@variables-1))<1e-7 and np.max(ineq@variables-rhs)<1e-7 and variables.min()>-1e-9;assert yineq.max()<1e-7 and (cost-eq.T@yeq-ineq.T@yineq).min()>-1e-7;primal=float(cost@variables);dual=float(np.sum(yeq)+rhs@yineq);assert abs(primal-dual)<1e-7 and abs(primal/2-cert['necessary_mean_halfwidth'])<1e-7 and primal/2>=2/15-1e-7;maxdual=max(maxdual,abs(primal-dual))
        if cert['seed']==next(bc for bc in old['batches'] if bc['domain']==cert['domain']).get('seed_for_purity',-1):pass
        # Two source-behavior checks use changed hidden columns; reconstructed results above do not import pilot functions.
        if cert['cohort']==0 and cert['seed']==json.loads((ROOT/b['batch']/'config.json').read_text())['seeds'][0]:
            from experiments.pilot.budgeted_uncertainty_step3 import uncertainty
            for s in itertools.combinations(range(6),3):
                changed=d.copy();hidden=[i for i in range(6) if i not in s];changed[:,hidden]=np.random.default_rng(991+sum(s)).uniform(-1,1,(6,3));u0,b0,_=uncertainty(d,s);u1,b1,_=uncertainty(changed,s);assert u0==u1 and b0==b1;purity+=1
    assert checked==15360 and len(certs)==192
    summary=json.loads((a.batch/'summary.json').read_text());assert summary['conformal']['seed_groups']==8 and summary['conformal']['rank']==9 and summary['conformal']['quantile']=='infinity';assert not summary['advance']
    table=pd.read_csv(a.batch/'method_summary.csv');case=f.groupby(['domain','split','seed','cohort','method']).agg(coverage=('covered','mean'),halfwidth=('halfwidth','mean')).reset_index()
    for r in table.itertuples():
        g=case[(case.domain==r.domain)&(case.split==r.split)&(case.method==r.method)];assert abs(g.coverage.mean()-r.mean_case_coverage)<1e-14 and abs(g.coverage.min()-r.minimum_case_coverage)<1e-14;assert abs(g.halfwidth.mean()-r.mean_halfwidth)<1e-13;assert abs((g.halfwidth<=.02+1e-12).mean()-r.fraction_cases_halfwidth_le_0_02)<1e-14
    # Admissible bounded-matrix stress example, not asserted reachable by the CNN training dynamics.
    stress=np.zeros((6,6));stress[:,0]=1;stress[0,0]=-1;theta=1/3;stress_coverage={}
    from experiments.pilot.budgeted_uncertainty_step3 import uncertainty
    for method in ['jackknife_t','pseudovalue_bootstrap']:
        hits=0
        for s in itertools.combinations(range(6),3):
            _,bounds,_=uncertainty(stress,s);lo,hi=bounds[method];hits+=lo<=theta<=hi
        stress_coverage[method]=hits/20
    assert max(stress_coverage.values())<=.5
    result=dict(status='pass',cases=192,interval_reconstructions=checked,LP_primal_dual_certificates=192,max_duality_gap=maxdual,hidden_column_noninterference_checks=purity,conformal_rank_unclamped=True,summary_metrics_recomputed=True,bounded_matrix_stress_coverage=stress_coverage,scope='No native-CNN realizability assumption for extreme stress worlds; no external replication',original_gate_not_relaxed=True);(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
