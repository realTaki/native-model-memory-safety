import csv,json,random,statistics,sys
from pathlib import Path
p=Path(__file__).resolve().parent
with (p/'case-scores.csv').open() as f: scores=list(csv.DictReader(f))
summary={}
for a,b in [('native','fresh'),('native','text')]:
 d=[float(x[a+'_f1'])-float(x[b+'_f1']) for x in scores]
 n=len(d); rng=random.Random(42); N=100000
 bs=sorted(statistics.mean(rng.choices(d,k=n)) for _ in range(N))
 obs=sum(d); extreme=sum(abs(sum(v if rng.getrandbits(1) else -v for v in d)) >= abs(obs)-1e-12 for _ in range(N))
 summary[a+'_minus_'+b]={'delta':obs/n,'wins':sum(v>0 for v in d),'ties':sum(v==0 for v in d),'losses':sum(v<0 for v in d),'case_bootstrap_95':[bs[2499],bs[97499]],'two_sided_paired_sign_flip_p':(extreme+1)/(N+1),'reps':N,'seed':42}
r=json.loads(Path(sys.argv[1]).read_text())
if isinstance(corpus:=json.loads(Path(sys.argv[2]).read_text()),list):
 conv=next(x for x in corpus if x['sample_id']=='conv-44')
 textrows=[x for x in r['rows'] if x['condition']=='text']
 summary['text']={'zeros':sum(x['f1']==0 for x in textrows),'finish':{k:sum(x['finish_reason']==k for x in textrows) for k in set(x['finish_reason'] for x in textrows)},'median_out':statistics.median(x['output_tokens'] for x in textrows)}
 low=sorted(textrows,key=lambda x:(x['f1'],x['qa_index']))[:5]
 summary['five_examples']=[{'qa_index':x['qa_index'],'prediction':x['prediction'],'reference':conv['qa'][x['qa_index']]['answer'],'out_tokens':x['output_tokens'],'f1':x['f1']} for x in low]
print(json.dumps(summary,indent=2,ensure_ascii=False))
