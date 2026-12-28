# unity-ui: Know the UI, and check the layout in the editor

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## 1. Know the UI you are changing

- Read the game repo's `docs/UI-Architecture.md` first: uGUI only (no UI Toolkit), scene-authored in
  `Assets/Scenes/main.unity`, `UiController` owns the HUD, panels toggle with `SetActive`. Its §3b
  is the structured layout (`Assets/Scripts/UI/Structured/`: `StructuredDock`, `StructuredHub`,
  `StationPanel`, `StructuredTabStrip`) and `UI/Components/WindowFit`, `KeepOnScreen`.
- **Canvas scale is not the screen.** `UiScaler.ScaleFactor` (`Assets/Scripts/UI/UiScaler.cs`)
  sets every HUD canvas's `scaleFactor` from the screen and the UI-scale setting (default 0.90 on
  desktop; 0.80 on a Deck, `InterfaceSettingsController.DeckUiScale`, w727, locked only in the
  structured layout: the classic layout has its slider back, w723). Below 1920x1080 the UI stops
  shrinking with the screen: at 1280x800 the canvas is about 1511x944 layout units at 0.80 and
  1343x839 at 0.90, against 2133x1200 at 1920x1080 at 0.90. Verify a Deck screen at 0.80 and 0.90,
  in both layouts (`specs/w644-deck-release/uiscale.md`: the classic layout holds to about 1.0).
- **Don't lock or hide a setting to make a layout pass.** w644 hid the Deck's UI-scale slider so the
  layout laid out at one scale; Ben gave it back to classic-layout Deck players (w723: "if a steam
  deck user isnt using structured layout then they should be able to use UI scale again").
  A window laid out for desktop gets about 70 % of its height on a Deck. Check sizes in canvas
  units at the real scale factor, never against a desktop Game view.
- **Reuse the existing look.** The classic windows' frame sprite and colours come from the scene's
  panels (`StructuredHub.Panel` copies a window's `Image` sprite, type and colour). A colour typed
  into code (`StructuredHub.Shade`'s `new Color(0.04f, 0.07f, 0.11f, 0.96f)`) is a style change the
  requester never saw. Copy the skin from the classic panel the screen replaces.
- **One owner per size.** Before you set a RectTransform's size or position, find who else does:
  its parent's layout group, a `ContentSizeFitter`, `WindowFit`, `ListGrow`, `KeepOnScreen`,
  `MaxHeightViewport`. Two owners alternate frame by frame, and that is flicker (the hub's own
  comment: "a second fit fighting it made the window jump").

- **One factory for pooled elements (w3208).** A list that pre-makes a pool of buttons and makes more when it runs out
  must create every element, pooled or new, through one method that wires its handlers. Quick Craft wired only its ten
  pre-made buttons, so an 11th looked craftable and did nothing on a click (`QuickCraftPanel.CreateButton`, PR #3245).
  Test it by asking for pool size + 1 and invoking the last element's `onClick`.

The uGUI rules and the pitfalls with their fixes: [ugui-pitfalls.md](../ugui-pitfalls.md).

## 3. Check the layout in the editor while you work

In play mode, with the Game view at the target size (1280x800 for the Deck) and the screen open,
run the rect audit through `execute_code` ([rect-audit.md](../rect-audit.md)). It lists, for the open
UI: graphics off screen, content cut by a mask that cannot scroll, grids showing fewer rows than
they hold, scroll views whose content cannot scroll, windows using little of their pane, and big
flat fills with their colour. Fix what it lists before you build a player. It is a quick check, not
the verdict: the verdict is a built player (section 4).

**An editor still and its census must be the same size (w4779).** `PlayModeWindow.SetCustomRenderingResolution(1920,
1080, ...)` makes `ScreenCapture.CaptureScreenshot` write a 1920x1080 PNG, but `Screen.width/height` and the DeckTour
census (`Diagnostics.DeckTour.LayoutCensusForTests()`, internal, by reflection) stay at the Game view window's own size
(1974x980 on m3), so `ui_look.py colour png::census` sampled every text box about 100 px off. Set the custom rendering
resolution to the window's own size, or read `Screen.width/height` first and use that; take the PNG and the census in
the same frame; and check the census's `screen` equals the PNG's size before `colour` or `pack`. Both now refuse a
census of another size (exit 2, naming both sizes). `manage_camera screenshot` without a camera returns a 256x256 world
render with no UI overlay: use `ScreenCapture.CaptureScreenshot` into `$TMPDIR` for a UI still.

**A cut name and its tooltip (w100241, FinalFactory #4994).** `TMP_Text.isTextTruncated` only reports a text box too small
for its text. A label capped by `maxVisibleLines` in a row that grows with its text is cut with `isTextTruncated` false:
also ask `textInfo.lineCount > maxVisibleLines` (`HaulerStopPanel.RefreshListRowName`), or the "show it whole" tooltip never
turns on. Checking a hover and two layouts in editor play mode:
- After an EditMode run in the same session a scripted hover (`ffauto pointer.moveto`) did nothing (a stale
  `EventSystem.current`): `stop-play`, `reload-and-wait`, then `play`, and hover a tooltip known to work as the control.
- `StructuredLayout.Forced` is read only in its private static `Refresh()`: invoke that by reflection after setting it.
  Going docked then undocked in one session leaves the window's content at docked width: take the undocked stills first.
- For `ui_layout.py moves`, build both arms with one script that asserts the content (here `hauler.stops` = 6) before the
  first still, and abort otherwise: three before arms were thrown away for an empty or 7-stop route.
- FF Factory may close the editor mid-run for a timed run elsewhere: a sudden "bridge closed the connection" is answered by
  `mcp__machine__unity` status before any debugging.

**Editor stills of a world card (w6567, m5).** `SetCustomRenderingResolution` drops the MCP bridge like a domain reload:
called before the new game started, the game never started. Call it once in game, then `scripts/unity-bridge.py
wait-ready`; at the Game view's own size (1728x917 on m5) the PNG and census matched. A world hover card shows only after
the tooltip delay: wait about 5 s after moving the pointer (`unity-bridge.py wait-for --match <text that never appears>
--timeout 5`) or the still has no card. The Debug Info panel covers cards and CleanCapture is read only in `Awake`: set
`UI.Panels.DebugInfoPanel._parent` inactive by reflection. After play, EditMode tests can fail on stale play-mode state
(`ControllerPromptsTests`, escape vs b glyph): `unity-bridge.py reload-and-wait` first (34/34 passed after it).

**A Deck tour started by hand in editor play mode (w6793, w6808).** w6808 (FinalFactory #4491) fixed the first two traps
on master. On pre-1.0 (0.50) and older builds, use the workaround for each.
- *`click` steps log "right_trigger on ..." and no button reacts.* The Input System is not the cause:
  `backgroundBehavior` and `editorInputBehaviorInPlayMode` change nothing. A tour click goes `DeckTour.Click` →
  `ScriptedSteamInput` → `SteamInputBridge` → `AutomationPointer` → `AutomationPointerInput`, with no input device.
  Steam is valid in the editor, so `SteamInputBridge` had already latched the real `SteamInputLive` (connected=false)
  before `DeckTour.Start`. The bridge read `SourceOverride` only while `_live == null`. In a player this never happens,
  because `DeckTour.Arm` sets the override before the bridge exists.
  - Fix: a late override replaces the live source (`SteamInputBridge._liveIsOverride`). Test:
    `SteamInputFeedTests.AnOverrideSetAfterSteamInputStartedReplacesIt`.
  - Workaround: set the bridge's `_live` to null by reflection right after `DeckTour.Start` (measured: the next click
    fired). It replaces the old EventSystem.RaycastAll plus ExecuteEvents hook.
- *A second tour does nothing.* `DeckTour.Active` stayed true after a tour ended. w6808 clears it in `Finish`.
  Workaround: set `DeckTour.Active` to false by reflection.
- *The census throws "The variable m_Sprite of Image has not been assigned".* The C# pattern
  `Image { sprite: not null }` lets a destroyed or fake-null sprite through.
  - Master uses Unity's `!= null` (w3181, w3310), tested in `DeckTourShapeFieldsTests`. pre-1.0 still throws.
  - Workaround on pre-1.0: set `Image.m_Sprite` to a real null by reflection. The `sprite` setter does nothing on a
    fake null.
  - Rule for new census code: read Unity objects with `!= null`, never `is`.
- *pre-1.0 only: lobby rows.* No automation hook feeds lobby rows. By reflection, call
  `UpdateState(MultiplayerSetupState.BrowseLobbies)` on `MultiplayerSetupController`, then
  `LobbyBrowser.ShowRows(rows)` (internal) on its `_lobbyBrowserPanel`.
- *pre-1.0 only: KNN package.* In a Low-integrity sandbox the KNN git package cannot resolve. For the editor or a build,
  embed it as `Packages/com.akb.knn` at `375be6b9`, the manifest's pin. Never commit the embed.
