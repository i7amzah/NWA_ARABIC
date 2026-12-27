# NWA Modular Cosmetic Design Specification

**Approved design direction:** 2026-12-27  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Original reference:** `Artwork/WhatsApp Image 2026-12-27 at 3.54.22 AM.jpeg`  
**Additional approved references:** four images under `Artwork/` listed below.  
**Status:** Five reference images inspected and catalogued. Modular artwork and independent in-game accessory slots are not yet implemented or API-verified.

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

1. **NWA Hood** — light-gray hood with black trim and crown/NWA branding; keep it as a separate headwear piece only if the target API supports that slot.
2. **NWA Hoodie** — light-gray hooded sweatshirt body with front NWA/crown mark, drawstrings, pocket, and dark panel/stripe details.
3. **NWA Trousers** — light-gray/charcoal trousers with dark panel lines, pockets, and belt/strap details.
4. **NWA Backpack** — light-gray backpack with dark trim and crown mark.

### D. Black hoodie set (reference 5)

1. **NWA Hood** — black hood with gray trim and crown/NWA branding; separate headwear only if supported by the target API.
2. **NWA Hoodie** — black hooded sweatshirt body with NWA/crown mark, drawstrings, pocket, and gray stripe/panel details.
3. **NWA Trousers** — black trousers with gray panel stripes and pocket details.
4. **NWA Backpack** — black backpack with gray trim and crown mark.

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

The pinned FungleAPI source contract currently verified in this repository demonstrates registration through `ModCosmetics.Skins` and `CustomSkin`. That is a full-skin registration surface; the inspected contract does **not** establish independent hat, face-covering, shirt, pants, or backpack accessory slots.

Therefore:

- Do not represent these pieces as independently selectable in-game items until a version-matched API or working example proves the required accessory types and registration path.
- Do not disguise the components as multiple full-body skins; that would not meet the user's request.
- The hoodie hood is not assumed to be an independent accessory slot.
- Keep runtime exports and installation status unverified until the exact target-build asset contract, supported cosmetic slots, and runtime behavior are demonstrated.
- If the target framework cannot provide these independent slots, report that limitation clearly before proposing a different implementation.

## Acceptance checklist

- [x] All five approved reference images are present and visually inspected.
- [x] Each reference has been catalogued without altering the uploaded source file.
- [ ] Separate artwork masters are prepared for every approved component and color variant.
- [ ] Each master has a stable ID, display name, preview, and export-manifest entry.
- [ ] Each component has transparent, correctly cropped artwork with no pixels belonging to another component.
- [ ] The target-build framework is proven to support each required independent slot.
- [ ] Each item can be selected and removed without forcing other components on the player.
- [ ] Each item is role-neutral and visible consistently to host and clients.
- [ ] In-game scale, placement, clipping, and multiplayer visibility are tested before marking the items game-ready.

## Next implementation gates

1. Inspect the exact target-build/framework API for independently registered hats, face coverings, tops, bottoms, and backpacks.
2. Prepare separate transparent source masters for the approved components and variants, keeping all uploaded references unchanged.
3. Validate IDs, manifest entries, previews, transparency, dimensions, and component boundaries.
4. Only after API proof and runtime testing, mark any component as selectable or game-ready.
