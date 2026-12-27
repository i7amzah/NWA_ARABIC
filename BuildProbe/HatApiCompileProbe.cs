// Compile-only contract check against the restored Steam GameLibs interop references.
// This file is intentionally never invoked: it does not load the game or register cosmetics.
internal static class HatApiCompileProbe
{
    internal static UnityEngine.Sprite? ReadMainImage(global::HatViewData view) => view.MainImage;
    internal static void WriteMainImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.MainImage = sprite;

    internal static UnityEngine.Sprite? ReadBackImage(global::HatViewData view) => view.BackImage;
    internal static void WriteBackImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.BackImage = sprite;

    internal static UnityEngine.Sprite? ReadLeftMainImage(global::HatViewData view) => view.LeftMainImage;
    internal static void WriteLeftMainImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.LeftMainImage = sprite;

    internal static UnityEngine.Sprite? ReadLeftBackImage(global::HatViewData view) => view.LeftBackImage;
    internal static void WriteLeftBackImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.LeftBackImage = sprite;

    internal static UnityEngine.Sprite? ReadClimbImage(global::HatViewData view) => view.ClimbImage;
    internal static void WriteClimbImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.ClimbImage = sprite;

    internal static UnityEngine.Sprite? ReadFloorImage(global::HatViewData view) => view.FloorImage;
    internal static void WriteFloorImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.FloorImage = sprite;

    internal static UnityEngine.Sprite? ReadLeftClimbImage(global::HatViewData view) => view.LeftClimbImage;
    internal static void WriteLeftClimbImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.LeftClimbImage = sprite;

    internal static UnityEngine.Sprite? ReadLeftFloorImage(global::HatViewData view) => view.LeftFloorImage;
    internal static void WriteLeftFloorImage(global::HatViewData view, UnityEngine.Sprite? sprite) => view.LeftFloorImage = sprite;

    internal static bool ReadMatchPlayerColor(global::HatViewData view) => view.MatchPlayerColor;
    internal static void WriteMatchPlayerColor(global::HatViewData view, bool value) => view.MatchPlayerColor = value;

    internal static UnityEngine.AddressableAssets.AssetReference? ReadViewDataRef(global::HatData data) => data.ViewDataRef;
    internal static void WriteViewDataRef(global::HatData data, UnityEngine.AddressableAssets.AssetReference? reference) => data.ViewDataRef = reference;

    internal static bool ReadInFront(global::HatData data) => data.InFront;
    internal static void WriteInFront(global::HatData data, bool value) => data.InFront = value;

    internal static bool ReadNoBounce(global::HatData data) => data.NoBounce;
    internal static void WriteNoBounce(global::HatData data, bool value) => data.NoBounce = value;

    internal static bool ReadBlocksVisors(global::HatData data) => data.BlocksVisors;
    internal static void WriteBlocksVisors(global::HatData data, bool value) => data.BlocksVisors = value;

    internal static string? ReadStoreName(global::HatData data) => data.StoreName;
    internal static void WriteStoreName(global::HatData data, string? value) => data.StoreName = value;
}
