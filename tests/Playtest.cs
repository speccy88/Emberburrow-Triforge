// Compiled only with -p:Playtest=true on an SSD sandbox profile. This is a controller,
// not a cheat mode. All writes are to this controller's bookkeeping or the joypad.
namespace Emberburrow;
public sealed partial class Valbois
{
    private readonly string plan = Environment.GetEnvironmentVariable("VALBOIS_SCENARIO") ?? "route";
    private int pressedAt, lastTap, lastSwing, lastLocation=-1, goalId=-99, useNext, rest, delayAt, prevHp;
    private int hold, startFrame, padFrame, stopped;
    private string goalLabel;
    private static readonly Buttons[] Way = [Buttons.Up,Buttons.Down,Buttons.Left,Buttons.Right];
    private bool All => plan=="all";

    partial void Playtest(InputArgs input)
    {
        padFrame=(int)input.Frame;
        var next = Decide();
        if (hold!=(int)next)
        {
            if (hold!=0) Log($"Pad {startFrame}-{padFrame-1}:{hold}");
            hold=(int)next; startFrame=padFrame;
        }
        input.Held=next;
    }
    private Buttons Tap(Buttons choice,int gap=4)
    {
        if(padFrame-lastTap<gap || (prior&choice)!=0) return Buttons.None;
        lastTap=padFrame;
        return choice;
    }
    private void Target(int id,string name)
    {
        if (id==goalId && name==goalLabel) return;
        goalId=id;goalLabel=name;pressedAt=padFrame;
        Log($"Goal {padFrame} · {floor} · {id} {name} · {FeetX},{FeetY} · HP {Game.Link.Health} · V1={V(1)} · V4={V(4)} · ore {V(5)} · gold {Game.Link.Rupees}");
    }
    private Buttons Decide()
    {
        if (stopped>0) return Buttons.None;
        if (area==null || !Game.World.IsPlaying || padFrame<920) return Buttons.None;
        if (padFrame%220==0 || prevHp!=Game.Link.Health && Game.Link.Health<24)
        {
            prevHp=Game.Link.Health;
            Log($"Spot {padFrame} · floor {floor} · feet {FeetX},{FeetY} · HP {prevHp} · {goalLabel} · {V(2)} · {panel} · left {foes.Count(f=>f.IsAlive)}");
        }
        if (lastLocation!=floor)
        {
            lastLocation=floor;
            goalId=-99;
            useNext=0;
            delayAt=padFrame+10;
        }
        if (padFrame<delayAt) return Buttons.None;
        if (plan=="trade") return Shopping();
        if (panel==Panel.End) return Tap(Buttons.A,15);
        if (V(2)!=0)
        {
            bool refuse=book.Lines[V(2)].Choice && book.Lines[V(2)].Speaker!=1;
            return Tap(refuse?Buttons.B:Buttons.A,16);
        }
        if (plan=="echo") return Secrets();
        if (panel==Panel.Bag)
        {
            if (useNext>0)
            {
                var list=Owned();
                int n=list.FindIndex(i=>i.Id==useNext);
                if(n<0) { useNext=0; return Tap(Buttons.B); }
                return Tap(cursor==n ? Buttons.A : Buttons.Down);
            }
            if (V(14)>0 && V(19)<6) return Tap(training<0?Buttons.Right:Buttons.A);
            return Tap(Buttons.B);
        }
        if (panel!=Panel.None) return Tap(Buttons.B);
        if (useNext>0)
        {
            if (Equipped?.Id!=useNext) return Tap(Buttons.Start);
            var b=Tap(Buttons.Y);
            if (b!=Buttons.None) { useNext=0; rest=padFrame+65; }
            return b;
        }
        if (V(14)>0 && V(19)<6) return Tap(Buttons.Start);
        if (floor>0 && Game.Link.Health<=24 && padFrame>=rest)
        {
            if (V(6)>0) useNext=8;
            else if (V(1)>0 && Game.Link.Magic>=32) useNext=1;
            if (useNext>0) return Buttons.None;
        }
        if (floor==0)
        {
            if (!S(1) || Enumerable.Range(1,4).Any(n=>S(n*2) && !S(n*2+1)))
                return Use(9);
            if (All)
            {
                foreach(var task in book.Tasks)
                    if (task.Target!=10 && Ready(task) && !S(task.Flag)) return Use(task.Target+1);
                if ((V(9),V(5),Game.Link.Rupees) is (1,>=2,>=32) or (2,>=4,>=68) or (3,>=5,>=105)) return Use(2);
            }
            if (S(9))
            {
                stopped=padFrame;
                Log($"WIN {padFrame} · S9={S(9)} · lanterns={V(1)} · tasks={book.Tasks.Count(q=>S(q.Flag))} · pages={V(17)} · sword={V(9)} · knight={V(19)} · level={V(10)} · kills={V(8)} · gold={Game.Link.Rupees}");
                return Buttons.None;
            }
            Target(21,"Gate");
            return Navigate(20,8,false);
        }
        var nearby=foes.Where(s=>s.IsAlive && s.Data<Fighter>().Hp>0)
            .OrderBy(s=>Range(s.X-Game.Link.X,s.Y-Game.Link.Y)).FirstOrDefault();
        if (nearby!=null && Range(nearby.X-Game.Link.X,nearby.Y-Game.Link.Y)<(nearby==guardian?45:31))
            return Duel(nearby);
        if (All)
        {
            if (floor==14 && (!S(13) || S(95) && !S(115))) return Use(1414);
            if (floor==15 && S(95) && !S(115)) { Target(1502,"Go back to Raoul");return Navigate(19,29,false); }
            foreach (var kind in new[]{"tablet","chest","ore","brake","relic"})
            {
                var mark=area.Objects.FirstOrDefault(o=>o.Kind==kind);
                if (mark!=null && !(kind=="tablet"?S(180+floor):S(mark.Flag))) return Use(mark.EventId);
            }
        }
        if (area.Brake!=0 && !S(40+floor)) return Use(100*floor+10);
        if (guardian?.IsAlive==true && !S(20+floor))
        {
            Target(20+floor,"Keeper");
            return Navigate((guardian.X+8)>>4,(guardian.Y+14)>>4,false);
        }
        Target(floor*100+5,"North");
        return Navigate(19,4,false);
    }
    private Buttons Duel(Sprite s)
    {
        int dx=s.X-Game.Link.X,dy=s.Y-Game.Link.Y;
        int dir=Math.Abs(dx)>Math.Abs(dy) ? dx<0?2:3 : dy<0?0:1;
        int d=Range(dx,dy);
        if (padFrame%100==0 || padFrame>=1285 && padFrame<1318) Log($"Pair {padFrame} · aim {dx},{dy} · {Game.Link.Facing} · swing {Game.Link.SwordFrames} · hp {s.Health} · {Game.Link.IsSwingingSword} · sword {Game.Items[Equipment.Sword].Level} · prior {prior}");
        if (padFrame-lastSwing<=6) return Buttons.B;
        if (Game.Link.StunFrames>0 || Game.Link.IsSwingingSword) return Buttons.None;
        if ((int)Game.Link.Facing!=dir && d>3) return Way[dir];
        if (d>(s==guardian?25:18)) return Way[dir];
        if (padFrame-lastSwing>17)
        {
            lastSwing=padFrame;
            return Buttons.B;
        }
        return Buttons.None;
    }
    private Buttons Use(int key)
    {
        var mark=area.Objects.First(o=>o.EventId==key);
        Target(key,mark.Fr);
        return Navigate(mark.X,mark.Y,true);
    }
    private Buttons Navigate(int tx,int ty,bool action)
    {
        int cx=FeetX>>4,cy=FeetY>>4,dx=tx-cx,dy=ty-cy;
        if(Math.Abs(dx)+Math.Abs(dy)<=1 && action)
        {
            int toward=dx<0?2:dx>0?3:dy<0?0:1;
            if ((dx!=0 || dy!=0) && (int)Game.Link.Facing!=toward) return Way[toward];
            return Tap(Buttons.A,12);
        }
        if (cx==tx && cy==ty) return Buttons.None;
        bool blocked(int x,int y) => !area.Free(x,y) || (area.Grid[y][x]=='D' && (tx!=x || ty!=y)) ||
            (floor!=0 && y==29 && x>=18 && x<=20 && ty!=29 || floor!=0 && y==4 && x>=18 && x<=20 && ty!=4);
        Queue<(int x,int y,int dir)> queue=new();
        bool[,] seen=new bool[area.Width,area.Height];
        queue.Enqueue((cx,cy,-1));seen[cx,cy]=true;
        int dir=-1;
        while (queue.Count!=0 && dir<0)
        {
            var v=queue.Dequeue();
            for(int i=0;i<4;i++)
            {
                int x=v.x+DirX[i],y=v.y+DirY[i],way=v.dir<0?i:v.dir;
                if (x==tx && y==ty) { dir=way; break; }
                if (blocked(x,y) || seen[x,y]) continue;
                seen[x,y]=true;queue.Enqueue((x,y,way));
            }
        }
        if(dir<0) return Buttons.None;
        int offX=FeetX%16-8, offY=FeetY%16-8;
        if(dir<=1 && Math.Abs(offX)>1) return offX>0?Buttons.Left:Buttons.Right;
        if(dir>=2 && Math.Abs(offY)>1) return offY>0?Buttons.Up:Buttons.Down;
        return Way[dir];
    }
}
