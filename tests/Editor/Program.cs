// External readback test against the installed editor. Reflection is confined to the
// test hooks that the 1.0.6 layer suite uses internally. It never runs in the game.
using Avalonia;
using Avalonia.Headless;
using Avalonia.Threading;
using System.Diagnostics;
using System.Reflection;
using System.Text.Json;
using Triforge.Api;
using Triforge.Editor;
using Triforge.Editor.Engine;
using Triforge.Editor.Views;

static class ReadBack
{
    const BindingFlags Internal = BindingFlags.Instance | BindingFlags.NonPublic;
    static T Get<T>(MainWindow w, string prop) => (T)typeof(MainWindow).GetProperty(prop, Internal).GetValue(w);
    static void Check(bool ok, string what) { if (!ok) throw new Exception(what); }
    static void Pump(Task t)
    {
        var watch = Stopwatch.StartNew();
        while (!t.IsCompleted && watch.Elapsed.TotalSeconds < 60) { Dispatcher.UIThread.RunJobs(); Thread.Sleep(6); }
        Check(t.IsCompleted, "Editor timeout");
        Dispatcher.UIThread.RunJobs();
        t.GetAwaiter().GetResult();
    }
    static void Settle(MainWindow w)
    {
        for (int i = 0; i < 450 && (i < 6 || Get<bool>(w, "RoomBusy")); i++) Pump(Task.Delay(14));
        Check(!Get<bool>(w, "RoomBusy"), "Map still loading");
    }
    static IEnumerable<MapNode> Fields(IEnumerable<MapNode> nodes) =>
        nodes.SelectMany(n => n.Kind == MapKind.Field ? [n] : Fields(n.Children));

    static void Stroke(MainWindow w, bool keep)
    {
        var ui = typeof(MainWindow);
        int[,] tiles = Get<int[,]>(w, "OpenTiles");
        int from = tiles[23, 19], brush = tiles[1, 1];
        Check(from != brush, "No distinct test brush");
        ui.GetMethod("TestBrush", Internal, null, [typeof(int)], null).Invoke(w, [brush]);
        ui.GetMethod("TestPaintAt", Internal).Invoke(w, [new PixelPoint(19, 23), PaintTool.Pencil]);
        Settle(w);
        int At() => Get<int[,]>(w, "OpenTiles")[23, 19];
        Check(At() == brush, "Lower layer pencil");
        void Undo(bool back) { Pump((Task)ui.GetMethod("UndoStep", Internal).Invoke(w, [back])); Settle(w); }
        Undo(true); Check(At() == from, "Undo");
        Undo(false); Check(At() == brush, "Redo");
        Console.WriteLine("Valbois · native brush, undo and redo OK");
        if (!keep) { Undo(true); Check(At() == from, "Undo before round trip"); return; }
        Action<EventBook> edit = b =>
        {
            b.Events.First(e => e.Id == 9).Pages[0].Commands.First(c => c.Op == "text").T = "Le puits est ouvert. || The well is open.";
            b.Events.First(e => e.Id == 6).X = 31;
        };
        ui.GetMethod("TestBook", Internal).Invoke(w, [edit]);
        Check(w.Save(), "Save mutation");
        Console.WriteLine("Valbois · isolated changed tile (19,23), dialogue and event position saved");
    }
    [STAThread]
    static int Main(string[] args)
    {
        var path = Path.GetFullPath(args.Single());
        Check(File.Exists(Path.Combine(path, ".disposable")) && path.Contains("/.work/editor/"), "Only an isolated test copy can be opened");
        var data = Path.Combine(path, "base");
        string assets = Path.Combine(data, "zelda3_assets.dat");
        var maps = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(data, "zelda3_world.json"))).RootElement.GetProperty("Maps").EnumerateArray()
            .ToDictionary(m => m.GetProperty("Id").GetInt32());
        int count = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(data, "zelda3_events.json"))).RootElement.GetProperty("Events").GetArrayLength();
        typeof(MainWindow).GetField("SelfTesting", BindingFlags.Static | BindingFlags.NonPublic).SetValue(null, true);
        AppBuilder.Configure<App>().UseSkia().WithInterFont().UseHeadless(new AvaloniaHeadlessPlatformOptions { UseHeadlessDrawing = false }).SetupWithoutStarting();
        for (int pass = 1; pass <= 2; pass++)
        {
            var w = new MainWindow(new GameDataChoice("Emberburrow · Valbois", "", assets)) { Width = 1440, Height = 900 };
            w.Show();
            Pump(w.Ready);
            var nodes = Fields(w.Maps).OrderBy(t => t.Id).ToArray();
            var book = Get<EventBook>(w, "BookModel");
            Console.WriteLine($"Pass {pass} · {nodes.Length} fields · {book.Events.Count} events · {book.Common.Count} common");
            Check(nodes.Length == 60 && book.Events.Count == count && book.Common.Count == 10, "Tree or events mismatch");
            var task = GameSprites.Load(assets); Pump(task);
            var db = task.Result;
            Console.WriteLine($"Database · {db.Music.Count} tracks · {db.Sounds.Count} sound ids · {db.More.OwnItems.Count} items");
            Check(db.More.OwnItems.Count == 10 && db.Sounds.Count >= 126 && db.Music.Count >= 7, "Database mismatch");
            foreach (var node in nodes)
            {
                w.Select(node); Pump(w.Open(node)); Settle(w);
                w.SetLayer(EditLayer.Lower); Settle(w);
                var map = maps[node.Id];
                var lo = Get<int[,]>(w, "OpenTiles");
                var up = Get<int[,]>(w, "OpenUpper");
                var own = map.GetProperty("Own").GetBytesFromBase64();
                var upper = map.GetProperty("Upper").GetBytesFromBase64();
                int width = lo.GetLength(1), height = lo.GetLength(0);
                Check(width == map.GetProperty("Width").GetInt32() && height == map.GetProperty("Height").GetInt32(), "Shape mismatch");
                int overlays = 0;
                for (int y = 0; y < height; y++) for (int x = 0; x < width; x++)
                    {
                        int i = y * width + x;
                        Check(lo[y, x] == 0x10000 + BitConverter.ToUInt16(own, 2 * i) - 1, $"Lower {node.Id} at {x},{y}: {lo[y, x]}");
                        Check(up[y, x] == BitConverter.ToInt32(upper, 4 * i) - 1, $"Upper {node.Id} at {x},{y}: {up[y, x]}");
                        if (up[y, x] >= 0) overlays++;
                    }
                var scripts = book.Events.Count(e => e.Map == $"map:{node.Id:X}");
                Check(scripts > 0 && overlays > 0, "Missing scripts or upper layer");
                Console.WriteLine($"Map {node.Id:D2} · {node.Name} · {width}x{height} · {overlays} upper · {scripts} events OK");
                if (node.Id == 1 && pass == 1) Stroke(w, false);
                if (pass == 1) continue;
                typeof(MainWindow).GetMethod("TestMapPng", Internal).Invoke(w, [Path.Combine(path, $"lower-{node.Id}.png"), Path.Combine(path, $"upper-{node.Id}.png")]);
                if (node.Id is 1 or 5 or 8 or 13 or 17 or 18 or 21 or 25 or 31 or 34 or 35 or 42 or 43 or 50 or 51 or 52 or 53 or 57 or 59 or 60)
                {
                    w.SetLayer(EditLayer.Events); Settle(w);
                    for (int i = 0; i < 6; i++) { Dispatcher.UIThread.RunJobs(); AvaloniaHeadlessPlatform.ForceRenderTimerTick(); }
                    using var bitmap = w.CaptureRenderedFrame();
                    using var image = File.Create(Path.Combine(path, $"editor-{node.Id}.png"));
                    bitmap.Save(image, new Avalonia.Media.Imaging.PngBitmapEncoderOptions());
                }
            }
            if (pass == 1) { Check(w.Save(), "Editor save failed"); Console.WriteLine("Save on the disposable copy OK"); }
            if (pass == 2 && File.Exists(Path.Combine(path, ".mutation")))
            {
                w.Select(nodes[0]); Pump(w.Open(nodes[0])); Settle(w);
                w.SetLayer(EditLayer.Lower); Settle(w);
                Stroke(w, true);
            }
            w.Close();
        }
        Console.WriteLine("PASS · 60 maps compared before and after editor save");
        return 0;
    }
}
