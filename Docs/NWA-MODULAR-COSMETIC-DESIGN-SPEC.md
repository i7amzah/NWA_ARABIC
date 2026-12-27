# NWA Modular Cosmetic Design Specification

**Approved design direction:** 2026-12-27  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Reference image:** `Artwork/WhatsApp Image 2026-12-27 at 3.54.22 AM.jpeg`  
**Status:** User-approved visual breakdown; independent in-game accessory slots are not yet implemented or API-verified.

## User decision

The NWA outfit in the reference image must be split into individually selectable pieces, not delivered as one combined outfit.

## Five independent pieces

1. **NWA Cap** — black baseball cap with the NWA wordmark and crown emblem.
2. **NWA Face Covering** — black face covering/scarf.
3. **NWA Jersey** — gray short-sleeved shirt with the black NWA/crown mark and diagonal side stripes.
4. **NWA Trousers** — black/charcoal pants with gray diagonal striping and cargo-style detail.
5. **NWA Backpack** — gray/black backpack.

## Visual invariants

- Match the supplied reference image; do not substitute the previously rejected Black Edition, Reverse Edition, Shadow Edition, or Gray Edition concepts.
- Palette: black, charcoal, gray, and white. No gold.
- Preserve the standard Among Us visor appearance; it is not an NWA accessory.
- Each piece must remain independently selectable and independently removable if the target game/framework supports those slots.
- No piece, combination, name, icon, or visual effect may reveal or imply a player's role. Every item must look and behave the same for Crewmates and Impostors.
- Keep the uploaded reference image unchanged.

## Implementation boundary

The pinned FungleAPI source contract currently verified in this repository demonstrates registration through `ModCosmetics.Skins` and `CustomSkin`. That is a full-skin registration surface; the inspected contract does **not** establish independent hat, face-covering, shirt, pants, or backpack accessory slots.

Therefore:

- Do not represent the five pieces as independently selectable in-game items until a version-matched API or working example proves the required accessory types and registration path.
- Do not disguise the five pieces as five full-body skins; that would not meet the user's request.
- Keep runtime exports and installation status unverified until the exact target-build asset contract, supported cosmetic slots, and runtime behavior are demonstrated.
- If the target framework cannot provide these independent slots, report that limitation clearly before proposing a different implementation.

## Acceptance checklist

- [ ] Five separate source artworks are derived from the supplied reference.
- [ ] Each source artwork has its own stable ID, display name, preview, and export-manifest entry.
- [ ] Each piece has transparent, correctly cropped artwork with no pixels belonging to another accessory.
- [ ] The target-build framework is proven to support each required independent slot.
- [ ] Each item can be selected and removed without forcing the other four items on the player.
- [ ] Each item is role-neutral and visible consistently to host and clients.
- [ ] In-game scale, placement, clipping, and multiplayer visibility are tested before marking the items game-ready.

## Current next gate

First verify whether the exact target-build/framework supports independently registered cosmetic categories for all five requested pieces. In parallel, prepare five separate source-artwork masters from the reference without altering the reference file. Do not claim the items are selectable or runtime-ready until both gates pass.
