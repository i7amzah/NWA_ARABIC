#!/usr/bin/env python3
"""Static checks for the FungleAPI starter templates (not a C# compiler)."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "Examples/FungleAPI/NWAArabicPlugin.cs.template"
COSMETICS = ROOT / "Examples/FungleAPI/NWACosmetics.cs.template"
HATS = ROOT / "Examples/FungleAPI/NWAHats.cs.template"
SOURCE_CONTRACT = ROOT / "Examples/FungleAPI/BuildProbe/FungleApiSourceContract.cs"
GUIDE = ROOT / "Examples/FungleAPI/README.md"
AUDIT = ROOT / "Docs/FUNGLEAPI-CUSTOM-SKIN-IMPLEMENTATION-AUDIT.md"
SKIN_PLAN = ROOT / "Docs/NWA-SKIN-ASSET-IMPLEMENTATION-PLAN.md"
FIELD_REVIEW = ROOT / "Docs/SKINVIEWDATA-FIELD-REVIEW.md"
REFERENCE_AUDIT = ROOT / "Docs/FUNGLEAPI-CUSTOM-SKIN-REFERENCE-AUDIT.md"
CONTRACT = ROOT / "Docs/FUNGLEAPI-CUSTOM-SKIN-CONTRACT.md"

OUTFITS = (
    "BlackEdition",
    "ReverseEdition",
    "ShadowEdition",
    "GrayEdition",
)

EXPECTED_RESOURCES = {
    "BlackEdition": "NWAArabic.Assets.Skins.black-edition.idle.png",
    "ReverseEdition": "NWAArabic.Assets.Skins.reverse-edition.idle.png",
    "ShadowEdition": "NWAArabic.Assets.Skins.shadow-edition.idle.png",
    "GrayEdition": "NWAArabic.Assets.Skins.gray-edition.idle.png",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    for path in (PLUGIN, COSMETICS, HATS, SOURCE_CONTRACT, GUIDE, AUDIT, SKIN_PLAN, FIELD_REVIEW, REFERENCE_AUDIT, CONTRACT):
        require(path.is_file(), f"Missing required template file: {path.relative_to(ROOT)}")

    plugin = PLUGIN.read_text(encoding="utf-8")
    cosmetics = COSMETICS.read_text(encoding="utf-8")
    hats = HATS.read_text(encoding="utf-8")
    source_contract = SOURCE_CONTRACT.read_text(encoding="utf-8")
    guide = GUIDE.read_text(encoding="utf-8")
    audit = AUDIT.read_text(encoding="utf-8")
    skin_plan = SKIN_PLAN.read_text(encoding="utf-8")
    field_review = FIELD_REVIEW.read_text(encoding="utf-8")
    reference_audit = REFERENCE_AUDIT.read_text(encoding="utf-8")
    contract = CONTRACT.read_text(encoding="utf-8")

    for token in (
        "[BepInPlugin(",
        "[BepInDependency(FungleApiPlugin.ModId)]",
        "BasePlugin, IFungleBasePlugin",
        "void FullyLoaded()",
    ):
        require(token in plugin, f"Plugin template missing expected token: {token}")

    require(cosmetics.startswith("#error NWA cosmetics template is intentionally blocked"),
            "Unverified cosmetics template must remain compile-blocked.")
    require("class NWACosmetics : ModCosmetics" in cosmetics,
            "Cosmetics template must derive from ModCosmetics.")
    require(cosmetics.count("new CustomSkin(") == 4,
            "Cosmetics template must register exactly four NWA outfits.")
    require(cosmetics.count("new LateSprite(") == 4,
            "Cosmetics template must declare exactly four skin image resources.")
    require("PixelsPerUnitToConfirm = 0f" in cosmetics,
            "Unverified PPU must remain an explicit zero sentinel in the non-build template.")
    require("PixelsPerUnitToConfirm = 100f" not in cosmetics,
            "Do not reintroduce an unverified PPU value.")

    resource_names = []
    for outfit in OUTFITS:
        require(f"{outfit}Sprite" in cosmetics,
                f"Missing sprite binding for {outfit}.")
        require(f"{outfit}Name" in cosmetics,
                f"Missing display name for {outfit}.")
        resource_name = EXPECTED_RESOURCES[outfit]
        require(f'new LateSprite("{resource_name}", PixelsPerUnitToConfirm)' in cosmetics,
                f"{outfit} must use its exact documented embedded-resource name.")
        resource_names.append(resource_name)

    require(len(resource_names) == len(set(resource_names)),
            "Embedded skin resource names must be unique.")

    require("private CustomSkin[] RegisteredSkins" in cosmetics,
            "CustomSkin instances must be cached in one stable instance-owned registration array.")
    require("get => RegisteredSkins;" in cosmetics,
            "Skins getter must return the same cached array on every read.")
    require("protected set => RegisteredSkins = value;" in cosmetics,
            "Skins setter must update the same array returned by the getter.")
    require("get => new[]" not in cosmetics,
            "Skins getter must not allocate a fresh array on each access.")

    require("private static void ConfigureSkin(SkinViewData view, LateSprite source)" in cosmetics,
            "Cosmetics template must retain the configuration callback seam.")
    require("Intentionally left unconfigured" in cosmetics,
            "SkinViewData callback must remain explicitly unconfigured until target-build evidence exists.")

    for token in ("view.IdleFrame =", "view.EjectFrame =", "view.MatchPlayerColor ="):
        require(token not in cosmetics,
                f"Do not assign unverified SkinViewData field: {token}")
    require("Animation" not in cosmetics or "animation" not in cosmetics,
            "Do not add unverified animation configuration to the blocked template.")

    for token in ("IsImpostor", "RoleType", "RoleId", "Impostor", "Crewmate"):
        require(token not in cosmetics,
                f"Role-neutral outfit template must not branch on or expose role-specific code: {token}")

    require(hats.startswith("#error NWA hat template is intentionally blocked"),
            "Unverified NWA hat template must remain compile-blocked.")
    require("class NWAHats : ModCosmetics" in hats,
            "Dedicated hat template must derive from ModCosmetics.")
    require(hats.count("new CustomHat(") == 2,
            "The two approved cap templates must register exactly two hats.")
    require(hats.count("new LateSprite(") == 16,
            "The two-cap template must declare separate resources for all eight directional/state images per cap.")
    require("PixelsPerUnitToConfirm = 0f" in hats,
            "Unverified hat PPU must remain a zero sentinel.")
    require("private CustomHat[] RegisteredHats" in hats and "get => RegisteredHats;" in hats,
            "Hat registration must return one stable cached array.")
    require("protected set => RegisteredHats = value;" in hats,
            "Hat setter must update the same cached array.")
    for member in ("MainImage", "BackImage", "LeftMainImage", "LeftBackImage",
                   "ClimbImage", "FloorImage", "LeftClimbImage", "LeftFloorImage"):
        require(f"view.{member} = RequireSprite" in hats,
                f"Hat template must assign and validate {member}.")
    require("if (sprite == null)" in hats and "NWA hat sprite failed to load" in hats,
            "Hat template must fail explicitly when a lazy sprite is missing.")
    require("BlocksVisors = false" in hats and "view.MatchPlayerColor = false" in hats,
            "Hat must preserve the standard visor and avoid player-color tinting.")
    require("BlackStreetwearCapName" in hats and "ConfigureBlackStreetwearCap" in hats,
            "Both approved cap designs must have separate named registrations and configuration callbacks.")
    for token in ("black-streetwear-cap.main.png", "black-streetwear-cap.back.png",
                  "black-streetwear-cap.left-main.png", "black-streetwear-cap.left-back.png",
                  "black-streetwear-cap.climb.png", "black-streetwear-cap.floor.png",
                  "black-streetwear-cap.left-climb.png", "black-streetwear-cap.left-floor.png"):
        require(token in hats, f"Black streetwear cap is missing a dedicated sprite resource: {token}")
    for token in ("IsImpostor", "RoleType", "RoleId", "Impostor", "Crewmate"):
        require(token not in hats,
                f"Hat template must remain role-neutral: {token}")
    require("private CustomSkin[] RegisteredSkins" in source_contract and
            "get => RegisteredSkins;" in source_contract,
            "Compile contract must model stable cached skin registrations.")
    require("get => new[]" not in source_contract,
            "Compile contract must not allocate new cosmetic arrays on every property read.")
    require("new CustomHat(ContractHatName, ConfigureHat)" in source_contract,
            "Pinned source compile probe must exercise the CustomHat constructor.")
    for token in ("view.MainImage =", "view.BackImage =", "view.LeftMainImage =",
                  "view.LeftBackImage =", "view.ClimbImage =", "view.FloorImage =",
                  "view.LeftClimbImage =", "view.LeftFloorImage =", "view.MatchPlayerColor ="):
        require(token in source_contract,
                f"Pinned source compile probe missing HatViewData member: {token}")
    require("CustomHat[] Hats" in source_contract and "BlocksVisors = false" in source_contract,
            "Pinned source compile probe must exercise the Hats category and hat flags.")
    require("not a compiled plugin" in guide,
            "Template guide must clearly state that these files are not compiled.")
    require("NWAHats.cs.template" in guide and "PPU is still a zero sentinel" in guide,
            "Template guide must document the blocked NWA hat scaffold.")
    require("Build 26576233 compatibility: unverified" in guide,
            "Template guide must preserve the target-build compatibility warning.")
    require("Deferred sprite queue timing" in guide,
            "Template guide must document when the LateAsset queue is consumed.")
    require("clears the queue" in guide and "returns null" in guide,
            "Template guide must preserve queue-clear and nullable LateSprite behavior.")
    require("source.Asset can be null" in cosmetics,
            "Cosmetics callback must preserve the nullable LateSprite warning.")
    require("ExileControllerPatch.cs" in audit and "EjectFrame" in audit,
            "FungleAPI audit must document the source-consumed ejection frame.")
    require("EjectFrame" in skin_plan and "ejection-animation branch" in skin_plan,
            "Skin implementation plan must account for the ejection-frame path.")
    require("EjectFrame" in field_review and "exile-controller patch" in field_review,
            "SkinViewData field review must distinguish ejection-frame consumption from target approval.")
    require("Independent source corroboration (not target-build evidence)" in field_review,
            "Field review must label external EjectFrame examples as corroboration only.")
    require("SuperNewRoles" in field_review and "ExtremeRoles" in field_review,
            "Field review must retain both independent EjectFrame source references.")
    require("do not establish the target declaration" in field_review,
            "External examples must not be presented as target-build API evidence.")
    require("Keep the NWA skin runtime template blocked" in reference_audit,
            "Reference audit must preserve the blocked runtime-template decision.")
    require("Build ID `26576233`" in reference_audit,
            "Reference audit must identify the exact target build.")
    require("No runtime compatibility or game-ready status is claimed" in reference_audit,
            "Reference audit must not overstate runtime readiness.")
    require("TheBetterRoles" in reference_audit,
            "Reference audit must retain the external custom-skin comparison source.")
    require("not a drop-in implementation" in reference_audit,
            "External custom-skin implementation must not be presented as directly reusable.")
    require("not NWA asset specifications" in reference_audit,
            "External sprite settings must not be treated as NWA asset specifications.")
    require("does not demonstrate that it uses the pinned FungleAPI" in reference_audit,
            "External registration code must remain clearly separated from the pinned FungleAPI contract.")
    require("Pinned FungleAPI registration lifecycle traced end to end" in reference_audit,
            "Reference audit must preserve the pinned FungleAPI registration lifecycle trace.")
    for token in (
        "UseAutoRegistration",
        "RegisterCosmetics(type, plugin)",
        "modCosmetics.Initialize()",
        "before it reads and collects the `Skins` array",
        "CustomSkin.Initialize()",
        "FirstSceneLoadEvent",
        "FullyLoaded()",
    ):
        require(token in reference_audit,
                f"Reference audit missing pinned FungleAPI lifecycle evidence: {token}")
    require("Pinned repository tree checked for an upstream working example" in reference_audit,
            "Reference audit must preserve the pinned upstream tree/sample search result.")
    require("truncated: false" in reference_audit,
            "Reference audit must state that the upstream tree listing was complete.")
    require("there is no separate example/sample project" in reference_audit,
            "Reference audit must preserve the bounded upstream no-sample finding.")
    for token in (
        "Additional FungleAPI ecosystem examples checked",
        "TheOldUs",
        "CustomColor",
        "FungleAPI-Example",
        "neither is a configured `CustomSkin` example",
        "truncated: false",
    ):
        require(token in reference_audit,
                f"Reference audit missing bounded ecosystem-example evidence: {token}")
    require("Arabic in-game integration: not implemented" in guide,
            "Template guide must preserve the Arabic integration warning.")

    require("Callback and preview behavior" in contract,
            "Custom skin contract must document the separate skin and preview callbacks.")
    for token in (
        "Action<SkinViewData>",
        "Action<PreviewViewData>",
        "SetPreview(viewData.IdleFrame)",
        "PreviewSprite",
        "Compile-probe field coverage",
        "SkinViewData.IdleAnim",
        "SkinViewData.RunAnim",
        "not establish that the package is byte-for-byte the official target Steam depot",
    ):
        require(token in contract,
                f"Custom skin contract missing callback/compile-probe evidence: {token}")

    print("FungleAPI template checks passed (static checks only; no C# compilation performed).")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
