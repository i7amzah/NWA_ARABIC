namespace NWA.SteamPackageProbe;

/// <summary>
/// Deliberately empty compile probe. Package restore and the IL2CPP MSBuild
/// integration are tested without guessing game namespaces or member names.
/// </summary>
internal static class ProbeMarker
{
    internal const string TargetGameLibsVersion = "2026.9.29";
    internal const string TargetSteamBuildId = "26576233";
}
