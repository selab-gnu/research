# Synthetic example only: no scientific claims.
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    tp,fp,fn=8,2,4
    p=tp/(tp+fp); r=tp/(tp+fn)
    result={'synthetic':True,'precision':p,'recall':r,'f1':2*p*r/(p+r)}
    (ROOT/'results/demo.json').write_text(json.dumps(result,indent=2)); print(result)
