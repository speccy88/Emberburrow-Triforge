namespace Emberburrow;

public sealed partial class Valbois
{
    // Triforge serializes the per-sprite state into the companion of each save state.
    private sealed class Fighter
    {
        public int Stage, Index, Kind, Max, Hp, Style, Tick, Wait, Telegraph, Rush, Rest, Hurt, Stun, X, Y, Phase;
        public bool Alerted, Active;
        public int Guard, Escape, FaceX, FaceY;
        public int RingAge, RingX, RingY, Gap;
        public bool Touched;
        public MoveKind Action;
        public int Reach => Kind >= 16 ? 27 : 19;
        public bool Elite => Kind is >= 16 and <= 31;
        public bool Archer => Kind is 3 or 8 or 9 or 11 or 13 or 15 or 19 or 20 or 21 or 24 or 27 or 29 or 30 or 31 or 33;
        public bool Flying => Kind is 4 or 13 or 27 or 29 or 32 or 33;
    }
    private sealed class Creature(Valbois owner, bool elite) : ModSpriteType
    {
        public override string Id => elite ? "Keeper" : "Creature";
        public override ActorKind Kind => elite ? ActorKind.Boss : ActorKind.Enemy;
        public override int Health => 200;
        public override int ContactDamage => elite ? 2 : 1;
        public override bool StaysOffScreen => true;
        public override HitBoxShape? HitBoxShape => elite ? Triforge.Api.HitBoxShape.Box32x28 : Triforge.Api.HitBoxShape.Box16x16;
        public override void Update(Sprite s) => owner.Think(s, s.Data<Fighter>());
        public override void Draw(Sprite s) => owner.ShowCreature(s, s.Data<Fighter>());
    }
    private sealed class Mote
    {
        public int Stage, Kind, Power, Ttl, Age, Ox, Oy;
        public float Dx, Dy;
    }
    private sealed class Token(Valbois owner, bool loot) : ModSpriteType
    {
        public override string Id => loot ? "Loot" : "Bolt";
        public override ActorKind Kind => loot ? ActorKind.Pickup : ActorKind.Projectile;
        public override bool StaysOffScreen => true;
        public override bool Untouchable => true;
        public override void OnSpawn(Sprite s) => s.Invincible = true;
        public override void Draw(Sprite s) => owner.DrawToken(s, s.Data<Mote>(), loot);
        public override void Update(Sprite s) => owner.MoveToken(s, s.Data<Mote>(), loot);
    }
    private Creature creature, keeper;
    private Token shot, pickup;
    private readonly List<Sprite> foes = new();
    private Sprite guardian;
    private bool music;
    private int cooldown, recovery;
    private void RegisterCombat(ModContext ctx)
    {
        creature = ctx.RegisterSprite(new Creature(this, false));
        keeper = ctx.RegisterSprite(new Creature(this, true));
        shot = ctx.RegisterSprite(new Token(this, false));
        pickup = ctx.RegisterSprite(new Token(this, true));
    }
    private void EnterCombat(bool restored)
    {
        foes.Clear(); effects.Clear();
        music = false; guardian = null;
        cooldown = 0; recovery = 0;
        var existing = Game.Actors.ModSprites.Where(s => s.Exists && (s.ModType == creature || s.ModType == keeper || s.ModType == pickup || s.ModType == shot)).ToArray();
        foreach (var s in existing)
        {
            if (!restored) { s.Remove(); continue; }
            if (s.ModType == shot || s.ModType == pickup) continue;
            var f = s.Data<Fighter>();
            if (f.Stage != Site || f.Hp <= 0 || (f.Elite && S(KeeperFlag))) { s.Remove(); continue; }
            foes.Add(s);
            if (f.Elite) guardian = s;
        }
        if (floor <= 0 || Works) { if (!restored) Set(31, 0); return; }
        // A state with no living creatures must stay empty. A regular entrance repopulates minor creatures.
        if (!restored)
        {
            // An enemy already driven off stays gone across a mirror trip.
            // Leaving this landing by bell or stairs resets only common foes.
            if (V(31) != floor) { Set(202, 0); Set(150 + Site, 0); Set(150 + Twin.Index, 0); Set(31, floor); }
            for (int j = 0; j < area.Spawns.Length; j++) Summon(j);
        }
        Log($"Roster {Site} · {foes.Count} actors · boss {guardian != null} · restored {restored}");
    }
    private void Summon(int j)
    {
        var a = area.Spawns[j];
        bool boss = a.Foe is >= 16 and <= 31;
        if (!boss && (V(150 + Site) & (1 << j)) != 0) return;
        if (boss && (Abbey ? !RingHere : S(KeeperFlag) || Shadow && !S(Ward))) return;
        var s = (boss ? keeper : creature).Spawn(a.X * 16, a.Y * 16 - 6);
        if (s == null) { LogWarning("No free actor slot"); return; }
        var f = s.Data<Fighter>();
        f.Stage = Site; f.Index = j; f.Kind = a.Foe;
        f.Style = a.Variant; f.Max = f.Hp = a.Hp; f.Wait = boss ? 18 : 35 + (j * 11) % 36;
        if (boss && Abbey && BellStage == 2) f.Hp = f.Max = 97;
        if (boss && V(100 + Site) > 0) f.Hp = Math.Min(f.Max, V(100 + Site));
        foes.Add(s);
        if (boss) guardian = s;
    }
    private static int Range(int dx, int dy) => Math.Max(Math.Abs(dx), Math.Abs(dy));
    private static Vector2 Aim(int x, int y) => x == 0 && y == 0 ? new Vector2(0, 1) : Vector2.Normalize(new Vector2(x, y));
    private bool FloorAt(int x, int y) => area.Free(x >> 4, y >> 4);
    private bool CanMove(int x, int y, int radius) =>
        FloorAt(x - radius, y - radius) && FloorAt(x + radius, y - radius) && FloorAt(x - radius, y + radius) && FloorAt(x + radius, y + radius);
    private void Move(Sprite s, int vx, int vy, int radius)
    {
        if (vx != 0 && CanMove(s.X + vx + 8, s.Y + 14, radius)) s.X += vx;
        if (vy != 0 && CanMove(s.X + 8, s.Y + vy + 14, radius)) s.Y += vy;
    }
    private void ShowCreature(Sprite s, Fighter f)
    {
        if (area == null || Site != f.Stage || f.Hp <= 0) return;
        int width = f.Elite ? 52 : 32;
        int x = s.X + 8, y = s.Y + 16;
        bool attacking = f.Telegraph > 0 || f.Rush > 0 || f.Rest > 22;
        int pose = attacking ? 2 : f.Stun > 0 ? 0 : (Game.Link.Y < s.Y - 20 && f.Active && f.Kind is not (18 or 20 or 22 or 25) ? 3 : (f.Tick / (f.Active ? 12 : 28)) % 2);
        if (f.Kind is >= 26 and < 30 or 31) pose = attacking ? (f.Telegraph > 0 ? 2 : 3) : (f.Tick / 24) % 2;
        int lift = f.Flying ? 6 + (int)(2 * MathF.Sin(f.Tick * .1f)) : 0;
        Game.Graphics.DrawShadow(x, y - 3);
        Game.Graphics.DrawWorld(Image("characters/foe" + f.Kind, width, width), pose, x - width / 2, y - width - lift, flipX: FeetX > x, flash: f.Hurt > 6 || f.Stun > 0 && f.Tick % 8 == 0);
    }
    private void Think(Sprite s, Fighter f)
    {
        if (f.Stage != Site || area == null || busy || f.Hp <= 0) return;
        f.Tick++;
        if (f.Hurt > 0) f.Hurt--;
        if (f.Stun > 0) f.Stun--;
        if (f.Rest > 0) f.Rest--;
        if (f.Guard > 0) f.Guard--;
        RingStep(f);
        int dx = Game.Link.X - s.X, dy = Game.Link.Y - s.Y;
        int distance = Range(dx, dy);
        if (distance > 162 && !f.Alerted) return;
        bool sight = Sight(s.X + 8, s.Y + 14, FeetX, FeetY);
        f.Active = (distance < (f.Elite ? 107 : 80 + f.Style * 8) || f.Alerted && distance < 136) && (sight || f.Telegraph > 0 || f.Rush > 0);
        if (!f.Active) return;
        if (!f.Alerted || (f.Telegraph == 0 && f.Rush == 0 && f.Rest > 0 && f.Rest <= 2))
        {
            f.FaceX = dx; f.FaceY = dy;
        }
        f.Alerted = true;
        if (InWard(f))
        {
            if (f.RingAge == 0) BeginPeal(s, f);
            s.Health = 200;
            return;
        }
        // IsHidden skips the engine's sword-picture offsets. Sweep from the native attack
        // state instead so every contact corresponds to the visible kitten's blade.
        var h = Game.Link;
        bool spin = Spinning;
        int look = (int)h.Facing, front = -dx * DirX[look] - dy * DirY[look], side = Math.Abs(dx * DirY[look] - dy * DirX[look]);
        bool blade = spin ? distance <= f.Reach + (S(690) ? 23 : 10) : front >= -3 && front <= f.Reach + 8 && side <= f.Reach;
        if (h.IsSwingingSword && blade && sight && f.Hurt == 0 && (spin || h.SwordFrames is >= 2 and <= 7))
        {
            int power = Game.Items[Equipment.Sword].Level * 2;
            s.Damage(spin ? power * 2 : power);
            if (spin && S(690) && distance > f.Reach + 10)
            {
                Log($"Wing · {distance} · frame {frame}");
                Pulse(s.X + 8, s.Y + 12, 16, Gold);
            }
            Play("hit", .25f);
        }
        else if (f.Rush > 0 && f.Stun == 0 && (f.Elite || f.Hurt == 0) && !h.IsSwingingSword)
        {
            s.CheckContactWithLink();
            // Native offsets belong to the hidden actor, never apply their incidental sword hit.
            s.Health = 200;
        }
        if (s.Health < 200)
        {
            int damage = 200 - s.Health;
            s.Health = 200;
            if (f.Hurt <= 0) Wound(s, f, damage + V(19) + Power(0), false);
            if (f.Hp <= 0 || InWard(f)) return;
        }
        if (f.Elite && f.Hp * 5 <= f.Max * 3 && !S(WaveFlag)) CallForHelp(s, f);
        // The kitten and the keeper have a wider silhouette than their native feet.
        // Stop rushes at contact so neither combatant can hide inside the other.
        if (distance < (f.Rush > 0 ? (f.Elite ? 16 : 10) : (f.Elite ? 22 : 16)))
        {
            if (f.Rush > 0) { f.Rush = 0; f.Rest = f.Kind is 26 or 28 ? 55 : 34; f.Wait = 30; }
            if (dx == 0 && dy == 0) { dx = -DirX[(int)Game.Link.Facing]; dy = -DirY[(int)Game.Link.Facing]; }
            int ox = s.X, oy = s.Y;
            Move(s, -Math.Sign(dx) * 2, -Math.Sign(dy) * 2, 5);
            if (s.X == ox && s.Y == oy) Move(s, Math.Sign(dy) * 2, -Math.Sign(dx) * 2, 4);
        }
        if (f.Stun > 0 || !f.Elite && f.Hurt > 0 || f.Rest > 0 || f.Guard > 0) return;
        if (f.Kind is 1 or 15 && f.Hp * 4 < f.Max * 3 && f.Escape < 13 && distance < 43)
        {
            f.Escape++;
            Move(s, -Math.Sign(dx), -Math.Sign(dy), 5);
            return;
        }
        if (f.Telegraph > 0)
        {
            if (--f.Telegraph == 0) Attack(s, f);
            return;
        }
        if (f.Rush > 0)
        {
            Move(s, f.X, f.Y, f.Elite ? 8 : 5);
            if (--f.Rush == 0) { f.Rest = f.Elite ? 35 : 38; f.Wait = f.Elite ? 32 : 48; }
            return;
        }
        var attack = NextMove(f, distance);
        bool cast = attack == MoveKind.Fan || attack == MoveKind.Mark;
        if (f.Wait > 0) f.Wait--;
        if (f.Wait == 0 && distance <= (cast ? 108 : f.Elite ? 63 : 42))
        {
            f.Action = attack;
            f.Telegraph = attack is MoveKind.Shock or MoveKind.Mark ? 34 : f.Elite ? 23 : 25;
            f.X = dx; f.Y = dy;
            if (!Buckler(f)) { f.FaceX = dx; f.FaceY = dy; }
            return;
        }
        if (distance < (cast ? 54 : 22) || f.Tick % (f.Flying || f.Elite ? 2 : 3) != 0) return;
        int mx = Math.Abs(dx) > 5 ? Math.Sign(dx) : 0, my = Math.Abs(dy) > 5 ? Math.Sign(dy) : 0;
        if (f.Style == 2 && distance > 32 && f.Tick % 42 < 12) (mx, my) = (my, -mx);
        Move(s, mx, my, f.Elite ? 8 : 5);
    }
    private void Attack(Sprite s, Fighter f)
    {
        var aim = Aim(f.X, f.Y);
        if (f.Action is MoveKind.Shock or MoveKind.Mark) Impact(s, f);
        else if (f.Action == MoveKind.Fan)
        {
            int n = f.Elite ? (f.Hp * 2 <= f.Max ? 2 : 1) : 0;
            for (int i = -n; i <= n; i++)
            {
                float angle = .33f * i, sn = MathF.Sin(angle), cs = MathF.Cos(angle);
                Fire(s.X + 8, s.Y + 14, new Vector2(aim.X * cs - aim.Y * sn, aim.X * sn + aim.Y * cs) * 1.6f, f.Kind is 3 or 8 ? -2 : f.Kind is 9 or 13 or 15 or 20 or 24 ? -3 : -1, f.Elite ? 6 : 4);
            }
            Play("spell", .3f);
            f.Rest = 31; f.Wait = f.Elite ? 23 : 65;
        }
        else
        {
            int speed = f.Elite && f.Hp * 2 <= f.Max ? 3 : 2;
            f.X = (int)Math.Round(aim.X * speed);
            f.Y = (int)Math.Round(aim.Y * speed);
            f.Rush = f.Elite ? 22 : 17;
            Play("blade", .21f);
        }
        f.Phase++;
        if (MayGuard(f) && f.Phase % 2 == 1) f.Guard = 26;
        if (f.Kind is 22 or 25 or 27 or 29 && f.RingAge == 0 && f.Phase % 2 == 1) BeginPeal(s, f);
    }
    private void Wound(Sprite s, Fighter f, int hit, bool freeze)
    {
        if (f.Hp <= 0 || hit <= 0) return;
        if (InWard(f)) { Play("parry", .26f); return; }
        if (freeze) f.Guard = 0;
        bool guarded = !freeze && FacingGuard(s, f);
        if (guarded || f.Guard > 0)
        {
            hit = guarded ? 1 : Math.Max(1, (int)Math.Ceiling(hit * .45));
            Play("parry", .28f);
            if (guarded) Log($"Guard {Site} · frame {frame}");
        }
        if (Abbey && f.Elite && !S(652 + BellStage) && f.Hp - hit <= f.Max / 2)
        {
            hit = f.Hp - f.Max / 2;
            SetFlag(652 + BellStage);
            f.Telegraph = f.Rush = f.Guard = f.Stun = 0;
            BeginPeal(s, f);
            Log($"Gilt {BellStage + 1} · {Site} · frame {frame}");
        }
        f.Hp -= hit;
        if (f.Elite) Set(100 + Site, Math.Max(0, f.Hp));
        FloatText(s, guarded ? T("Paré", "Guard") : hit.ToString(), guarded || freeze || f.Guard > 0 ? Aqua : Gold);
        f.Hurt = 12;
        if (freeze) f.Stun = f.Elite ? 36 : 100;
        if (!f.Elite || freeze)
        {
            f.Telegraph = f.Rush = 0; f.Rest = 16; f.Wait = 32;
        }
        f.Alerted = true;
        if (f.Hp > 0)
        {
            if (f.Elite) Log($"Hit {Site} · {hit} · {f.Hp}/{f.Max}");
            return;
        }
        if (!f.Elite && f.Index < 24) Set(150 + Site, V(150 + Site) | (1 << f.Index));
        Set(8, V(8) + 1);
        int exp = V(11) + (f.Elite ? 14 : 4 + area.Zone), level = Math.Max(1, V(10)), goal = 16 + level * 4;
        if (exp >= goal && level < 20)
        {
            exp -= goal; level++; Set(10, level); Set(14, V(14) + 1);
            Game.Link.Heal(8);
            Play("cristal");
            Alert(T($"Niveau {level}  ·  Amélioration dans le sac", $"Level {level}  ·  Upgrade in the bag"));
        }
        Set(11, exp);
        if (f.Elite)
        {
            if (Abbey) { Log($"Belfry {BellStage + 1} · {Site} · frame {frame}"); Play("glas", .52f); }
            SetFlag(KeeperFlag);
            Alert(Objective());
            Play("lueur");
            Game.Sound.PlayMusic((MusicTrack)(Abbey ? (Shadow ? 28 : 1) : Shadow ? 24 + area.Zone : new[] { 18, 17, 20, 22 }[area.Zone - 1]));
            music = false;
        }
        Log($"Defeat {Site}/{f.Kind} · XP {exp} · kills {V(8)} · boss {f.Elite}");
        int locationX = s.X, locationY = s.Y;
        Pulse(s.X + 8, s.Y, 15, f.Elite ? Gold : Aqua);
        // A removed sprite slot can be immediately recycled for the drop.
        foes.Remove(s);
        if (s == guardian) guardian = null;
        s.Remove();
        var drop = pickup.Spawn(locationX, locationY);
        if (drop != null)
        {
            var token = drop.Data<Mote>();
            int pick = (book.Seed + floor * 19 + f.Index * 7 + V(8) * 3) % 9;
            token.Stage = Site;
            token.Kind = f.Elite || pick < 3 ? 1 : pick == 4 ? 2 : pick == 5 ? 3 : 0;
            token.Power = f.Elite ? 16 : 3 + area.Zone;
            token.Ttl = 700;
        }
        if (!f.Elite) DropGear(locationX, locationY);
    }
    private void DropGear(int x, int y)
    {
        // Never put a second copy on the ground. An uncollected find can drop on a return visit.
        int index = 15 + floor;
        if (floor < 1 || Wild || index >= book.Gear.Length || Where(book.Gear[index]) != Place.Missing) return;
        if (Game.Actors.ModSprites.Any(s => s.Exists && s.ModType == pickup && s.Data<Mote>().Kind == 4)) return;
        var item = pickup.Spawn(x, y);
        if (item == null) return;
        var m = item.Data<Mote>();
        m.Kind = 4; m.Power = index; m.Stage = Site; m.Ttl = 1200;
    }
    private void Fire(int x, int y, Vector2 vel, int type, int damage)
    {
        var bullet = shot.Spawn(x - 8, y - 14);
        if (bullet == null) return;
        var m = bullet.Data<Mote>();
        m.Stage = Site; m.Ttl = 112; m.Power = damage; m.Kind = type;
        m.Dx = vel.X; m.Dy = vel.Y; m.Ox = x; m.Oy = y;
    }
    private void DrawToken(Sprite s, Mote m, bool loot)
    {
        if (m.Stage != Site) return;
        int x = s.X + 8, y = s.Y + 14;
        if (!loot)
        {
            string spell = m.Kind switch { -2 or 6 => "shaft", -3 => "curse", 7 or 11 => "tide", 10 => "ice", _ => "flame" };
            int angle = ((int)MathF.Round(MathF.Atan2(m.Dy, m.Dx) * 12 / MathF.PI) + 24) % 24;
            Game.Graphics.DrawWorldInFront(Image("characters/" + spell, 32, 32), angle, x - 16, y - 26);
            return;
        }
        string sprite = m.Kind switch { 1 => "heart", 2 => "gem", 3 => "ore", _ => "coin" };
        if (m.Kind == 4)
        {
            var item = book.Gear[m.Power];
            sprite = "gear" + (item.Hidden ? 5 : item.Icon);
        }
        int lift = (m.Kind == 4 ? 8 : 1) + m.Age / 20 % 2;
        Game.Graphics.DrawShadow(x, y);
        Game.Graphics.DrawWorldInFront(Image("world/" + sprite), 0, x - 24, y - 48 - lift);
    }
    // Shots pass over the baptismal pool. Walking still uses its solid edge.
    private bool OverWater(int x, int y) => Shadow && floor == 6 && (x >> 4) is >= 16 and <= 22 && (y >> 4) is >= 11 and <= 15;
    private void MoveToken(Sprite s, Mote m, bool loot)
    {
        if (busy || m.Stage != Site) return;
        if (m.Age++ > m.Ttl) { s.Remove(); return; }
        if (!loot)
        {
            s.X = m.Ox - 8 + (int)MathF.Round(m.Dx * m.Age);
            s.Y = m.Oy - 14 + (int)MathF.Round(m.Dy * m.Age);
            if (m.Kind is > 0 and < 11 && (HitDevice(s.X + 8, s.Y + 14, m.Kind) || ArrowAtStone(s.X + 8, s.Y + 14, m.Kind))) { s.Remove(); return; }
            if (!FloorAt(s.X + 8, s.Y + 14) && !OverWater(s.X + 8, s.Y + 14)) { s.Remove(); return; }
        }
        int dx = Game.Link.X - s.X, dy = Game.Link.Y - s.Y;
        int dist = Range(dx, dy);
        if (loot)
        {
            if (dist < 35 && dist > 12) Move(s, Math.Sign(dx) * 2, Math.Sign(dy) * 2, 1);
            if (dist > 13) return;
            switch (m.Kind)
            {
                case 4: Found(book.Gear[m.Power]); s.Remove(); return;
                case 1:
                    Game.Link.Heal(m.Power >= 16 ? 16 : 8);
                    if (S(692))
                    {
                        int restored = Math.Clamp(128 - Game.Link.Magic, 0, 24);
                        Game.Link.Magic += restored;
                        if (restored > 0) FloatText(s, "+" + restored, Aqua);
                        Play("lueur", .24f);
                        Log($"Rose · mana {Game.Link.Magic} · +{restored} · frame {frame}");
                    }
                    break;
                case 2: Game.Link.Magic += 32; break;
                case 3: Set(5, V(5) + 1); break;
                default: Game.Link.Rupees += m.Power; break;
            }
            if (m.Kind == 0) FloatText(s, "+" + m.Power, Gold);
            else Pulse(s.X + 8, s.Y + 3, 10, m.Kind == 1 ? Coral : m.Kind == 2 ? Aqua : Gold);
            Play(m.Kind == 0 ? "coin" : "gem", .36f);
            s.Remove();
        }
        else if (m.Kind < 0)
        {
            if (dist > 12) return;
            if (Game.Link.Blinking == 0 && recovery == 0)
            {
                int facing = (int)Game.Link.Facing;
                if (Game.Items[Equipment.Shield].Level > 0 && !Game.Link.IsSwingingSword && (DirX[facing] * m.Dx + DirY[facing] * m.Dy) < -1)
                {
                    Play("parry");
                    if (S(691))
                    {
                        // Reverse the actual projectile in-place. An impossible item id
                        // keeps a deflected shot from substituting for a puzzle weapon.
                        m.Dx *= -1.5f; m.Dy *= -1.5f;
                        m.Ox = s.X + 8; m.Oy = s.Y + 14; m.Age = 0; m.Kind = 11;
                        m.Power += Power(1) + 2;
                        Pulse(m.Ox, m.Oy, 15, Aqua);
                        Log($"Shell · reflected · frame {frame}");
                        return;
                    }
                }
                else if (!StarGuard()) { Game.Link.Damage(Math.Max(2, m.Power - Game.Items[Equipment.Armor].Level - Power(1))); recovery = 48; }
            }
            s.Remove();
        }
        else foreach (var target in foes)
            {
                if (!target.IsAlive || Range(target.X - s.X, target.Y - s.Y) > (target == guardian ? 21 : 13)) continue;
                Wound(target, target.Data<Fighter>(), m.Power, m.Kind == 10);
                Play("hit");
                s.Remove();
                return;
            }
    }
    private void Combat()
    {
        if (busy) return;
        for (int i = effects.Count - 1; i >= 0; i--) if (--effects[i].Time <= 0) effects.RemoveAt(i);
        if (recovery > 0) recovery--;
        if (cooldown > 0) cooldown--;
        if (frame % Math.Max(6, (S(106) ? 16 : 25) - (S(11) ? 4 : 0) - (S(223) ? 4 : 0) - 2 * Power(2)) == 0 && Game.Link.Magic < 128) Game.Link.Magic++;
        if (guardian?.IsAlive == true && guardian.Data<Fighter>().Active && !music)
        {
            music = true;
            Game.Sound.PlayMusic((MusicTrack)21);
        }
        int magic = V(20);
        if (magic == 0) return;
        Set(20, 0);
        if (cooldown != 0 || magic is not (6 or 7 or 10)) return;
        int dir = frame - aimAt is >= 0 and <= 6 ? aimDir : (int)Game.Link.Facing;
        int cost = magic == 6 ? 0 : (magic == 7 ? 12 : 16) - V(22);
        if (magic == 6)
        {
            if (V(13) <= 0) { Alert(T("Plus de flèches", "Out of arrows")); return; }
            if (Shadow && S(222)) Set(28, (V(28) + 1) % 3);
            if (!Shadow || !S(222) || V(28) != 0) Set(13, V(13) - 1);
        }
        if (Game.Link.Magic < cost) { Alert(T("Mana insuffisant", "Not enough mana")); return; }
        Game.Link.Magic -= cost;
        cooldown = magic == 6 ? 18 - V(21) : 28;
        var vel = new Vector2(DirX[dir], DirY[dir]) * (magic == 6 ? 4 : 3);
        Fire(FeetX, FeetY, vel, magic, (magic == 6 ? 5 + V(21) + Power(3) : (magic == 7 ? 8 : 4) + V(22) + Power(4)));
        Log($"Cast {magic} · floor {floor} · dir {dir} · ammo {V(13)} · mana {Game.Link.Magic} · frame {frame}");
        Play(magic == 6 ? "blade" : "spell");
    }
    private bool EnemyHud(Paint g)
    {
        bool boss = false;
        Effects(g);
        foreach (var s in foes)
        {
            if (!s.IsAlive) continue;
            var f = s.Data<Fighter>();
            PaintPeal(g, f);
            if (!f.Active) continue;
            int x = s.X + 8, y = s.Y + 14;
            var v = Game.World.PointOn(g.P, x, y) / g.S;
            if (v.X < 0 || v.Y < 0 || v.X > g.W || v.Y > g.H) continue;
            float scale = g.P.GameScale / g.S;
            if (f.Elite && Range(FeetX - x, FeetY - y) < 139)
            {
                float left = g.W / 2 - 188;
                g.Box(left, g.H - 82, 376, 63);
                g.Head(InWard(f) ? Counterspell() : L(book.Foes[f.Kind]), g.W / 2, g.H - 77, Gold, 349, .93f, true);
                g.Gauge(left + 16, g.H - 45, 344, 14, Math.Max(0, f.Hp) / (float)f.Max, Coral);
                if (Abbey)
                {
                    for (int i = 0; i < 3; i++)
                    {
                        int size = i == BellStage ? 5 : 3;
                        var color = S(640 + i) ? Aqua : i == BellStage ? Gold : Bronze;
                        g.P.Circle(g.V(left + 23 + i * 13, g.H - 62), size * g.S, color);
                    }
                }
                boss = true;
            }
            else if (f.Hp < f.Max) g.Gauge(v.X - 28, v.Y - 33 * scale, 56, 8, f.Hp / (float)f.Max, Coral);
            if (InWard(f)) { RingShield(g, f, x, y); continue; }
            if (Buckler(f)) PaintBuckler(g, f, x, y);
            if (f.Stun > 0) g.Hint(T("Gel", "Ice"), v.X, v.Y - (f.Elite ? 60 : 43) * scale, Aqua, 70, true);
            Warn(g, f, x, y);
        }
        return boss;
    }
}
