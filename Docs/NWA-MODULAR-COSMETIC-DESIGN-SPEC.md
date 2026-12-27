# NWA Modular Cosmetic Design Specification

**Approved design direction:** 2026-12-27  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Original reference:** `Artwork/WhatsApp Image 2026-12-27 at 3.54.22 AM.jpeg`  
**Additional approved references:** four images under `Artwork/` listed below.  
**Status:** Five user-approved reference images catalogued; visual asset-by-asset verification remains pending. Modular artwork and independent in-game accessory slots are not yet implemented or API-verified.

## User decision

Every clothing/accessory piece must be independently selectable and removable. Do not combine the pieces into one forced full-body outfit.

## Approved reference inventory

1. **Original gray jersey reference** — `WhatsApp Image 2026-12-27 at 3.54.22 AM.jpeg`.
2. **Black NWA streetwear reference (wide presentation)** — `صورة ChatGPT 27 ديسمبر 2026، 03_57_31 ص.png`.
3. **Black NWA streetwear reference (labelled component sheet)** — `صورة ChatGPT 27 ديسمبر 2026، 03_57_50 ص.png`.
4. **Light-gray hoodie reference** — `صورة ChatGPT 27 ديسمبر 2026، 03_58_13 ص.png`.
5. **Black hoodie reference** — `صورة ChatGPT 27 ديسمبر 2026، 03_58_31 ص.png`.

Keep all five uploaded references unchanged. References 2 and 3 depict the same black streetwear direction; reference 3 is the clearer labelled component guide. References 4 and 5 are hoodie color variants, not permission to invent additional styles.

## Independent component breakdown

### A. Original gray jersey set

1. **NWA Cap** — black baseball cap with NWA wordmark and crown emblem.
2. **NWA Face Covering** — black/gray face covering or scarf.
3. **NWA Jersey** — gray short-sleeved jersey with NWA/crown mark and diagonal side stripes.
4. **NWA Trousers** — black/charcoal pants with gray diagonal striping and cargo-style detail.
5. **NWA Backpack** — gray/black backpack.

### B. Black NWA streetwear set (references 2–3)

1. **NWA Cap** — black baseball cap with NWA wordmark and crown emblem.
2. **NWA Face Covering** — black face covering/scarf.
3. **NWA T-shirt** — black short-sleeved NWA shirt with crown mark and light diagonal/side accents.
4. **NWA Cargo Trousers** — black trousers with light stripe panels and pocket detail.
5. **NWA Backpack** — black backpack with restrained gray edging.

### C. Light-gray hoodie set (reference 4)

1. **NWA Hoodie** — light-gray hooded sweatshirt with attached hood, front NWA/crown mark, drawstrings, pocket, and dark panel/stripe details. The hood remains part of the garment.
2. **NWA Trousers** — light-gray/charcoal trousers with dark panel lines, pockets, and belt/strap details.
3. **NWA Backpack** — light-gray backpack with dark trim and crown mark.

### D. Black hoodie set (reference 5)

1. **NWA Hoodie** — black hooded sweatshirt with attached hood, NWA/crown mark, drawstrings, pocket, and gray stripe/panel details. The hood remains part of the garment.
2. **NWA Trousers** — black trousers with gray panel stripes and pocket details.
3. **NWA Backpack** — black backpack with gray trim and crown mark.

## Shared rules and visual invariants

- Palette stays within black, charcoal, gray, and white. No gold.
- Preserve the standard Among Us visor appearance; it is not an NWA accessory.
- Do not add unpictured accessories, logos, patterns, or colorways.
- Each component must have its own selectable identity and be independently removable wherever the target framework supports the relevant slot.
- A hood shown as part of a hoodie must not be split into a separate selectable item unless the game/API has a valid headwear slot and the visual can be separated without clipping or overlap.
- No piece, combination, name, icon, or visual effect may reveal or imply a player's role. Every item must look and behave the same for Crewmates and Impostors.
- Do not substitute the previously rejected Black Edition, Reverse Edition, Shadow Edition, or Gray Edition concepts.
- Preserve the five uploaded reference files byte-for-byte.

## Implementation boundary

The pinned FungleAPI source exposes `CustomHat`/`ModCosmetics.Hats`, `CustomVisor`/`ModCosmetics.Visors`, and full `CustomSkin` registration. The cap therefore has a plausible dedicated category. However, a visor is not a safe substitute for the scarf because the approved reference retains the standard visor. The inspected `ModCosmetics` contract exposes no independent shirt/upper-body, trousers/lower-body, or backpack category.

Therefore:

- Treat the cap as the only currently evidenced matching independent category, pending build-matched sprite/view-data and runtime verification.
- Do not implement the scarf as a visor replacement unless it is proven to preserve the standard visor exactly.
- Do not represent shirts, hoodies, trousers, or backpacks as independent in-game items using the current pinned `ModCosmetics` categories; those slots are not exposed by the inspected API.
- Do not disguise the components as multiple full-body skins; that would not meet the user's request.
- The hoodie hood is not assumed to be an independent accessory slot.
- Keep runtime exports and installation status unverified until the exact target-build asset contract, supported cosmetic slots, and runtime behavior are demonstrated.
- If the target framework cannot provide these independent slots, report that limitation clearly before proposing a different implementation.

## Acceptance checklist

- [x] All five approved reference image files are present.
- [ ] Visually inspect each source image against its component descriptions before final artwork approval.
- [x] Each reference has been catalogued without altering the uploaded source file.
- [ ] Verify each source image visually against its component descriptions before final artwork approval.
- [x] First standalone NWA cap vector master created at `Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg` (pending user visual approval and reference-match review).
- [ ] Separate artwork masters are prepared for every remaining approved component and color variant.
- [ ] Each master has a stable ID, display name, preview, and export-manifest entry.
- [ ] Each component has transparent, correctly cropped artwork with no pixels belonging to another component.
- [ ] The target-build framework is proven to support each required independent slot.
- [ ] Each item can be selected and removed without forcing other components on the player.
- [ ] Each item is role-neutral and visible consistently to host and clients.
- [ ] In-game scale, placement, clipping, and multiplayer visibility are tested before marking the items game-ready.

## Independent-slot research update (27 December 2026)

A comparison of public Among Us cosmetic projects is recorded in `Docs/INDEPENDENT-COSMETIC-SLOT-RESEARCH.md`. The reviewed 2D-oriented examples document hats, visors, nameplates, and in some cases bundles, but do not establish independent shirt, trouser, or backpack slots for Steam Build 26576233. A backpack registry found in a project targeting Among Us 3D/VR is not evidence of compatibility with this 2D target. No external framework has been adopted.

## Next implementation gates

1. [x] Compile-probe the dedicated `CustomHat` category against the pinned FungleAPI source. Next: verify target-build references and establish a correct hat sprite/view-data setup.
2. Research a compatible extension for independent upper-body, lower-body, and backpack slots without turning them into full-body skins.
3. Decide whether the face covering can be represented without replacing or obscuring the standard visor.
4. Prepare separate transparent source masters for the approved components and variants, keeping all uploaded references unchanged.
5. Validate IDs, manifest entries, previews, transparency, dimensions, and component boundaries.
6. Only after API proof and runtime testing, mark any component as selectable or game-ready.


## First standalone component master (27 December 2026)

A separate vector master has been added for the NWA cap:

- `Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg`
- Linked component: `NWA_001_CAP` (and provisionally shared with `NWA_002_CAP`)
- Canvas: 512×512 SVG with transparent background.
- Status: visual master only; pending visual comparison with the uploaded reference, and not a runtime PNG.
- The exact game sprite dimensions, pivot, PPU, and animation rules remain unverified.

The BuildProbe now references the `CustomHat[] Hats` category in its compile-only source contract. This is intended to check that the pinned API surface compiles with a dedicated hat category; it does not establish target-build compatibility or a working in-game cosmetic.


## Steam package metadata result (27 December 2026)

The package-only GitHub Actions probe completed successfully and inspected 121 assemblies. In its restored package snapshot, `HatViewData` exposes the directional/state sprite properties `MainImage`, `BackImage`, `LeftMainImage`, `LeftBackImage`, `ClimbImage`, `FloorImage`, `LeftClimbImage`, and `LeftFloorImage`, plus `MatchPlayerColor`. `HatData` exposes `ViewDataRef`, `InFront`, `NoBounce`, `BlocksVisors`, `StoreName`, and `RelatedSkin` among its properties. A follow-up compile-only contract check is being added for these exact members. This package metadata does not establish sprite dimensions, pivots, PPU, exact Steam Build ID matching, or runtime behavior.

The same metadata probe found that the built-in `SupportedLangs` enum has no Arabic entry. Arabic localization must therefore use a separately verified custom path; it cannot be selected by assuming an enum value exists.


### Follow-up hat member compile check — completed

The compile-only probe in workflow [52036803845](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036803845) passed. The exact hat view-data image properties and selected `HatData` properties compile against the restored Steam GameLibs package snapshot. This is a stronger source-level contract check than metadata discovery alone, but still does not certify the package against Steam Build ID 26576233 or demonstrate correct in-game sprite layout/rendering. Sprite dimensions, pivot, PPU, import settings, and offsets remain open verification items.


## Dedicated hat registration scaffold (27 December 2026)

The pinned FungleAPI source audit now covers the actual `CustomHat.Initialize()` path: it creates `HatData` and `HatViewData`, applies `BlocksVisors` / `NoBounce` / `InFront`, invokes the `HatViewData` callback, copies `MatchPlayerColor`, uses `MainImage` for the preview, and registers the view data. `CosmeticManager.Add()` reads `Hats` multiple times, so the category getter must return a stable cached array.

A blocked scaffold is now present at `Examples/FungleAPI/NWAHats.cs.template`. It models one cap and lists separate resource placeholders for the eight directional/state image properties confirmed by the package probe. It checks lazy sprite loads for null and leaves `BlocksVisors` false. The template is deliberately not buildable: final directional PNGs, resource names, and PPU have not been verified, and the existing 300×375 SVG remains a layout candidate rather than a runtime asset.

The pinned FungleAPI compile-only contract has been expanded to compile the `CustomHat` constructor, category property, flags, and all eight `HatViewData` assignments. This is source-level compile evidence only; it does not prove the pinned source/package combination matches Steam Build ID 26576233 or that the hat renders correctly in-game.
