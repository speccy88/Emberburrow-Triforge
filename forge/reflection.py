"""Valcendre. The same coordinate system as Valbois, with independent collision and ruins."""
from .world import Place, SOLID, FLOOR, SPIKE, ICE, SHALLOWS, tone, texture, shade
from .art import R
from PIL import ImageDraw
import numpy as np

OFFSET=17
NAMES=['Valcendre','Porche sans lune','Cloître du pendule','Beffroi fendu','Fosse du Limier','Vannes funèbres','Nef submergée','Crypte des marées','Baptistère','Chapelle des reflets','Nef du silence','Transept brisé','Œil de verre','Chambre du glas','Four des reliques','Veillée rouge','Trône de suie']
TITLES=['Valcendre','Moonless Porch','Pendulum Cloister','Split Belfry','Hound’s Pit','Mourning Gates','Sunken Nave','Tidal Crypt','Baptistery','Chapel of Reflections','Silent Nave','Broken Transept','Glass Eye','Knell Chamber','Reliquary Kiln','Crimson Vigil','Throne of Soot']
ZONES=['Valcendre','Abbaye des cendres','Cryptes noyées','Cathédrale de verre','Bûcher des rois']
REGIONS=['Valcendre','Ash Abbey','Flooded Crypts','Glass Cathedral','Pyre of Kings']
SPIRITS=[('Mâchefer, le Limier','Clinker, the Hound'),('Sœur Ondine','Sister Undine'),('Le Chevalier sans nom','The Nameless Knight'),('Le Roi des suies','The Soot King')]
# These three central gorges sever the entire light map. Only a detour in the other world reaches the north side.
GORGES=(3,7,11,14)
SHELVES=(1,6,9,13)
STONES=[None,(31,7),(7,7),(7,25),(31,16),(7,7),(31,25),(31,7),(7,16),(7,25),(31,7),(31,25),(7,7),(31,7),(7,16),(7,25),(31,16)]
TINTS=[((16,13,28),(83,73,106)),((15,25,42),(55,94,118)),((26,12,44),(103,64,117)),((30,11,28),(110,47,51))]

def sever(m):
    # The cat can see the other bank, but the underground passage exists only in Valcendre.
    y=11
    m.rect(0,y,m.w,2,'~',SOLID)
    m.blend(m.water(m.zone or 1),'~',2,'#110e24')
    for x in (4,10,16,22,28,34):
        m.stamp('valcendre',11,x,11,2.55,1.55,False)
    for x in (17,21):
        m.stamp('valcendre',5,x,13,1.35,2.7,True,0,89)
        m.light(x,12,52,2)

def new(art,depth,seed):
    m=Place(art,depth,seed+913)
    m.d=depth+OFFSET
    m.name=NAMES[depth]
    m.folder=5 if not depth else 6+m.zone
    m.music=[24,25,26,27,28][m.zone+1]
    return m

def nighttown(art,seed):
    v=new(art,0,seed)
    rng=v.rng
    v.rect(0,0,41,35,'~',SOLID)
    v.rect(2,3,37,29,'g')
    for x in (6,18,32):v.rect(x,8,4,21,'p')
    for y in (9,19,28):v.rect(4,y,33,3,'p')
    v.rect(14,17,13,10,'p')
    # No central bridge. Across the stream, a ruined abbey stands where the mine was.
    v.rect(0,12,41,4,'~',SOLID)
    for x in [6,32]:v.rect(x,11,3,6,'p')
    v.block(0,0,v.w,3);v.block(0,32,v.w,3)
    v.ground=texture(tone(art.full('meadow').resize((218,218),R),(23,14,39),(115,61,75),176,30),v.size)
    v.blend(tone(art.full('fieldstone').resize((104,86),R),(52,42,72),(167,143,152),193,16),'p',6,'#3b2438')
    v.blend(tone(v.water(2),(14,13,34),(81,152,162),181),'~',3,'#191024')
    for x in [6,32]:
        for k in (x*16-1,(x+3)*16-1):
            draw=ImageDraw.Draw(v.ground)
            for di,c in enumerate(('#24142d','#ad8093','#644661','#271831')):
                draw.line((k+di,180,k+di,269),c)
    for x in range(1,42,3):
        v.stamp('valcendre',2,x,rng.choice([2,3]),5,5,shadow=165)
        v.stamp('valcendre',2,x,36,5,5,shadow=165,flip=True)
    for x in (0,40):
        for y in (6,10,19,24,29):v.stamp('valcendre',2,x,y,5,5,shadow=150,flip=x>20)
    for x,y,w,i in ((7,8,7,1),(20,8,9.6,0),(33,8,6.4,1),(6,28,7,7),(34,28,7,0)):
        v.stamp('valcendre',i,x,y,w,w,shadow=218,flip=x>25)
        v.block(x-3,y-4,7,5)
        v.light(x,y-1,66,3)
    for x,y in [(3,20),(12,25),(28,25),(30,7),(12,8),(14,30),(27,30),(37,21),(11,16),(30,16)]:
        v.stamp('valcendre',2,x,y,4.6,5.4,True,1,188,x>19)
    v.stamp('valcendre',3,25,20,3.6,4.2,True,2,160)
    v.light(25,19,51,1)
    for x in (15,17,23,25):
        v.stamp('valcendre',4,x,25,1.75,2.1,True,1,188)
    for x,y in [(16,9),(24,9),(17,17),(23,17),(16,22),(24,22),(10,21),(30,21),(11,29),(29,29)]:
        v.stamp('valcendre',5,x,y,1.4,2.8,True,1,180)
        v.light(x,y-1.25,47,1)
    for x in (4,10,14,26,30,36):
        for y in (11,17):
            if v.types[y,x]!=SOLID:v.stamp('valcendre',11,x,y,2,2,True,1,90)
    for x in [3,12,15,26,29,37]:
        v.stamp('valcendre',6,x,30,2.25,3.2,True,1,161)
    return v

def cloister(art,d,seed):
    v=new(art,d,seed)
    z,rng=v.zone,v.rng
    v.rect(0,0,39,33,'#',SOLID)
    def vault(x,y,a,b,t='.'):
        for row in range(-b,b+1):
            step=max(0,abs(row)+min(3,b)-b)
            v.rect(x-a+step,y+row,(a-step)*2+1,1,t)
    def hall(x0,y0,x1,y1,margin=1):
        if x0==x1:v.rect(x0-margin,min(y0,y1),margin*2+1,abs(y1-y0)+1,'h')
        else:v.rect(min(x0,x1),y0-margin,abs(x1-x0)+1,margin*2+1,'h')
    # Each inscription is a different plan for the nave. x denotes a place
    # on the far side of an intentional break which has to be reached by crossing.
    abbey=d%4==0
    vault(19,8,8 if abbey else 6,5)
    vault(19,25,6,4)
    vault(19,16,7 if d in (10,13,14) else 5,4)
    for x in (7,31):
        for y in (7,16,25):vault(x,y,rng.randint(4,5),rng.randint(3,4))
    # Horizontal galleries, ordered north to south. L or R is a single buttress.
    pattern=['','BLR','BRB','BBL','BBB','LLB','BRR','RBL','BLB','LBR','RBL','BBR','BRB','BLR','RBB','LBR','BBB'][d]
    for y,marks in zip((7,16,25),pattern):
        if marks in 'LB':hall(7,y,19,y,2 if y==16 else 1)
        if marks in 'RB':hall(19,y,31,y,2 if y==16 else 1)
    for x in (7,19,31):
        if x==19 or d%5!=x%5:hall(x,7,x,16,2 if x==19 else 1)
        if x==19 or d%3!=x%3:hall(x,16,x,25,2 if x==19 else 1)
    # The tide blocks the south crossing. On these levels the bridge in
    # Emberburrow is essential, even though both ends lie in the crypt.
    if d in SHELVES:v.rect(0,20,39,2,'~',SOLID)
    elif d in (5,10,15):
        v.rect(12,20,15,2,'~',SOLID)
        hall(7 if d!=10 else 31,16,7 if d!=10 else 31,25,1)
    else:
        v.rect(10,20,6,2,'~',SOLID)
        v.rect(23,20,6,2,'~',SOLID)
    if d in GORGES:
        # A processional causeway hidden below the flooded passages of the mine.
        v.rect(0,11,39,2,'~',SOLID)
        x={3:19,7:7,11:31,14:19}[d]
        hall(x,7,x,16,2)
        if x!=19:hall(x,7,19,7,1)
        if x!=19:hall(x,16,19,16)
        for i in [x-3,x+3]:v.rect(i,11,1,2,'#',SOLID)
    if d==6:
        # Isolated target in a pool. It can be hit by arrows, never by walking.
        v.rect(16,11,7,5,'~',SOLID)
        v.rect(19,13,1,1,'p')
        hall(7,7,7,16,1)
        hall(7,7,19,7,1)
    if z==1:
        for x in (8,29):v.rect(x,8,2,1,'w',SHALLOWS)
    if z==2:
        for x in (17,20):v.rect(x,23,2,2,'i',ICE)
    if z==3:
        for x,y in [(11,7),(27,7),(17,9),(21,9),(14,16),(24,16),(18,23),(20,23)]:
            if v.types[y,x]==FLOOR:v.rect(x,y,1,1,'!',SPIKE)
    dark,bright=TINTS[z]
    rock=art.full('floorStone').resize((190,175),R)
    stone=art.full('fieldstone').resize((126,109),R)
    v.ground=texture(tone(stone,dark,bright,194,26),v.size)
    for y in range(0,v.h,2):
        for x in range(0,v.w,2):
            if v.climate[y,x]!='#':continue
            block=art.sprite('granite',rng.randrange(8),37,35)
            cap=tone(block,dark,bright,158)
            cap.putalpha(block.getchannel('A'))
            v.ground.alpha_composite(cap,(x*16-2,y*16-3))
    low=[(42,38,60),(33,48,70),(50,34,68),(61,35,48)][z]
    high=[(138,127,150),(100,142,152),(159,122,182),(156,104,108)][z]
    v.blend(tone(rock,low,high,118,10),'.h!pwi',2,'#0f0a23')
    v.blend(tone(stone,low,high,170,13),'h',1)
    v.blend(tone(v.water(z or 2),dark,[(111,52,127),(51,164,194),(162,74,202),(247,83,36)][z],144),'~',2,'#24112a')
    v.blend(tone(rock,(27,56,74),(69,136,173),121),'w')
    v.blend(tone(rock,(48,99,126),(167,203,234),124),'i')
    # Punctuate stone paving with architectural steps and a weathered carpet.
    draw=ImageDraw.Draw(v.ground)
    for y in range(4,29):
        if any(v.types[y,x]!=FLOOR for x in (18,19,20)):continue
        if d in (6,) and 11<=y<=15:continue
        color=[((56,22,48),(145,52,74)),((21,40,57),(43,95,118)),((49,21,75),(100,68,139)),((74,19,39),(145,41,51))][z]
        stripe=tone(art.full('floorWood').crop((4,2,128,56)).resize((36,16),R),*color,99)
        v.ground.alpha_composite(stripe,(294,16*y))
        for x in [294,329]:
            draw.line((x,y*16,x,y*16+15),'#301931')
            x+=2 if x==294 else -2
            draw.line((x,y*16,x,y*16+15),'#ac775e')
            if y%2==0:draw.polygon([(x-2,y*16+8),(x,y*16+5),(x+2,y*16+8),(x,y*16+11)],'#e3b970')
    for y,x in zip(*np.where(v.climate=='!')):
        v.stamp('mineGear',9,int(x),int(y),1,1,False)
        v.light(int(x),int(y),20,3)
    # No props obstruct ritual objects, their approach tiles or the archery sight lines.
    for x in [7,31]:
        for y in (7,16,25):
            for sign in (-1,1):
                a,b=x+sign*3,y-2
                if v.types[b,a]==SOLID:continue
                t=rng.choice([[8,9,4],[4,5,6],[8,10,5],[9,6,8]][z])
                v.stamp('valcendre',t,a,b,2.2 if t!=10 else 2.6,3.1,True,1,164,sign==1)
                if t in (5,9,10):v.light(a,b-1,47,[3,1,2,3][z])
    for y in (5,14,23):
        for x in [15,23]:
            if v.types[y,x]==SOLID:continue
            v.stamp('valcendre',8 if y!=5 else 6,x,y,1.7 if y!=5 else 2.5,3.6,True,1,188)
            v.light(x,y-1,46,[1,1,2,3][z])
    for x,y in [(16,18),(22,18),(16,27),(22,27),(16,9),(22,9)]:
        if v.types[y,x]==FLOOR:
            v.stamp('valcendre',5,x,y,1.1,2.35,True,1,162)
            v.light(x,y-1,49,[1,1,2,3][z])
    v.stamp('valcendre',[9,7,10,0][z],19,4,5,5,False,0,172)
    v.block(17,3,5,2)
    if d==1:v.block(22,4)
    v.light(19,4,57,z)
    v.light(19,25,64,2)
    return v
