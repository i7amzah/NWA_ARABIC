// Compile-only API contract for the target build's existing localization pipeline.
// This does not load the game, patch methods, alter language IDs, or claim RTL support.
// Keep this file in the Steam package probe so each target-package update compile-checks these signatures.
internal static class LocalizationApiCompileProbe
{
    internal static string ReadNamedString(
        global::TranslationController controller,
        global::StringNames key,
        Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<Il2CppSystem.Object> args)
        => controller.GetString(key, args);

    internal static string ReadStringWithDefault(
        global::TranslationController controller,
        global::StringNames key,
        string fallback,
        Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<Il2CppSystem.Object> args)
        => controller.GetStringWithDefault(key, fallback, args);

    internal static string ReadRawString(
        global::TranslationController controller,
        string table,
        string key,
        Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<Il2CppSystem.Object> args)
        => controller.GetString(table, key, args);

    internal static string ReadLanguageUnitString(
        global::LanguageUnit language,
        string key,
        Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<Il2CppSystem.Object> args)
        => language.GetString(key, args);

    internal static void RefreshTranslatedText(global::TextTranslatorTMP translatedText)
        => translatedText.ResetText();

    // Keep the IL2CPP collection type: it is not a System.Collections.Generic.IEnumerable.
    // This exact return signature is part of the compile-time compatibility check.
    internal static Il2CppSystem.Collections.Generic.List<global::ITranslatedText> ReadActiveTexts(
        global::TranslationController controller)
        => controller.ActiveTexts;
}
