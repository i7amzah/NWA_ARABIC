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
    private static readonly Translator ContractHatName = new("NWA API Contract Hat");

    // Cached array mirrors the stable registration pattern required by Add(),
    // which reads each category property for the null check and both list adds.
    private CustomHat[] RegisteredHats =
    {
        new CustomHat(ContractHatName, ConfigureHat)
        {
            BlocksVisors = false,
            NoBounce = false,
            InFront = true
        }
    };

    // Source-level proof of the dedicated hat category and CustomHat constructor.
    // No NWA asset is registered here and no runtime compatibility is implied.
    public override CustomHat[] Hats
    {
        get => RegisteredHats;
        protected set => RegisteredHats = value;
    }

    private static void ConfigureHat(HatViewData view)
    {
        // Compile-only assignments. This callback is never invoked by the probe.
        view.MainImage = null!;
        view.BackImage = null!;
        view.LeftMainImage = null!;
        view.LeftBackImage = null!;
        view.ClimbImage = null!;
        view.FloorImage = null!;
        view.LeftClimbImage = null!;
        view.LeftFloorImage = null!;
        view.MatchPlayerColor = false;
    }

    // Generic compile-contract placeholders only; these are not approved NWA outfits.
    private static readonly Translator ContractSkinOne = new("NWA API Contract Skin One");
    private static readonly Translator ContractSkinTwo = new("NWA API Contract Skin Two");
    private static readonly Translator ContractSkinThree = new("NWA API Contract Skin Three");
    private static readonly Translator ContractSkinFour = new("NWA API Contract Skin Four");

    private CustomSkin[] RegisteredSkins =
    {
        new CustomSkin(ContractSkinOne, Configure),
        new CustomSkin(ContractSkinTwo, Configure),
        new CustomSkin(ContractSkinThree, Configure),
        new CustomSkin(ContractSkinFour, Configure)
    };

    public override CustomSkin[] Skins
    {
        get => RegisteredSkins;
        protected set => RegisteredSkins = value;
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
