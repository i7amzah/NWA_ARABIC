#!/usr/bin/env python3
"""Static checks for the FungleAPI starter templates (not a C# compiler)."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "Examples/FungleAPI/NWAArabicPlugin.cs.template"
COSMETICS = ROOT / "Examples/FungleAPI/NWACosmetics.cs.template"
GUIDE = ROOT / "Examples/FungleAPI/README.md"

OUTFITS = (
    "BlackEdition",
    "ReverseEdition",
    "ShadowEdition",
    "GrayEdition",
)

def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)

def main() -> int:
    for path in (PLUGIN, COSMETICS, GUIDE):
        require(path.is_file(), f"Missing required template file: {path.relative_to(ROOT)}")

    plugin = PLUGIN.read_text(encoding="utf-8")
    cosmetics = COSMETICS.read_text(encoding="utf-8")
    guide = GUIDE.read_text(encoding="utf-8")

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

    for outfit in OUTFITS:
        require(f"{outfit}Sprite" in cosmetics,
                f"Missing sprite binding for {outfit}.")
        require(f"{outfit}Name" in cosmetics,
                f"Missing display name for {outfit}.")

    require("if (sprite == null)" in cosmetics,
            "Skin setup must guard against a sprite asset that has not loaded.")
    require(cosmetics.index("if (sprite == null)") < cosmetics.index("view.IdleFrame = sprite;"),
            "Null-sprite guard must run before assigning SkinViewData sprites.")

    for token in ("view.IdleFrame = sprite;", "view.EjectFrame = sprite;",
                  "view.MatchPlayerColor = false;"):
        require(token in cosmetics, f"Cosmetics template missing expected mapping: {token}")

    require("not a compiled plugin" in guide,
            "Template guide must clearly state that these files are not compiled.")
    require("Build 26576233 compatibility: unverified" in guide,
            "Template guide must preserve the target-build compatibility warning.")
    require("Arabic in-game integration: not implemented" in guide,
            "Template guide must preserve the Arabic integration warning.")

    print("FungleAPI template checks passed (static checks only; no C# compilation performed).")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
