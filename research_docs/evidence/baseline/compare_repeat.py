import json,pathlib,torch,pandas as pd
r=pathlib.Path(__file__).resolve().parent;a=r/'brae_seed42';b=r/'brae_seed42_repeat'
x=torch.load(a/'global_params.pt',map_location='cpu',weights_only=True);y=torch.load(b/'global_params.pt',map_location='cpu',weights_only=True)
ha=pd.read_csv(a/'round_history.csv');hb=pd.read_csv(b/'round_history.csv');cols=[c for c in ha.columns if c!='elapsed_sec']
out=dict(all_model_tensors_bitwise_equal=all(torch.equal(x[k],y[k]) for k in x),max_absolute_parameter_difference=max(float((x[k]-y[k]).abs().max()) for k in x),all_non_timing_history_columns_equal=ha[cols].equals(hb[cols]),history_rows=[len(ha),len(hb)],compared_columns=cols)
(r/'repeat_verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if not out['all_model_tensors_bitwise_equal'] or not out['all_non_timing_history_columns_equal']:raise SystemExit(1)
