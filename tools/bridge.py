"""Return to an earlier reality: prove the physical deck opens and closes across a save/load."""
from runtime import native, ROOT
from pathlib import Path
import json, sys

def track(label,data):
    tape=json.loads((ROOT/'tests/campaign.json').read_text())
    actions=[(a,b,c) for a,b,c in tape['hold'] if a<42110]
    # First use the wheel, cross into Valcendre, walk north across the wooden bridge.
    # Rewind to the wheel. Take the same walk WITHOUT using the wheel. The water must stop us.
    actions.extend((a+480,b+480,c) for a,b,c in list(actions) if 41781<=a<42110 and c!=256)
    boot='150-154:8;300-303:8;450-454:8;600-604:8'
    keys='41789-41789:LeftShift,F1;42074-42075:LeftShift,F2;42269-42271:F1;42600-42603:LeftShift,F3;42671-42674:F2;42800-42803:LeftShift,F4'
    frames=[41789,41804,41980,42041,42074,42108,42269,42306,42462,42560,42600,42671,42720,42800,42834]
    path=native(label,boot='',use_mod=True,fast=True,data=data,timeout=145,
        settings={'display':{'showFps':'off'}},frames=frames,keys=keys,
        hold=';'.join([boot]+[f'{a}-{b}:{c}' for a,b,c in actions]))
    check(path)
def check(path):
    docs=[json.loads((path/f'profile/saves/save{n}.sav.mods').read_text())['FileData'] for n in range(4)]
    trace={int(t):[int(x),int(y)] for t,_,_,_,x,y in (l.split() for l in (path/'trace.txt').read_text().splitlines())}
    positions={n:trace[n] for n in [42060,42090,42540,42570,42600,42720]}
    record=dict(positions=positions,states=[(d['Triforge']['World'],d['MapEvents'].get('S610',False)) for d in docs])
    print('Bridge states',record)
    assert record['states']==[('data.m35',False),('data.m39',True),('data.m39',False),('data.m39',True)]
    assert trace[42090][1]<223 and trace[42570][1]==trace[42600][1]>=256
    assert docs[1]['MapEvents']==docs[3]['MapEvents']
    (path/'bridge.json').write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':track(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'data')
