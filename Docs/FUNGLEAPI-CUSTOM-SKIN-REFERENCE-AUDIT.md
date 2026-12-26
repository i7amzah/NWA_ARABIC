# FungleAPI Custom Skin Reference Audit

**Review date:** 2026-12-27  
**NWA target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Reviewed FungleAPI source:** `OBit508/FungleAPI` commit `95402669e0d7068b195b8e6c882bc39100d7289f`  
**Decision:** Keep the NWA skin runtime template blocked. The reviewed public source provides the registration contract, but the inspected repositories did not provide a complete, build-matched working skin implementation and asset example.

## 1. What the pinned FungleAPI source establishes

The inspected `Cosmetics/CustomSkin.cs` shows that:

- `CustomSkin` receives a `StringNames` value and an `Action<SkinViewData>` configuration callback.
- `Initialize()` creates a `SkinData` and a `SkinViewData`.
- It invokes the supplied configuration callback before registering the view data.
- It copies `SkinViewData.MatchPlayerColor` into `SkinData.PreviewCrewmateColor`.
- It calls `SetPreview(viewData.IdleFrame)`.
- It registers the view data using the generated product ID.

The inspected `Cosmetics/BaseCosmetic.cs` shows that the default preview path stores the supplied sprite in `PreviewViewData.PreviewSprite`; a custom preview callback replaces that default configuration.

The inspected `Assets/Late/LateSprite.cs` confirms that the sprite is loaded lazily from an embedded assembly resource using the supplied pixels-per-unit value. The source does not establish a universal texture size or pixels-per-unit value for NWA assets.

## 2. Reference-project search

The pinned FungleAPI repository tree contains the skin implementation source, but the inspected tree does not contain a complete sample mod demonstrating a configured `CustomSkin` with its source artwork and verified import settings.

FungleAPI's README credits CorsacCosmetics as the basis for its cosmetic system. The inspected CorsacCosmetics repository tree contains example hats, visors, and nameplates, but no example skin asset or skin registration sample suitable for copying into NWA.

This is a bounded repository inspection, not proof that no other community example exists. No unverified example has been adopted.

## 3. NWA implementation boundary

Do not infer or fill in any of the following from hat/visor examples:

- `SkinViewData` sprite/frame assignments beyond the source-confirmed `IdleFrame` preview path.
- `EjectFrame` animation artwork or frame layout.
- `MatchPlayerColor` choice.
- Texture dimensions, padding, pixels-per-unit, or animation layout.
- Multiplayer visibility or compatibility with Build ID `26576233`.

Keep `Examples/FungleAPI/NWACosmetics.cs.template` blocked by its existing compile-time `#error` until a complete skin reference matches the target build and its asset settings are independently verified.

## 4. Next evidence required

A suitable reference must include all of the following:

1. A working `CustomSkin` registration implementation for the same FungleAPI source/version selected for NWA.
2. The corresponding original skin artwork or a documented asset-generation source.
3. Explicit sprite/frame assignments and import settings, including pixels-per-unit.
4. A compile result against the target-build game references.
5. An in-game test on Build ID `26576233`; multiplayer visibility is a separate test.

Until these are available, the safe progress is source-contract validation and artwork preparation only. No runtime compatibility or game-ready status is claimed.

## 5. Sources

- [Pinned FungleAPI CustomSkin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomSkin.cs)
- [Pinned FungleAPI BaseCosmetic.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/BaseCosmetic.cs)
- [Pinned FungleAPI LateSprite.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateSprite.cs)
- [FungleAPI README and credits](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/README.md)
- [CorsacCosmetics examples tree](https://github.com/XtraCube/CorsacCosmetics/tree/master/Examples)
