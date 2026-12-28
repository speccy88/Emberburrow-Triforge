namespace Emberburrow;

// Serialized by forge/story.py beside the editor database. All positions are tile coordinates.
internal class Pair
{
    public string Fr { get; set; }
    public string En { get; set; }
    public string Name { get; set; }
    public int Index { get; set; }
}
internal sealed class Line : Pair
{
    public string Fallback { get; set; }
    public int Speaker { get; set; }
    public bool Choice { get; set; }
}
internal sealed class Quest : Pair
{
    public string GoalFr { get; set; }
    public string GoalEn { get; set; }
    public string RewardFr { get; set; }
    public string RewardEn { get; set; }
    public int Target { get; set; }
    public int Found { get; set; }
    public int Flag { get; set; }
}
internal sealed class Item : Pair
{
    public int Id { get; set; }
    public string Icon { get; set; }
    public string Desc { get; set; }
    public string About { get; set; }
}
internal sealed class Mark : Pair
{
    public int X { get; set; }
    public int Y { get; set; }
    public string Kind { get; set; }
    public string Sprite { get; set; }
    public string Opened { get; set; }
    public int Flag { get; set; }
    public bool Solid { get; set; }
    public int EventId { get; set; }
}
internal sealed class Spawn
{
    public int X { get; set; }
    public int Y { get; set; }
    public int Foe { get; set; }
    public int Hp { get; set; }
    public int Variant { get; set; }
}
internal sealed class Area : Pair
{
    public string ZoneFr { get; set; }
    public string ZoneEn { get; set; }
    public int Zone { get; set; }
    public int Width { get; set; }
    public int Height { get; set; }
    public int Deck { get; set; }
    public int[] Ripples { get; set; } = [];
    public int[] Bridges { get; set; } = [];
    public int[][] Spans { get; set; } = [];
    public int Bend { get; set; }
    public int Brake { get; set; }
    public int Boss { get; set; }
    public string[] Grid { get; set; }
    public int[][] Lights { get; set; }
    public Mark[] Objects { get; set; }
    public Spawn[] Spawns { get; set; }
    public bool Free(int x, int y) => x >= 0 && y >= 0 && x < Width && y < Height && Grid[y][x] != '1';
}
internal sealed class Gear : Pair
{
    public int Kind { get; set; }
    public int Grade { get; set; }
    public string Origin { get; set; }
    public int Depth { get; set; }
    public bool Hidden { get; set; }
    public int Price { get; set; }
    public int Bonus { get; set; }
    public int Variable { get; set; }
    public int Icon => Kind == 1 && Grade < 3 ? 6 + Grade : Kind;
}
internal sealed class Echo : Pair
{
    public int Depth { get; set; }
    public int Kind { get; set; }
    public int X { get; set; }
    public int Y { get; set; }
}
internal sealed class Rite : Pair
{
    public int Depth { get; set; }
    public int EventId { get; set; }
    public int X { get; set; }
    public int Y { get; set; }
    public int Action { get; set; }
    public bool Shadow { get; set; }
    public string Sprite { get; set; }
    public int Requires { get; set; }
    public int Flag { get; set; }
}
internal sealed class Trial : Pair
{
    public string HintFr { get; set; }
    public string HintEn { get; set; }
}
internal sealed class Catalog
{
    public string[] Rail { get; set; }
    public Rite[] Rites { get; set; }
    public Trial[] Trials { get; set; }
    public Pair[] Souls { get; set; }
    public int Version { get; set; }
    public int Seed { get; set; }
    public Area[] Areas { get; set; }
    public Pair[] People { get; set; }
    public Pair[] Foes { get; set; }
    public Pair[] Notes { get; set; }
    public Pair[] Prizes { get; set; }
    public Item[] Items { get; set; }
    public Line[] Lines { get; set; }
    public Quest[] Tasks { get; set; }
    public Gear[] Gear { get; set; } = [];
    public Echo[] Echoes { get; set; } = [];
}
