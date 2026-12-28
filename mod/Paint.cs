namespace Emberburrow;

public sealed partial class Valbois
{
    private static readonly Color Ink = new(24, 21, 34), Slate = new(34, 38, 52), Dark = new(21, 16, 24);
    private static readonly Color Gold = new(255, 203, 105), Trim = new(208, 143, 66), Bronze = new(121, 74, 45);
    private static readonly Color Cream = new(255, 244, 212), Mist = new(200, 203, 198), Aqua = new(98, 224, 207);
    private static readonly Color Coral = new(255, 104, 88), Violet = new(206, 163, 253);
    private static readonly Color[] Tints = [Gold, Gold, Aqua, Violet, Coral];
    private readonly struct Paint
    {
        public readonly UiPainter P;
        public readonly float S, W, H;
        readonly string root;
        public Paint(UiPainter p, string folder)
        {
            P = p; S = p.S; W = p.Width / S; H = p.Height / S; root = folder;
        }
        public int U(float v) => (int)MathF.Round(v * S);
        public Rectangle R(float x, float y, float w, float h) => new(U(x), U(y), U(x + w) - U(x), U(y + h) - U(y));
        public Vector2 V(float x, float y) => new(U(x), U(y));
        public void Fill(float x, float y, float w, float h, Color color)
        {
            if (w > 0 && h > 0) P.Fill(R(x, y, w, h), color);
        }
        public void Edge(float x, float y, float w, float h, Color color, float thickness = 1) =>
            P.Frame(R(x, y, w, h), color, Math.Max(1, U(thickness)));
        // Clipped corners, an inset edge and one line catching light along the top.
        public void Box(float x, float y, float w, float h, bool accent = false)
        {
            Fill(x + 4, y + 4, w, h, Color.Black * .34f);
            Fill(x + 3, y, w - 6, h, Dark);
            Fill(x, y + 3, w, h - 6, Dark);
            Edge(x + 2, y + 2, w - 4, h - 4, accent ? Gold : Trim, 2);
            Fill(x + 4, y + 4, w - 8, h - 8, Ink);
            Fill(x + 5, y + 4, w - 10, 2, accent ? Trim : Bronze);
            Fill(x + 5, y + 6, w - 10, Math.Min(6, h - 14), Slate * .56f);
            Fill(x + 8, y + h - 6, w - 16, 1, Bronze);
            Fill(x + 6, y + 2, w - 12, 1, Gold);
            foreach (float xx in new[] { x + 4, x + w - 8 }) foreach (float yy in new[] { y + 4, y + h - 8 })
                {
                    Fill(xx, yy, 4, 4, Bronze); Fill(xx + 1, yy, 2, 2, Gold);
                }
        }
        public void Tile(float x, float y, float w, bool active)
        {
            Fill(x, y, w, w, active ? new Color(80, 54, 46) : Dark);
            Edge(x, y, w, w, active ? Gold : Bronze, active ? 2 : 1);
        }
        public void Pic(string name, float x, float y, float w, float h, float strength = 1, Rectangle? piece = null)
            => P.Photo(Path.Combine(root, name + ".png"), R(x, y, w, h), piece, strength);
        private static string Render(string s) => s.Replace('’', (char)39).Replace('“', '"').Replace('”', '"').Replace('–', '-').Replace('—', '-');
        public float WidthOf(string value, UiTextSize size = UiTextSize.Normal, float zoom = 1) => P.Measure(Render(value), size).X * zoom / S;
        public void Label(string value, float x, float y, Color col, UiTextSize size = UiTextSize.Normal, float zoom = 1, float max = 0, bool center = false)
        {
            if (string.IsNullOrEmpty(value)) return;
            value = Render(value);
            if (max > 0) zoom = Math.Min(zoom, max / Math.Max(1, WidthOf(value, size)));
            if (center) x -= WidthOf(value, size, zoom) / 2;
            P.Text(value, U(x), U(y + 1), Color.Black * .68f, size, zoom);
            P.Text(value, U(x), U(y), col, size, zoom);
        }
        public void Head(string value, float x, float y, Color color, float max = 0, float zoom = 1, bool center = false) =>
            Label(value, x, y, color, UiTextSize.Large, zoom, max, center);
        public void Hint(string value, float x, float y, Color color, float max = 0, bool center = false) =>
            Label(value, x, y, color, UiTextSize.Small, 1, max, center);
        public List<string> Lines(string value, float width, float zoom = 1) =>
            P.Wrap(Render(value), U(width) / zoom, UiTextSize.Normal);
        public float Leading(float zoom = 1) => P.LineHeight(UiTextSize.Normal) * zoom / S + 2;
        public void Body(string value, float x, float y, float w, Color color, float zoom = 1) =>
            Body(Lines(value, w, zoom), x, y, color, zoom);
        public void Body(List<string> lines, float x, float y, Color color, float zoom)
        {
            float advance = Leading(zoom);
            foreach (string line in lines)
            {
                Label(line, x, y, color, UiTextSize.Normal, zoom);
                y += advance;
            }
        }
        public void Key(string key, float x, float y, float width = 26)
        {
            Fill(x, y + 2, width, 24, Bronze);
            Fill(x, y, width, 23, Gold);
            Fill(x + 2, y + 1, width - 4, 20, new Color(61, 44, 44));
            Label(key, x + width / 2, y + 1, Cream, UiTextSize.Small, .95f, width - 5, true);
        }
        public void Gauge(float x, float y, float w, float h, float fill, Color color)
        {
            Fill(x, y, w, h, Dark);
            Edge(x, y, w, h, Bronze);
            float n = (w - 4) * Math.Clamp(fill, 0, 1);
            Fill(x + 2, y + 2, n, h - 4, color);
            Fill(x + 2, y + h - 4, n, 2, Ink * .43f);
            Fill(x + 2, y + 2, n, 1, Cream * .6f);
        }
        public void Heart(float x, float y, int hp, float size)
        {
            float r = size / 12;
            Color red = new(229, 56, 64), lip = new(141, 33, 52), empty = new(80, 63, 78);
            Fill(x + 2 * r, y, 3 * r, r, Bronze); Fill(x + 7 * r, y, 3 * r, r, Bronze);
            Fill(x + r, y + r, 4 * r, r, empty); Fill(x + 7 * r, y + r, 4 * r, r, empty);
            Fill(x, y + 2 * r, 12 * r, 4 * r, empty);
            for (int k = 1; k <= 5; k++) Fill(x + k * r, y + (5 + k) * r, (12 - 2 * k) * r, r, empty);
            if (hp <= 0) return;
            if (hp < 8) P.Clip(R(x, y, Math.Max(2, size * hp / 8), size));
            Fill(x + r, y + r, 4 * r, r, Coral); Fill(x + 7 * r, y + r, 4 * r, r, Coral);
            Fill(x, y + 2 * r, 12 * r, 4 * r, red);
            Fill(x + r, y + 2 * r, 2 * r, 2 * r, Cream);
            Fill(x + 3 * r, y + 2 * r, 2 * r, r, Coral);
            for (int k = 1; k <= 5; k++) Fill(x + k * r, y + (5 + k) * r, (12 - 2 * k) * r, r, k > 3 ? lip : red);
            if (hp < 8) P.Clip(null);
        }
    }
}
