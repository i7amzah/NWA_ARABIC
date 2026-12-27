// Compile-only API contract for Steam Build ID 26576233 and the pinned FungleAPI source snapshot.
// Never loaded by Among Us; compilation does not establish runtime or multiplayer compatibility.
using System;
using BepInEx;
using BepInEx.Unity.IL2CPP;
using FungleAPI.Api;
using FungleAPI.Assets.Late;
using FungleAPI.Cosmetics;
using FungleAPI.PluginLoading;
using FungleAPI.Translation;
using UnityEngine;

namespace NWAArabic.BuildProbe;

[BepInPlugin("i7amzah.nwa.source-contract", "NWA FungleAPI Source Contract", "0.0.0")]
[BepInDependency(FungleApiPlugin.ModId)]
public sealed class ContractPlugin : BasePlugin, IFungleBasePlugin
{
    public override void Load() { }
    public void FullyLoaded() { }
}

public sealed class ContractCosmetics : ModCosmetics
{
    // Source-level proof that this pinned API exposes a dedicated hat category.
    // No NWA asset is registered here and no runtime compatibility is implied.
    public override CustomHat[] Hats
    {
        get => Array.Empty<CustomHat>();
        protected set => base.Hats = value;
    }

    private static readonly Translator BlackEdition = new("NWA Black Edition");
    private static readonly Translator ReverseEdition = new("NWA Reverse Edition");
    private static readonly Translator ShadowEdition = new("NWA Shadow Edition");
    private static readonly Translator GrayEdition = new("NWA Gray Edition");

    public override CustomSkin[] Skins
    {
        get => new[]
        {
            new CustomSkin(BlackEdition, Configure),
            new CustomSkin(ReverseEdition, Configure),
            new CustomSkin(ShadowEdition, Configure),
            new CustomSkin(GrayEdition, Configure)
        };
        protected set => base.Skins = value;
    }

    private static LateSprite MakeLateSprite(string embeddedResourceName, float verifiedPixelsPerUnit)
    {
        if (verifiedPixelsPerUnit <= 0f)
            throw new ArgumentOutOfRangeException(nameof(verifiedPixelsPerUnit), "PPU must come from a verified reference asset.");
        return new LateSprite(embeddedResourceName, verifiedPixelsPerUnit);
    }

    private static Sprite ReadIdleFrame(SkinViewData view) => view.IdleFrame;
    private static void WriteIdleFrame(SkinViewData view, Sprite sprite) => view.IdleFrame = sprite;
    private static Sprite ReadEjectFrame(SkinViewData view) => view.EjectFrame;
    private static void WriteEjectFrame(SkinViewData view, Sprite sprite) => view.EjectFrame = sprite;
    private static bool ReadMatchPlayerColor(SkinViewData view) => view.MatchPlayerColor;
    private static void WriteMatchPlayerColor(SkinViewData view, bool value) => view.MatchPlayerColor = value;

    private static void Configure(SkinViewData view)
    {
        // Intentionally empty: target runtime values and image conventions
        // have not been approved or tested.
    }

    private static ModPlugin ReadRegisteredPlugin()
        => FunglePlugin<ContractPlugin>.Plugin;
}
