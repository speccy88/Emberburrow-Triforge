namespace Emberburrow;
public sealed partial class Valbois
{
    private readonly Color[] shade = new Color[48*27];
    private void Lighting(UiPainter p)
    {
        if (area==null) return;
        var pos=Game.World.PointOn(p,FeetX,FeetY-12);
        float a = Shadow ? .61f : Wild || floor==0 ? .27f : .56f;
        for (int y=0;y<27;y++)
            for(int x=0;x<48;x++)
            {
                float u=(x-23.5f)/24,v=(y-13f)/13.5f;
                float r=(u*u+v*v)*.51f;
                shade[y*48+x]=new Color(12,8,26)*(a*r);
            }
        p.Veil(48,27,shade,p.GameView);
        float s=p.GameScale;
        if(floor>0) p.Glow(pos,48*s,48*s,Gold*.085f);
        int n=0;
        foreach(var l in area.Lights)
        {
            var q=Game.World.PointOn(p,l[0],l[1]);
            float size=s*l[2]*(.91f+.07f*MathF.Sin((frame+n++*18)/13f));
            if (q.X < -size || q.Y < -size || q.X>p.Width+size || q.Y>p.Height+size) continue;
            p.Glow(q,size,size,Tints[l[3]+1]*(floor>0?.16f:.085f));
        }
        MirrorLight(p);
        if(!Shadow && floor==0 && V(2)==0 && (!S(1)||S(2)&&!S(3)||S(4)&&!S(5)||S(6)&&!S(7)||S(8)&&!S(9)))
        {
            var leon=area.Objects.FirstOrDefault(o=>o.Kind=="npc" && o.Index==8);
            if (leon==null || Range(FeetX-leon.X*16-8,FeetY-leon.Y*16-8)<24) return;
            var v=Game.World.PointOn(p,leon.X*16+8,leon.Y*16-29+MathF.Sin(frame*.07f)*1.5f);
            p.Glow(v,11*s,11*s,Gold*.44f);
            p.Circle(v,5*s,Dark);
            p.Circle(v,4*s,Gold);
            p.Fill(new Rectangle((int)(v.X-.72*s),(int)(v.Y-2.9*s),(int)(1.55*s),(int)(3.4*s)),Dark);
            p.Circle(v+new Vector2(0,2*s),.83f*s,Dark);
        }
    }
}
