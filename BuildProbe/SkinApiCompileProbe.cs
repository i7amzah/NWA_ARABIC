// Compile-only contract check against the package-generated IL2CPP interop references.
// This file is intentionally never invoked: it does not load the game or register cosmetics.
internal static class SkinApiCompileProbe
{
    internal static UnityEngine.Sprite? ReadIdleFrame(global::SkinViewData view) => view.IdleFrame;
    internal static void WriteIdleFrame(global::SkinViewData view, UnityEngine.Sprite? sprite) => view.IdleFrame = sprite;

    internal static UnityEngine.Sprite? ReadEjectFrame(global::SkinViewData view) => view.EjectFrame;
    internal static void WriteEjectFrame(global::SkinViewData view, UnityEngine.Sprite? sprite) => view.EjectFrame = sprite;

    internal static bool ReadMatchPlayerColor(global::SkinViewData view) => view.MatchPlayerColor;
    internal static void WriteMatchPlayerColor(global::SkinViewData view, bool value) => view.MatchPlayerColor = value;

    internal static UnityEngine.AnimationClip? ReadIdleAnim(global::SkinViewData view) => view.IdleAnim;
    internal static void WriteIdleAnim(global::SkinViewData view, UnityEngine.AnimationClip? clip) => view.IdleAnim = clip;

    internal static UnityEngine.AnimationClip? ReadRunAnim(global::SkinViewData view) => view.RunAnim;
    internal static void WriteRunAnim(global::SkinViewData view, UnityEngine.AnimationClip? clip) => view.RunAnim = clip;

    internal static UnityEngine.AddressableAssets.AssetReference? ReadViewDataRef(global::SkinData data) => data.ViewDataRef;
    internal static void WriteViewDataRef(global::SkinData data, UnityEngine.AddressableAssets.AssetReference? reference) => data.ViewDataRef = reference;

    internal static string? ReadStoreName(global::SkinData data) => data.StoreName;
    internal static void WriteStoreName(global::SkinData data, string? value) => data.StoreName = value;
}
