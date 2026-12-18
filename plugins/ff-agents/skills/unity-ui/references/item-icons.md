# unity-ui: Item and building icons

- **An item or building icon is a render of its entity prefab; re-render it, never flip it (w9756, 2026-12-18).**
  lothsahn's ask: "Please rotate the image to be the same direction as the other two research stations." The Stellar
  Research Station's icon (`Assets/Resources/Icons/StellarResearchStation.png`) was not mirrored: it had been drawn from
  another camera angle, so a left-right flip would not have matched the Asteroid and Planetary icons. What worked
  (FinalFactory #4788, merged c7bdaeb8):
  1. **Render the prefab.** Read `_entityPrefab` from the item config (`Assets/Resources/ItemConfig/<Name>Config.asset`).
     Copy every `MeshRenderer` (with its mesh and `sharedMaterials`, at its world position, rotation and lossy scale)
     under one root. Skip the renderers whose first material is a Hologram or Overheating one: they are state overlays
     and paint a ghost over the model. Render with `PreviewRenderUtility` (`AddSingleGO`, a transparent `SolidColor`
     clear, `BeginStaticPreview`/`Render`, `ReadPixels`) through `unity-bridge.py eval-file -`. The camera that matched
     the station icons: pitch 20 degrees, yaw 0, FOV 12, distance = bounds extent / sin(FOV/2) x 0.8, 512 px.
  2. **Prove the camera on a sibling first.** Render a sibling whose icon is right (here the Planetary station) with
     the same camera, and lay it beside its existing icon. Use that camera for the broken one only once the pair
     matches. A strip of all three icons side by side is the still that shows "same direction".
  3. **Match the hand-made finish.** Crop to the sibling icon's bounding box, then add the light rim (a grown alpha
     outline in a near-white, about 236,240,245) and a small colour and contrast lift the hand-made icons carry.
  4. **Overwrite the PNG in place.** Keep the same file and `.meta`, so the GUID stays: every `_iconSprite` (crafting
     list, inventory, hotbar, tooltips) and `_icon` (the tech tree's research node) picks up the new art with no other
     edit. Before the stills, find every reference with `git grep <guid> -- '*.asset' '*.prefab'`.
  5. **Check every place it shows, in a built player.** Take before and after stills of the crafting list (desktop and
     the Deck layout), the tech tree, the hotbar (`hotbar.set|<slot>|<Item>`) and a tooltip. A fresh critic asked for
     the hotbar still when it was missing.
- **FFU bakes these icons too.** FFU (`Final-Factory/ffu`) draws FF1's item and tech icons from its atlas
  `crates/ffu-ui/assets/items.png`, built by `tools/ui_item_atlas.py` from FF1's `Assets/Resources/Icons`. A changed
  FF1 icon needs a re-bake there, as its own follow-up (w9772).
- **The PR's kind.** An icon-only change (one texture, same GUID, no panel, prefab or layout touched) passes
  `pr_evidence.py` as `Kind: other`. Keep the `Colour:`, `Shape:` and `Critic:` lines and the stills anyway. `Kind: ui`
  asks for the full HUD-tour lines (`Overlaps:`, `Pinned:`, `Style:`, `Eye:`, `Clips:` and others) and fails without
  them (w9756).
