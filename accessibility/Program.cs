using System.Globalization;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.WindowsRuntime;
using System.Text;
using Windows.Globalization;
using Windows.Graphics.Imaging;
using Windows.Media.Ocr;

if (args.Length >= 2 && args[0] == "--language")
{
    Messages.Language = args[1];
    args = args[2..];
}
if (args.Length is < 2 or > 3 || args[0] is not ("--all" or "--focus"))
{
    Console.Error.WriteLine("Castaway.Ocr [--language ll] --all|--focus frame.ppm [result.txt]");
    return 2;
}

try
{
    var focusOnly = args[0] == "--focus";
    var frame = ReadFrame(args[1], checked((int)OcrEngine.MaxImageDimension));
    var menu = MenuReader.ReadKnownScreen(frame);
    var text = focusOnly ? menu?.Focus : menu?.Description;
    text ??= await RecognizeFrame(frame, focusOnly);
    if (args.Length == 3)
        File.WriteAllText(args[2], text, new UTF8Encoding(false));
    else
    {
        Console.OutputEncoding = Encoding.UTF8;
        Console.WriteLine(text);
    }
    return 0;
}
catch (Exception error) when (error is IOException or InvalidDataException or InvalidOperationException or ArgumentException or COMException)
{
    Console.Error.WriteLine(error.Message);
    return 1;
}

static async Task<string> RecognizeFrame(Frame frame, bool focusOnly)
{
    var occupationMenu = MenuReader.HasOccupationPanel(frame);
    var crewMenu = MenuReader.HasCrewPanel(frame);
    var tutorial = MenuReader.HasTutorialBanner(frame);
    var greenButton = !occupationMenu && !crewMenu && !tutorial && MenuReader.HasGreenButton(frame);
    if (focusOnly && !greenButton && !occupationMenu && !crewMenu && !tutorial)
        return "";
    var engine = OcrEngine.TryCreateFromLanguage(new Language(Messages.Language));
    if (engine is null)
        return focusOnly ? "" : Messages.Text("Zainstaluj język rozpoznawania tekstu w ustawieniach Windows.");
    var scale = frame.Width <= 800 && frame.Height <= 800 &&
        Math.Max(frame.Width, frame.Height) * 2 <= OcrEngine.MaxImageDimension ? 2 : 1;
    using var bitmap = MakeBitmap(frame, scale);
    var recognition = await engine.RecognizeAsync(bitmap);
    if (tutorial)
    {
        var instructions = MenuReader.ReadTutorial(frame, scale, recognition.Lines);
        if (instructions.Length > 0)
            return instructions;
    }
    var selected = "";
    if (occupationMenu)
        selected = MenuReader.ReadOccupation(frame, scale, recognition.Lines);
    else if (crewMenu)
        selected = MenuReader.ReadCrewAction(frame, scale, recognition.Lines);
    else if (greenButton)
        selected = MenuReader.ReadGreenButton(frame, scale, recognition.Lines);
    if (focusOnly)
        return selected;
    var lines = string.Join(Environment.NewLine,
        recognition.Lines.Select(line => line.Text.Trim()).Where(line => line.Length > 0));
    if (selected.Length > 0)
        return $"{selected}{Environment.NewLine}{lines}";
    return lines.Length > 0 ? lines : Messages.Text("Na ekranie nie znaleziono czytelnego tekstu.");
}

static string ReadHeaderLine(BinaryReader reader)
{
    var line = new StringBuilder();
    while (line.Length < 80)
    {
        var value = reader.ReadByte();
        if (value == '\n')
            return line.ToString().TrimEnd('\r');
        line.Append((char)value);
    }
    throw new InvalidDataException("Nagłówek klatki jest zbyt długi.");
}

static Frame ReadFrame(string path, int maxDimension)
{
    using var stream = File.OpenRead(path);
    using var reader = new BinaryReader(stream);
    if (ReadHeaderLine(reader) != "P6")
        throw new InvalidDataException("Oczekiwano obrazu PPM P6.");
    var size = ReadHeaderLine(reader).Split(' ', StringSplitOptions.RemoveEmptyEntries);
    if (size.Length != 2 ||
        !int.TryParse(size[0], NumberStyles.None, CultureInfo.InvariantCulture, out var width) ||
        !int.TryParse(size[1], NumberStyles.None, CultureInfo.InvariantCulture, out var height) ||
        width <= 0 || height <= 0 || width > maxDimension || height > maxDimension ||
        ReadHeaderLine(reader) != "255")
        throw new InvalidDataException("Nieprawidłowe wymiary albo głębia koloru klatki.");
    var expectedBytes = checked(3 * width * height);
    var pixels = reader.ReadBytes(expectedBytes);
    if (pixels.Length != expectedBytes || stream.Position != stream.Length)
        throw new InvalidDataException("Nieprawidłowa długość danych klatki.");
    return new Frame(width, height, pixels);
}

static SoftwareBitmap MakeBitmap(Frame frame, int scale)
{
    var width = frame.Width * scale;
    var height = frame.Height * scale;
    var pixels = new byte[checked(4 * width * height)];
    for (var y = 0; y < height; y++)
    {
        for (var x = 0; x < width; x++)
        {
            var source = 3 * (y / scale * frame.Width + x / scale);
            var dest = 4 * (y * width + x);
            pixels[dest] = frame.Rgb[source + 2];
            pixels[dest + 1] = frame.Rgb[source + 1];
            pixels[dest + 2] = frame.Rgb[source];
            pixels[dest + 3] = 255;
        }
    }
    return SoftwareBitmap.CreateCopyFromBuffer(
        pixels.AsBuffer(), BitmapPixelFormat.Bgra8, width, height, BitmapAlphaMode.Ignore);
}

record Frame(int Width, int Height, byte[] Rgb);
