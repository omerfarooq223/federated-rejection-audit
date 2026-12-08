"""Read every archived CSV cell and check raw-to-summary arithmetic."""
import csv,json,pathlib,math,statistics,collections
root=pathlib.Path(__file__).resolve().parents[2];result=root/'ASFL-IoT-Research/results';out=[]
for suite,rawname,groups,metrics in [
 ('trust','trust_drift_results.csv',['cv','method'],['fnr','fpr']),
 ('async','async_results.csv',['packet_loss','method'],['accuracy','macro_f1','used_clients','skipped']),
 ('byzantine','byzantine_results.csv',['byz_frac','method'],['accuracy','macro_f1','detected']),
 ('privacy','privacy_results.csv',['method'],['accuracy','macro_f1']),
 ('pfl','pfl_results.csv',['alpha','method'],['mean_client_accuracy','worst_client_accuracy','client_accuracy_std','mean_client_macro_f1']),
 ('ablation','ablation_results.csv',['method'],['accuracy','macro_f1','detected','used_clients']),
 ('iot','iot_results.csv',['method'],['accuracy','macro_f1']),
 ('generalization','generalization_raw.csv',['dataset','experiment','clients','rounds','hidden','method'],['accuracy','macro_f1','used_clients','elapsed_sec'])]:
 rows=list(csv.DictReader((result/rawname).open()));summary=list(csv.DictReader((result/f'{suite}_summary.csv').open()));buckets=collections.defaultdict(list)
 for row in rows:buckets[tuple(row[k] for k in groups)].append(row)
 errors=[];comparisons=0
 for s in summary:
  raw=buckets[tuple(s[k] for k in groups)]
  for m in metrics:
   vals=[float(x[m]) for x in raw]
   for suffix,value in [('mean',statistics.mean(vals)),('std',statistics.stdev(vals) if len(vals)>1 else 0.),('ci95',1.96*statistics.stdev(vals)/math.sqrt(len(vals)) if len(vals)>1 else 0.)]:
    col=m+'_'+suffix
    if col in s:
     comparisons+=1
     if not math.isclose(value,float(s[col]),abs_tol=1e-12,rel_tol=1e-10):errors.append(dict(group=[s[k] for k in groups],column=col,computed=value,archived=s[col]))
 out.append(dict(suite=suite,raw_rows=len(rows),summary_rows=len(summary),comparisons=comparisons,errors=errors))
path=root/'research_docs/evidence/provenance/archive-arithmetic.json';path.write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
