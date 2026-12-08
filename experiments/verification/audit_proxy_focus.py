"""Independent CSV/stdlib reconstruction and focused manuscript source checks."""
from pathlib import Path
import argparse,csv,hashlib,json,math,re
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[2]
def rows(path):
 with path.open() as f:return list(csv.DictReader(f))
def key(r):return int(r['seed']),int(r['cohort']),int(r['participant'])
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);checked=0;total=0;maxerr=0.;counts={}
 grid=rows(ROOT/'analysis/proxy_robustness_v2/margin_sensitivity.csv')
 for rule,folder in [('brae','har_utility_external_v2'),('fltrust','fltrust_transfer_v1')]:
  t,u,acc='T_'+rule,'U_'+rule,'full_accuracy_'+rule
  raw=rows(ROOT/f'analysis/{folder}/client_horizon_contrasts.csv');groups=defaultdict(list)
  for r in raw:groups[key(r)].append(r)
  canonical=rows(ROOT/f'analysis/{folder}/client_time_average.csv')
  for r in canonical:
   records=groups[key(r)];assert len(records)==10
   for col in [t,u,acc,'G']:
    error=abs(math.fsum(float(x[col]) for x in records)/10-float(r[col]));maxerr=max(maxerr,error);assert error<1e-14
  total+=len(raw)
  for result in [r for r in grid if r['rule']==rule]:
   margin=float(result['accuracy_margin']);epsilon=float(result['rejection_tolerance']);quality=result['quality_reference']
   selected=[r for r in canonical if quality=='all' or float(r[acc])>=float(quality)]
   missed=[r for r in selected if float(r[u])>=margin and float(r[t])<=epsilon+1e-12]
   strict=[r for r in selected if float(r[u])>=margin+1e-12 and float(r[t])<=epsilon+1e-12]
   expect={'pairs':len(selected),'cost_pairs':sum(float(r[u])>=margin for r in selected),'proxy_misses':len(missed),'strict_margin_proxy_misses':len(strict),'distinct_people_with_miss':len({r['participant'] for r in missed}),'seed_families_with_miss':len({r['seed'] for r in missed}),'margin_boundary_pairs':sum(abs(float(r[u])-margin)<=1e-12 for r in selected)}
   for name,value in expect.items():assert int(result[name])==value,(rule,name,result,value)
   checked+=1
  counts[rule]={'canonical_pairs':len(canonical),'miss_at_02':sum(float(r[u])>=.02 and float(r[t])<=1e-12 for r in canonical),'strict_miss_at_02':sum(float(r[u])>=.02+1e-12 and float(r[t])<=1e-12 for r in canonical)}
 # Source-only reachable-document checks, not a layout/compilation claim.
 paper=ROOT/'paper';seen=set();labels=[];refs=[];cites=[];issues=[]
 def visit(path):
  if path in seen:return
  seen.add(path);s=re.sub(r'(?<!\\)%[^\n]*','',path.read_text());level=0
  for ch in re.sub(r'\\[{}]','',s):
   level+=(ch=='{')-(ch=='}');assert level>=0
  assert level==0
  for name in re.findall(r'\\input\{([^}]+)\}',s):visit(paper/(name+'.tex'))
  for group in re.findall(r'\\cite\{([^}]+)\}',s):cites.extend(group.split(','))
  for name in re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',s):assert (paper/name).is_file()
  labels.extend(re.findall(r'\\label\{([^}]+)\}',s));refs.extend(re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',s))
 visit(paper/'icit2027.tex');keys=set(re.findall(r'@\w+\s*\{([^,]+),',(paper/'references.bib').read_text()));assert set(cites)<=keys and set(refs)<=set(labels) and len(labels)==len(set(labels))
 body=(paper/'sections/icit2027_body.tex').read_text();assert 'Audit Cost and the Guarantee Boundary' not in body and 'forecast' not in body.lower()
 assert '33 BRAE' in body and '18 FLTrust' in body and '527' in body and '265' in body and ('retrospective' in body.lower() or 'exploratory' in body.lower())
 result={'status':'pass','horizon_rows_independently_reconstructed':total,'grid_rows_checked':checked,'max_mean_reconstruction_error':maxerr,'canonical_counts':counts,'reachable_sources':len(seen),'citation_keys':len(set(cites)),'source_words':sum(len(p.read_text().split()) for p in seen),'source_structure':'pass','tex_build':False,'page_count':'Unverified; user Overleaf','scope':'Independent implementation/numerical audit of retrospective fixed-panel sensitivity; not fresh experimental confirmation or novelty proof.'}
 (a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
