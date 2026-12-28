"""Exercise the real keyboard bindings and language setting without a gamepad tape."""
from runtime import ROOT,native
from pathlib import Path
import json, sys
def keys(label,data):
    timeline=[
        (150,154,'Enter'),(300,303,'Enter'),(450,454,'Enter'),(600,604,'Enter'),
        (930,952,'Up'),(975,977,'X'),(995,997,'X'),(1020,1022,'X'),
        (1045,1048,'V'),(1070,1073,'E'),(1100,1103,'Z'),
        (1120,1122,'J'),(1145,1147,'Left'),(1170,1172,'Z'),
        (1190,1192,'S'),(1220,1222,'Z'),(1240,1242,'Enter'),(1265,1267,'Z'),
        (1280,1283,'L'),(1300,1302,'A'),(1340,1342,'Z'),
        (1380,1383,'LeftShift,F1'),(1410,1435,'Right'),(1480,1482,'F1'),
        (1540,1543,'LeftShift,F2')]
    p=native(label,boot='',data=data,use_mod=True,fast=False,timeout=84,wav=True,
        keys=';'.join(f'{a}-{b}:{key}' for a,b,key in timeline),
        frames=[840,964,988,1054,1080,1156,1199,1252,1293,1323,1345,1380,1450,1507,1540,1560],
        settings={'display':{'showFps':'off'}})
    saves=[json.loads((p/f'profile/saves/save{i}.sav.mods').read_text())['FileData'] for i in [0,1]]
    for save in saves:
        print('Keyboard',save['MapEvents'],save['Triforge'].get('ModItems.Equipped'))
        assert save['MapEvents']['S1'] and save['MapEvents']['V6']==2
        assert save['Triforge']['ModItems.Equipped']=='Project.Own8'
    assert saves[0]['MapEvents']==saves[1]['MapEvents']
    assert json.loads((p/'profile/Mods/Valbois/settings.json').read_text())['english']
    print('Keyboard · own item, potion, language and save OK')
if __name__=='__main__':keys(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'data')
