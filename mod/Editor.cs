using System.Text.Json;
using System.Buffers.Binary;

namespace Emberburrow;

// Only augment data in the running game. The Editor remains the owner of maps,
// events, tile attributes, the database, and all of its files on disk.
public sealed partial class Valbois
{
    private readonly Dictionary<int, List<(int x, int y)>> vacated = new();
    private void FollowEvents()
    {
        var events = Game.Scripts.Book.Events;
        foreach (var a in book.Areas)
        {
            var current = new List<Mark>();
            foreach (var obj in a.Objects)
            {
                var ev = events.Find(e => e.Id == obj.EventId && e.Map == $"map:{a.Index + 1:X}");
                if (obj.Solid && (ev == null || obj.X != ev.X || obj.Y != ev.Y))
                {
                    if (!vacated.TryGetValue(a.Index, out var cells)) vacated.Add(a.Index, cells = new());
                    cells.Add((obj.X, obj.Y));
                }
                if (ev == null) continue;
                var rite = book.Rites.FirstOrDefault(r => r.EventId == obj.EventId);
                if (rite != null) { rite.X = ev.X; rite.Y = ev.Y; }
                obj.X = ev.X; obj.Y = ev.Y;
                current.Add(obj);
            }
            a.Objects = current.ToArray();
        }
    }
    private readonly HashSet<int> refreshed = new();
    private readonly Dictionary<int, (byte[] stencil, int[] types)> paint = new();
    private readonly Dictionary<int, string> atlasNames = new();
    private void ReadTilesets()
    {
        // BehaviorAt can be null on the first loaded frame of a world. Read the
        // editor's current own-layer indices too, including its custom collision.
        string path = Path.Combine(Game.Data.Folder, "zelda3_world.json");
        using var doc = JsonDocument.Parse(File.ReadAllBytes(path));
        var root = doc.RootElement;
        var sets = root.GetProperty("Tilesets").EnumerateArray().ToDictionary(
            t => t.GetProperty("Id").GetInt32(),
            t => t.GetProperty("Types").EnumerateArray().Select(x => x.GetInt32()).ToArray());
        var images = root.GetProperty("Tilesets").EnumerateArray().ToDictionary(
            t => t.GetProperty("Id").GetInt32(), t => t.GetProperty("Picture").GetString());
        foreach (var map in root.GetProperty("Maps").EnumerateArray())
            if (map.TryGetProperty("Own", out var own) && own.ValueKind == JsonValueKind.String &&
                sets.TryGetValue(map.GetProperty("Tileset").GetInt32(), out var tiles))
            {
                int index = map.GetProperty("Id").GetInt32() - 1;
                if (index < 0 || index >= book.Areas.Length) continue;
                paint[index] = (own.GetBytesFromBase64(), tiles);
                PreviewCollision(book.Areas[index], map.GetProperty("Width").GetInt32(), map.GetProperty("Height").GetInt32());
                atlasNames[index] = images[map.GetProperty("Tileset").GetInt32()];
            }
    }
    private static TileBehavior? Painted((byte[] stencil, int[] types) map, int n)
    {
        if (map.stencil == null || 2 * n + 1 >= map.stencil.Length) return null;
        int index = BinaryPrimitives.ReadUInt16LittleEndian(map.stencil.AsSpan(2 * n)) - 1;
        return index < 0 || index >= map.types.Length ? null : (TileBehavior)map.types[index];
    }
    private static char Passability(TileBehavior? tile, char old) => tile switch
    {
        null => old,
        TileBehavior.Solid or TileBehavior.DeepWater or TileBehavior.Pit => '1',
        TileBehavior.Spikes => 'D',
        TileBehavior.Ice => 'E',
        TileBehavior.ShallowWater => '9',
        _ => '0'
    };
    // The very first mirror landing on an edited map must also respect GD.
    // BehaviorAt can only read the current world. Inspect the twin's saved
    // own layer now, then defer to the live behavior when that map opens.
    private void PreviewCollision(Area a, int width, int height)
    {
        if (width != a.Width || height != a.Height) return;
        var own = paint[a.Index];
        vacated.TryGetValue(a.Index, out var stale);
        int diff = 0;
        for (int y = 0; y < height; y++)
        {
            var row = a.Grid[y].ToCharArray();
            for (int x = 0; x < width; x++)
            {
                var tile = Painted(own, y * width + x);
                if (stale != null)
                {
                    if (stale.Contains((x, y))) tile = TileBehavior.Floor;
                    if (a.Objects.Any(o => o.Solid && o.X == x && o.Y == y)) tile = TileBehavior.Solid;
                }
                char next = Passability(tile, row[x]);
                if (next != row[x]) diff++;
                row[x] = next;
            }
            a.Grid[y] = new string(row);
        }
        if (diff > 0) Log($"Editor collision · site {a.Index} · {diff} changes");
    }
    private void FollowPaint(ModWorld map)
    {
        if (!refreshed.Add(Site)) return;
        int width = map.PixelWidth(0) / 16, height = map.PixelHeight(0) / 16;
        if (width <= 0 || height <= 0) return;
        if (map.Name != area.Fr && !string.IsNullOrWhiteSpace(map.Name)) area.Fr = area.En = map.Name;
        if (vacated.TryGetValue(Site, out var stale))
        {
            foreach (var (x, y) in stale)
                if (!area.Objects.Any(o => o.Solid && o.X == x && o.Y == y))
                    Game.World.Tiles.SetOutdoors(map, x * 16, y * 16, 2, 2, TileBehavior.Floor);
            foreach (var obj in area.Objects.Where(o => o.Solid))
                Game.World.Tiles.SetOutdoors(map, obj.X * 16, obj.Y * 16, 2, 2, TileBehavior.Solid);
        }
        // BehaviorAt queries the editor tileset's current type, including hand painting.
        var grid = new string[height];
        int diff = 0, hits = 0, read = 0;
        paint.TryGetValue(Site, out var own);
        for (int y = 0; y < height; y++)
        {
            var row = new char[width];
            for (int x = 0; x < width; x++)
            {
                char old = x < area.Width && y < area.Height ? area.Grid[y][x] : '1';
                var tile = Game.World.Tiles.BehaviorAt(x * 16 + 8, y * 16 + 8);
                if (tile.HasValue) hits++;
                else if (Painted(own, y * width + x) is { } saved) { tile = saved; read++; }
                if (stale != null)
                {
                    if (stale.Contains((x, y))) tile = TileBehavior.Floor;
                    if (area.Objects.Any(o => o.Solid && o.X == x && o.Y == y)) tile = TileBehavior.Solid;
                }
                row[x] = Passability(tile, old);
                if (row[x] != old) diff++;
            }
            grid[y] = new string(row);
        }
        area.Width = width; area.Height = height; area.Grid = grid;
        if (Wild && !Abbey) for (int j = 0; j < 4; j++) openedDeck.Remove((Site, j));
        Log($"Grid {Site} · {width}x{height} · {hits} live cells · {read} project cells · {diff} changes");
    }

    // Replacing an event's fallback in GD should also replace its HD panel.
    // Optional bilingual editor text uses the delimiter " || ".
    private void FollowText(int key, string text)
    {
        var item = book.Lines[key];
        if (string.IsNullOrEmpty(item.Fallback) || string.IsNullOrWhiteSpace(text) || item.Fallback == text) return;
        var parts = text.Replace("[2]", " ").Replace("[3]", " ").Replace("[Scroll]", " ").Split(" || ", 2);
        item.Fr = parts[0].Trim();
        item.En = parts[^1].Trim();
        Log($"Editor text · line {key}");
    }
}
