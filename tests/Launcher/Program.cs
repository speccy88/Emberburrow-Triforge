using Triforge.Launcher.Model;
using System.Text.Json;

// Exercise only the installed launcher's model. Never select a different active profile,
// launch a window, touch a save slot, or ask GameData to build missing data.
LaunchArgs.Read(args);
const string slug = "emberburrow-quatre-lanternes";
var expected = Path.GetFullPath(args[0]);
if (Path.TrimEndingDirectorySeparator(GameInstall.DataFolder) != expected)
    throw new Exception("Unexpected launcher root: " + GameInstall.DataFolder);
var target = Path.Combine(expected, "Profiles", slug);
if (!File.Exists(Path.Combine(target, "profile.json"))) throw new Exception("Missing Valbois profile");
ProfileStore.Load();
var entry = ProfileStore.Find(slug) ?? throw new Exception("Profile not registered");
var data = GameData.Of(entry) ?? throw new Exception("No game data registered");
if (!data.Edited || data.Name != entry.Name || string.IsNullOrEmpty(data.Base) || data.Base == data.Sha1)
    throw new Exception("Incorrect project binding");
var file = Path.Combine(expected, "LauncherData", "roms", data.Sha1, "zelda3_assets.dat");
if (!File.Exists(file) || GameData.DataFor(entry) != file) throw new Exception("No local data");
var mod = entry.Mods.Single(x => x.Id == "Valbois");
if (mod.Api != "14.5" || mod.Off || mod.Icon == null) throw new Exception("Inactive Valbois");
var cover = Moments.Cover(entry) ?? throw new Exception("No launcher picture");
var clip = JsonSerializer.SerializeToElement(Moments.Read(cover));
int count = clip.GetProperty("frames").GetArrayLength();
if (count == 0) throw new Exception("No playable cover");
Console.WriteLine($"{entry.Name} · edited data OK · {data.Label} · {mod.Id} {mod.Version} · API {mod.Api} · {count} image(s) · launcher OK");
