using System.Globalization;
using System.Text.Json;

static class Messages
{
    static readonly Lazy<Dictionary<string, Dictionary<string, string>>> Catalog = new(() =>
    {
        using var stream = typeof(Messages).Assembly.GetManifestResourceStream("Castaway.Messages.json")!;
        return JsonSerializer.Deserialize<Dictionary<string, Dictionary<string, string>>>(stream)!;
    });

    public static string Language { get; set; } = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;

    public static string Text(string source)
    {
        if (Language == "pl" || !Catalog.Value.TryGetValue(source, out var translations))
            return source;
        return translations.GetValueOrDefault(Language) ?? translations["en"];
    }

    public static string Format(string source, params object[] args) =>
        string.Format(CultureInfo.InvariantCulture, Text(source), args);
}
