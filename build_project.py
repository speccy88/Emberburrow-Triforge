#!/usr/bin/env python3
"""Build the original Valbois Triforge adaptation; no base ROM is copied here."""
import argparse,base64,struct,json,random,shutil,hashlib
from pathlib import Path
from PIL import Image,ImageOps,ImageEnhance
R=Image.Resampling.LANCZOS
parser=argparse.ArgumentParser()
parser.add_argument('--source',type=Path,default=Path.home()/'Documents/ChatGPT/Ember/emberburrow/.sites-checkout/public')
parser.add_argument('--out',type=Path,default=Path(__file__).parent/'data')
a=parser.parse_args(); SRC=a.source; OUT=a.out
OUT.mkdir(parents=True,exist_ok=True)
HD=SRC/'classic/mirror/hd'; sheets=json.loads((HD/'sheets.json').read_text())
dbdir=OUT/'zelda3_database'; dbdir.mkdir(exist_ok=True)
for d in ('system','characters','items','music'):(dbdir/d).mkdir(exist_ok=True)
(OUT/'zelda3_tilesets').mkdir(exist_ok=True)
tiles=[]; types=[]; cache={}
def add(im,t=0):
 im=im.convert('RGBA');assert im.size==(16,16)
 key=(im.tobytes(),t)
 if key in cache:return cache[key]
 i=len(tiles);tiles.append(im.copy());types.append(t);cache[key]=i;return i
def source(name,index=None):
 im=Image.open(HD/(name+'.webp')).convert('RGBA')
 if index is not None:
  x,y,w,h=sheets[name][index];im=im.crop((x,y,x+w,y+h))
  box=im.getbbox()
  if box: im=im.crop(box)
 return im
def textured(name,variant=0,typ=0,tint=None):
 im=source(name); w,h=im.size; side=min(w,h)//2; x=(variant*137)%(w-side+1);y=(variant*101)%(h-side+1)
 im=im.crop((x,y,x+side,y+side)).resize((16,16),R)
 if tint is not None:im=Image.blend(im,Image.new('RGBA',(16,16),tint),.38)
 return add(im,typ)
grass=[textured('meadow',i) for i in range(4)]
path=[textured('floorStone',i,tint=(156,105,58,255)) for i in range(4)]
stone=[textured('floorStone',i,tint=(84,73,66,255)) for i in range(4)]
rock=[textured('granite',i,1,tint=(66,59,63,255)) for i in range(4)]
water=[textured('shallows',i,8,tint=(28,93,122,255)) for i in range(3)]
wood=[textured('floorWood',i) for i in range(3)]
solid_grass=add(tiles[grass[0]],1)
solid_path=add(tiles[path[0]],1)
lantern=source('orchard',6); icon=ImageOps.contain(lantern,(16,16),R); frame=Image.new('RGBA',(16,16));frame.alpha_composite(icon,((16-icon.width)//2,16-icon.height));lantern_tile=add(frame)
crystal=source('loot',10); ico=ImageOps.contain(crystal,(16,16),R); frame2=Image.new('RGBA',(16,16));frame2.alpha_composite(ico,((16-ico.width)//2,16-ico.height)); crystal_tile=add(frame2)
frame.save(dbdir/'items/lantern.png')
# Custom 2-layer map format. Lower tiles encode index+1 as LE u16; upper encodes tile+0x10000+1 as LE u32.
rng=random.Random(4105)
def make_map(mid,name,w,h,ground,music,look=44):
 return dict(Id=mid,Name=name,Folder=0,Width=w,Height=h,Look=look,Music=music,Tileset=1,lower=[rng.choice(ground) for _ in range(w*h)],upper=[-1]*(w*h))
def put(m,x,y,t,upper=False):
 if 0<=x<m['Width'] and 0<=y<m['Height']:m['upper' if upper else 'lower'][y*m['Width']+x]=t
def rect(m,x,y,w,h,ts):
 for yy in range(y,y+h):
  for xx in range(x,x+w):put(m,xx,yy,rng.choice(ts))
def border(m,ts):
 w,h=m['Width'],m['Height'];rect(m,0,0,w,2,ts);rect(m,0,h-2,w,2,ts);rect(m,0,0,2,h,ts);rect(m,w-2,0,2,h,ts)
def graphic(m,name,idx,x,y,tw,th,collision=False):
 im=ImageOps.contain(source(name,idx),(tw*16,th*16),R)
 canvas=Image.new('RGBA',(tw*16,th*16));canvas.alpha_composite(im,((canvas.width-im.width)//2,canvas.height-im.height))
 for yy in range(th):
  for xx in range(tw):
   tile=canvas.crop((xx*16,yy*16,(xx+1)*16,(yy+1)*16))
   if tile.getchannel('A').getbbox():
    put(m,x+xx,y+yy,add(tile),True)
    if collision and yy>=th-2 and sum(tile.getchannel('A').getdata())>16*16*255*.24:
     put(m,x+xx,y+yy,solid_path)
v=make_map(1,'Valbois - village',40,32,grass,2)
border(v,[solid_grass]);rect(v,17,2,6,28,path);rect(v,2,14,36,4,path);rect(v,13,10,14,8,path)
# Original buildings and environmental objects, not Zelda scenery.
graphic(v,'villageHD',1,3,4,8,8,True)
graphic(v,'villageHD',2,28,4,8,8,True)
graphic(v,'cottages',0,4,20,7,7,True)
graphic(v,'villageHD',0,26,19,10,10,True)
for x,y,i in [(3,12,0),(10,3,1),(30,12,2),(36,19,1),(3,28,3),(34,27,0),(13,24,8)]:
 graphic(v,'orchard',i,x,y,3,4,True)
graphic(v,'orchard',4,23,11,4,4,True)
graphic(v,'orchard',6,15,18,2,3,False);graphic(v,'orchard',6,23,18,2,3,False)
# The original Emberburrow villager is a static upper-layer original image; event logic is independent.
graphic(v,'locals',0,19,20,2,2,False)
# Gate icon, original arch and clear walkable approach.
graphic(v,'arches',0,18,2,4,3,False);rect(v,18,5,4,3,path)
mine=make_map(2,'Galerie du cuivre',32,24,stone,18,67)
border(mine,rock);rect(mine,6,3,20,3,rock);rect(mine,3,9,9,3,rock);rect(mine,20,9,9,3,rock)
# Mining gallery central corridor and two explorable chambers.
rect(mine,13,2,6,19,stone);rect(mine,7,13,18,5,stone)
rect(mine,3,18,9,3,water);rect(mine,8,18,4,3,wood)
for x,y,i in [(4,5,7),(25,5,7),(5,14,6),(24,14,6),(9,6,7),(22,6,7)]:
 graphic(mine,'mineProps',i,x,y,3,3,False)
for x,y in [(12,14),(21,16),(10,15),(24,9)]:put(mine,x,y,crystal_tile,True)
graphic(mine,'arches',0,14,2,4,4,False)
put(mine,16,7,lantern_tile,True)
def enc_u16(nums):return base64.b64encode(struct.pack('<'+'H'*len(nums),*nums)).decode()
def enc_upper(nums):return base64.b64encode(struct.pack('<'+'I'*len(nums),*[0 if t<0 else 65536+t+1 for t in nums])).decode()
def serialize(m):
 d={k:x for k,x in m.items() if k not in ('lower','upper')}
 d['Tiles']=enc_u16([0]*len(m['lower']))
 d['Own']=enc_u16([t+1 for t in m['lower']])
 d['Upper']=enc_upper(m['upper'])
 return d
cols=16;rows=(len(tiles)+cols-1)//cols
atlas=Image.new('RGBA',(cols*16,rows*16))
for n,t in enumerate(tiles):atlas.alpha_composite(t,((n%cols)*16,(n//cols)*16))
atlas.save(OUT/'zelda3_tilesets/1.png')
world={'Version':1,'Kind':'Empty','Name':'Emberburrow - Valbois','Folders':[],'Maps':[serialize(v),serialize(mine)],'Start':{'Map':1,'X':19,'Y':23},'Tilesets':[{'Id':1,'Name':'Emberburrow original art','Picture':'zelda3_tilesets/1.png','Types':types}],'NextMapId':3,'NextFolderId':1}
# Declarative quest; stable IDs and explicit persistence.
def cmd(op,n=None,t=None):
 d={'Op':op}
 if n is not None:d['N']=n
 if t is not None:d['T']=t
 return d
def text(t):return cmd('text',t=t)
def transfer(m,x,y,f=2):return cmd('transfer',[3,m,x,y,f,1])
def page(commands,*,switch=0,selfswitch=None,sprite=None,trigger='Action'):
 d={'Trigger':trigger,'Commands':commands}
 if switch:d['Switch1']=switch
 if selfswitch:d['SelfSwitch']=selfswitch
 if sprite is not None:d['Sprite']=sprite;d['GameBehavior']=False;d['Speed']=2
 if trigger=='Touch':d['Through']=True;d['Priority']='Below'
 return d
def ev(i,m,x,y,name,*pages):return {'Id':i,'Name':name,'Map':f'map:{m:X}','X':x,'Y':y,'Pages':list(pages)}
events=[
 ev(1,1,19,21,'Maitre des lanternes',page([text('Bienvenue a Valbois![2]La mine a perdu sa[3]lanterne de cuivre.'),text('Entre par la porte[2]au nord. Trouve la[3]lanterne et reviens.'),cmd('switch',[1,1,1])]),
    page([text('La galerie est au[2]nord. Reviens avec[3]la lanterne.')],switch=1),
    page([text('Tu as sauve Valbois![2]La premiere lanterne[3]brille de nouveau.'),cmd('rupees',[25]),cmd('switch',[3,3,1])],switch=2),
    page([text('Merci, aventurier![2]Le village est sauf.')],switch=3)),
 ev(2,1,19,5,'Entree de la mine',page([text('Parle au gardien[2]des lanternes avant[3]de partir.')],trigger='Touch'),page([transfer(2,16,19,1)],switch=1,trigger='Touch')),
 ev(3,2,16,20,'Retour a Valbois',page([transfer(1,19,7,2)],trigger='Touch')),
 ev(4,2,16,7,'Lanterne de cuivre',page([text('Lanterne trouvee![2]Sa lumiere protege[3]les mineurs.'),cmd('ownitem',[1,1]),cmd('switch',[2,2,1]),cmd('variable',[1,1,0,0,1,0]),cmd('selfswitch',[0,1])],trigger='Touch'),
      page([],selfswitch='A',trigger='Touch')),
 ev(5,2,12,14,'Cristal de cuivre',page([cmd('rupees',[10]),text('Dix pieces de cuivre.'),cmd('selfswitch',[0,1])],trigger='Touch'),page([],selfswitch='A',trigger='Touch')),
 ev(6,1,14,18,'Panneau',page([text('VALBOIS[2]Nord: galerie.[3]Sud: le village.')])),
 ev(7,2,14,18,'Panneau de mine',page([text('GALERIE DU CUIVRE[2]Marche vers le nord.[3]Sortie au sud.')])),
 ev(8,1,0,0,'Accueil de Valbois',page([text('Bienvenue a Valbois![2]Retrouve la lanterne[3]de cuivre a la mine.'),cmd('switch',[1,1,1])],trigger='Enter'),page([],switch=1,trigger='Enter')),
 ev(9,1,19,9,'Retour du courageux',page([],trigger='Touch'),page([text('La lanterne est sauve![2]Valbois te remercie.'),cmd('rupees',[25]),cmd('switch',[3,3,1])],switch=2,trigger='Touch'),page([],switch=3,trigger='Touch')),
]
book={'Version':1,'Switches':['Quete lancee','Lanterne recuperee','Quete terminee'],'Variables':['Lanternes trouvees'],'Events':events,'Common':[{'Id':1,'Name':'Lueur de cuivre','Trigger':'Call','Commands':[text('La lanterne eclaire[2]ton chemin.')] }],'NextEventId':10,'NextCommonId':2}
# Source images, sound and original title assets.
npc=ImageOps.contain(source('locals',0),(32,40),R); np=Image.new('RGBA',(32,40));np.alpha_composite(npc,((32-npc.width)//2,40-npc.height));np.save(dbdir/'characters/gardien.png')
bg=ImageOps.fit(Image.open(SRC/'art/hamlet.webp').convert('RGBA'),(640,360),method=R)
logo=ImageOps.contain(Image.open(SRC/'art/logo.webp').convert('RGBA'),(410,135),R)
bg.alpha_composite(logo,((640-logo.width)//2,22));bg.save(dbdir/'system/title.png')
for f in ('valbois','galeries','ouverture'):
 shutil.copy2(SRC/'audio/valbois'/(f+'.mp3'),dbdir/'music'/(f+'.mp3'))
db={'sprites':{'0x16':{'name':'Gardien de Valbois','look':{'picture':'characters/gardien.png','frameWidth':32,'frameHeight':40,'originX':16,'originY':34,'animations':[{'name':'idle','frames':[0],'times':[8]}],'otherwise':'idle'}}},'effects':{},'system':{'title':'picture','titlePicture':'system/title.png'},'music':{'1':{'file':'music/ouverture.mp3','volume':65},'2':{'file':'music/valbois.mp3','volume':70},'18':{'file':'music/galeries.mp3','volume':70}},'ownItems':[{'id':1,'name':'Lanterne de cuivre','icon':'items/lantern.png','does':'common','common':1,'magic':0}],'start':{'hearts':3,'rupees':0,'equipment':{'Sword':1}}}
for n,d in [('zelda3_world.json',world),('zelda3_events.json',book),('zelda3_database.json',db)]: (OUT/n).write_text(json.dumps(d,ensure_ascii=True,indent=2)+'\n')
# Validate references and walkable arrival points, calculate a deterministic world reachability graph.
from collections import deque
def reach(m,start):
 w,h=m['Width'],m['Height']; q=deque([start]);seen={start}
 while q:
  x,y=q.popleft()
  for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
   xx,yy=p
   if p not in seen and 0<=xx<w and 0<=yy<h and types[m['lower'][yy*w+xx]]==0:seen.add(p);q.append(p)
 return seen
for m,start,targets in [(v,(19,23),[(19,22),(19,5),(19,7)]),(mine,(16,19),[(16,8),(16,20)])]:
 seen=reach(m,start)
 for x,y in targets: assert (x,y) in seen,(m['Name'],(x,y))
 assert len(m['lower'])==m['Width']*m['Height']
 assert len(m['upper'])==len(m['lower'])
assert len(set(e['Id'] for e in events))==len(events)
for e in events:
 m=v if e['Map']=='map:1' else mine
 assert 0<=e['X']<m['Width'] and 0<=e['Y']<m['Height']
 for p in e['Pages']:
  for c in p['Commands']:
   if c['Op']=='transfer':
    _,mid,x,y,*_=c['N'];target={1:v,2:mine}[mid];assert types[target['lower'][y*target['Width']+x]]==0
print('Validated:',len(world['Maps']),'maps;',len(events),'events;',len(tiles),'original tiles; two-way quest route reachable.')
print('Assets:',sum(x.stat().st_size for x in OUT.rglob('*') if x.is_file()),'bytes')
