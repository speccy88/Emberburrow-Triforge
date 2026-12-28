// Test build only. Measure the shipped fonts on the active graphics device.
namespace Emberburrow;
public sealed partial class Valbois
{
    private void CheckReading(Paint g)
    {
        bool wasEnglish = english;
        float shell = Math.Min(994, g.W - 36);
        float inner = shell - 56;
        foreach (bool en in new[] { false, true })
        {
            english = en;
            int count = 0, bad = 0;
            float smallest = 1;
            void Read(string kind, string text, float width, float height, float zoom)
            {
                var lines = g.Lines(text, width, zoom);
                count++;
                smallest = Math.Min(zoom, smallest);
                if (lines.Count > 0 && lines.Count * g.Leading(zoom) <= height &&
                    lines.All(line => g.WidthOf(line, zoom: zoom) <= width + 1)) return;
                Log($"Overflow {kind} · {text[..Math.Min(23, text.Length)]} · {lines.Count} rows · {lines.Count * g.Leading(zoom)}/{height}");
                bad++;
            }
            foreach (var rite in book.Trials)
            {
                Read("trial", T(rite.HintFr, rite.HintEn), inner * .62f - 28, 135, .98f);
                foreach (bool night in new[] { false, true })
                    Read("atlas", Access(rite.Index, night), shell * .45f - 27, 109, .92f);
            }
            foreach (var note in book.Notes)
                Read("page", L(note), inner * .612f - 42, 129, 1);
            foreach (var soul in book.Souls)
                Read("soul", soul.Name + "   ·   " + L(soul), inner * .62f - 28, 88, .96f);
            foreach (var task in book.Tasks)
                Read("goal", T(task.GoalFr, task.GoalEn) + (task.Flag == 12 ? T("   3 / 4 raccords.", "   3 / 4 fittings.") : ""), inner * .572f - 20, 130, .98f);
            for (int n = 0; n < 4; n++)
                Read("charm", Gift(n), inner * .62f - 28, 83, .96f);
            Log($"Reading {(en ? "EN" : "FR")} · {count} passages · min scale {smallest} · clipped {bad}");
        }
        english = wasEnglish;
    }
}
