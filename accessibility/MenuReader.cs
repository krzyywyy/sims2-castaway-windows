using Windows.Media.Ocr;

static class MenuReader
{
    const int ReferenceWidth = 640;
    const int ReferenceHeight = 511;
    static readonly string[] Languages =
    [
        "English", "Deutsch", "Français", "Italiano", "Español",
        "Nederlands", "Dansk", "Suomi", "Norsk", "Svenska",
        "Polski", "Português", "Ελληνικά",
    ];
    static readonly (Rect Area, string Label)[] MainMenuSigns =
    [
        (new(319, 299, 443, 311), "Kontynuacja gry"),
        (new(319, 402, 480, 413), "Nowa gra"),
        (new(154, 352, 247, 363), "Autorzy gry"),
    ];
    static readonly (Rect Area, string Label)[] CreateSimOptions =
    [
        (new(62, 158, 83, 244), "Płeć. Kobieta"),
        (new(155, 158, 176, 244), "Płeć. Mężczyzna"),
        (new(62, 312, 83, 388), "Wylosuj postać"),
        (new(71, 449, 101, 468), "Przejdź do edycji postaci"),
    ];

    public static MenuReading? ReadKnownScreen(Frame frame)
    {
        // The PAL game renders these screens into a fixed canvas. Coordinate
        // checks use that canvas and scale along with the rendered frame.
        if (Coverage(frame, new(149, 392, 171, 399), IsRed) > 0.8 &&
            Coverage(frame, new(147, 448, 159, 454), p => p.Blue > p.Red + 100) > 0.7)
        {
            var scores = Languages.Select((language, index) =>
            {
                var center = 46 + 34 * index;
                return (Label: language, Score: Coverage(frame, new(212, center - 10, 327, center + 11), IsGold));
            });
            var label = UniqueBest(scores, 0.035, 0.025);
            var focus = label ?? "";
            return new(focus, Messages.Format("Wybór języka. {0} Użyj <BUTTON_03>, aby zmienić język. <BUTTON_00> zatwierdza.", focus));
        }

        if (Coverage(frame, new(79, 184, 140, 196), IsRed) > 0.85)
        {
            var scores = MainMenuSigns.Select(sign => (
                sign.Label, Score: PixelValues(frame, sign.Area).Average(pixel => pixel.Green - pixel.Red)));
            var label = UniqueBest(scores, -12, 10);
            if (label is not null)
            {
                var focus = Messages.Format("Wybrano. {0}.", Messages.Text(label));
                return new(focus, Messages.Format("Menu główne. {0} Opcje to kontynuacja gry, nowa gra i autorzy.", focus));
            }
        }

        if (Coverage(frame, new(163, 309, 246, 321), IsRed) > 0.9 &&
            Coverage(frame, new(27, 280, 92, 330), p => p.Blue > p.Red + 35) > 0.8)
        {
            var title = Messages.Text("Ekran tytułowy. Escape otwiera menu główne.");
            return new(title, title);
        }

        if (Coverage(frame, new(65, 35, 227, 56), IsPanelWhite) > 0.65 &&
            Coverage(frame, new(72, 111, 216, 137), IsPanelWhite) > 0.8 &&
            CreateSimOptions.Take(3).All(option => Coverage(frame, option.Area, IsCharacterTile) > 0.8))
        {
            var scores = CreateSimOptions.Select(option => (option.Label, Score: Coverage(frame, option.Area, IsLime)));
            var label = UniqueBest(scores, 0.7, 0.5);
            if (label is not null)
            {
                var focus = Messages.Format("Wybrano. {0}.", Messages.Text(label));
                return new(focus, Messages.Format("Kreator Sima. {0} Użyj <BUTTON_03>, aby wybrać płeć, losowanie albo edycję postaci.", focus));
            }
        }
        return null;
    }

    public static bool HasGreenButton(Frame frame)
    {
        for (var y = 100; y < 485; y += 6)
        {
            var run = 0;
            for (var x = 40; x < 540; x += 2)
            {
                run = IsLime(At(frame, x, y)) ? run + 1 : 0;
                if (run >= 30)
                    return true;
            }
        }
        return false;
    }

    public static string ReadGreenButton(Frame frame, int scale, IReadOnlyList<OcrLine> lines)
    {
        var scores = lines.Select(line => (Label: line.Text.Trim(), Score: ButtonCoverage(frame, scale, line)));
        var label = UniqueBest(scores, 0.55, 0.18);
        return label is null ? "" : Messages.Format("Wybrano. {0}.", label);
    }

    public static bool HasOccupationPanel(Frame frame) =>
        Coverage(frame, new(75, 34, 296, 63), IsPanelWhite) > 0.7 &&
        Coverage(frame, new(45, 239, 292, 260), IsPanelWhite) > 0.8 &&
        Coverage(frame, new(51, 330, 246, 451), IsPanelWhite) > 0.55;

    public static string ReadOccupation(Frame frame, int scale, IReadOnlyList<OcrLine> lines)
    {
        // The game prints the label of the focused occupation under the grid of icons.
        var label = ReadLabel(frame, scale, lines, new(45, 238, 292, 262));
        return label.Any(char.IsLetter) ? Messages.Format("Zawód. {0}.", label) : "";
    }

    public static bool HasCrewPanel(Frame frame) =>
        Coverage(frame, new(260, 61, 378, 88), IsPanelWhite) > 0.65 &&
        Coverage(frame, new(228, 428, 453, 450), IsPanelWhite) > 0.65;

    public static string ReadCrewAction(Frame frame, int scale, IReadOnlyList<OcrLine> lines)
    {
        // The text between the icon row and the Done button follows the focus.
        var label = ReadLabel(frame, scale, lines, new(222, 422, 465, 453));
        return label.Length == 0 ? "" : Messages.Format("Załoga. Wybrano. {0}.", label);
    }

    public static bool HasTutorialBanner(Frame frame) =>
        Coverage(frame, new(133, 26, 527, 103), IsPanelWhite) > 0.75 &&
        Coverage(frame, new(25, 26, 77, 103), IsPanelWhite) < 0.15;

    public static string ReadTutorial(Frame frame, int scale, IReadOnlyList<OcrLine> lines)
    {
        var text = ReadLabel(frame, scale, lines, new(124, 15, 545, 123));
        if (text.Contains("kamer", StringComparison.OrdinalIgnoreCase) &&
            text.Contains("Rozejrzyj", StringComparison.OrdinalIgnoreCase))
            return Messages.Text("Wskazówka dla rozbitka. Użyj <BUTTON_04>, aby rozejrzeć się.");
        if (text.Contains("Zbieraj zapasy", StringComparison.OrdinalIgnoreCase))
            return Messages.Text("Zbieranie zapasów. <MOVE_KEYS> prowadzą Sima. Podejdź do obiektu. Użyj <BUTTON_03>, aby wybrać działanie. <BUTTON_00> potwierdza.");
        return text;
    }

    static string ReadLabel(Frame frame, int scale, IReadOnlyList<OcrLine> lines, Rect area)
    {
        var words = lines.SelectMany(line => line.Words).Where(word =>
        {
            var rect = word.BoundingRect;
            var x = (rect.Left + rect.Right) * ReferenceWidth / (2 * scale * frame.Width);
            var y = (rect.Top + rect.Bottom) * ReferenceHeight / (2 * scale * frame.Height);
            return x >= area.Left && x <= area.Right && y >= area.Top && y <= area.Bottom;
        });
        return string.Join(" ", words.Select(word => word.Text));
    }

    static string? UniqueBest(IEnumerable<(string Label, double Score)> scores, double minimum, double difference)
    {
        var best = scores.OrderByDescending(item => item.Score).Take(2).ToArray();
        if (best.Length == 0 || best[0].Score < minimum ||
            (best.Length > 1 && best[0].Score - best[1].Score < difference))
            return null;
        return best[0].Label;
    }

    static double ButtonCoverage(Frame frame, int scale, OcrLine line)
    {
        var pixels = 0;
        var lime = 0;
        foreach (var word in line.Words)
        {
            var rect = word.BoundingRect;
            var left = Math.Clamp((int)Math.Floor(rect.Left / scale) - 3, 0, frame.Width);
            var right = Math.Clamp((int)Math.Ceiling(rect.Right / scale) + 3, 0, frame.Width);
            var top = Math.Clamp((int)Math.Floor(rect.Top / scale) - 4, 0, frame.Height);
            var bottom = Math.Clamp((int)Math.Ceiling(rect.Bottom / scale) + 4, 0, frame.Height);
            for (var y = top; y < bottom; y++)
                for (var x = left; x < right; x++)
                {
                    pixels++;
                    if (IsLime(PixelAt(frame, x, y)))
                        lime++;
                }
        }
        return pixels == 0 ? 0 : (double)lime / pixels;
    }

    static Pixel At(Frame frame, int x, int y) =>
        PixelAt(frame, x * frame.Width / ReferenceWidth, y * frame.Height / ReferenceHeight);

    static Pixel PixelAt(Frame frame, int x, int y)
    {
        var offset = (y * frame.Width + x) * 3;
        return new(frame.Rgb[offset], frame.Rgb[offset + 1], frame.Rgb[offset + 2]);
    }

    static IEnumerable<Pixel> PixelValues(Frame frame, Rect area)
    {
        for (var y = area.Top; y < area.Bottom; y++)
            for (var x = area.Left; x < area.Right; x++)
                yield return At(frame, x, y);
    }

    static double Coverage(Frame frame, Rect area, Func<Pixel, bool> match) =>
        (double)PixelValues(frame, area).Count(match) / ((area.Right - area.Left) * (area.Bottom - area.Top));

    static bool IsRed(Pixel p) => p.Red > p.Green + 55 && p.Red > p.Blue + 50;
    static bool IsGold(Pixel p) => p.Red >= 155 && p.Green >= 95 && p.Red - p.Green >= 12 && p.Green - p.Blue >= 35;
    static bool IsLime(Pixel p) => p.Green >= 180 && p.Red >= 96 && p.Green - p.Red >= 25 && p.Green - p.Blue >= 65;
    static bool IsPanelWhite(Pixel p) => p.Red > 208 && p.Green > 218 && p.Blue > 218;
    static bool IsCharacterTile(Pixel p) =>
        (p.Red is >= 216 and <= 230 && p.Green is >= 216 and <= 230 && p.Blue is >= 195 and <= 208) || IsLime(p);

    readonly record struct Pixel(byte Red, byte Green, byte Blue);
    readonly record struct Rect(int Left, int Top, int Right, int Bottom);
}

record MenuReading(string Focus, string Description);
