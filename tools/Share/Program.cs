using System.Text.Json;
using Triforge.RomData;

// Call the same writer, reader and installer as the GD editor / launcher.
// Everything authored is in the sidecar files. Both comparisons have the same
// unmodified, private input so a build cannot intentionally embed base assets.
if (args.Length is < 4 or > 5 || (args.Length == 5 && args[4] != "--install-only"))
    throw new ArgumentException("stage, package, rebuild directory, metadata, optional --install-only");
bool installOnly = args.Length == 5;
var stage = Path.GetFullPath(args[0]);
var package = Path.GetFullPath(args[1]);
var copy = Path.GetFullPath(args[2]);
if (Directory.Exists(copy) || (!installOnly && File.Exists(package)))
    throw new IOException("Use a new staging folder.");
var meta = JsonSerializer.Deserialize<SharedGame.Info>(File.ReadAllBytes(args[3]),
    new JsonSerializerOptions { PropertyNameCaseInsensitive = true })!;
if (meta.Rom?.Length != 40 || meta.Kind != "Empty" || meta.Builder < 1)
    throw new InvalidDataException("Missing base identification");
const string file = "zelda3_assets.dat", table = "zelda3_assets.tables";
var data = Path.Combine(stage, file);
var tables = Path.Combine(stage, table);
if (!installOnly)
    SharedGame.Make(package, meta, data, data, tables, tables, stage,
        ["zelda3_world.json", "zelda3_events.json", "zelda3_database.json", "zelda3_database", "zelda3_tilesets"]);
var check = SharedGame.Read(package);
if (check.Assets != 0 || check.Files < 1 || check.Rom != meta.Rom)
    throw new InvalidDataException("Unexpected base changes or missing files");
var installed = SharedGame.Install(package, data, tables, copy, file, table);
Console.WriteLine($"{installed.Name} · {installed.Files} files · {installed.OwnBytes} bytes · {installed.Assets} base changes");
