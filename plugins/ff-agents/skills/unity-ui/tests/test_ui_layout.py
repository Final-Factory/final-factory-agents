"""Offline tests for ui_layout.py (w733, w742) on drawn censuses. Standard library only (Pillow for the on-screen colour test).

    python3 -m unittest discover -s plugins/ff-agents/skills/unity-ui/tests -p 'test_*.py' -v
"""
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

# hud-pins.json and hud-clusters.json live in the game repo (w2998); these tests read the copies kept as fixtures.
HERE = Path(__file__).resolve().parent
os.environ["FF_HUD_DATA"] = str(HERE / "fixtures")
sys.path.insert(0, str(HERE.parent))
import ui_layout as ul  # noqa: E402

GP = "InGameScene/UI Canvas/GamePanels"
OPENED = ul.opened_patterns(json.loads(ul.default_clusters().read_text(encoding="utf-8")))


def el(path, rect, kind="Image", color="#FFFFFFFF", alpha=1.0, sprite="background-main", **extra):
    extra.setdefault("raycast", not extra.get("maskOnly", False))
    extra.setdefault("visible", rect)
    return dict(path=f"{GP}/{path}", kind=kind, rect=rect, color=color, alpha=alpha, sprite=sprite, **extra)


def hud(quick_x0=946, slideout=False, blueprint_backdrop=False, blueprint_window=False, window_rect=None,
        quick_on_hotbar=False, slideout_depth=None, slideout_raycast=True, inventory=True):
    """The bottom-right HUD and the Objectives card at 1280x800, as the w733 census of develop measured it, roughly.
    Drawing order is the list order, and a panel the player opens (hud-clusters.json openedPanels) draws above the HUD."""
    elements = [
        el("MinimapParent/Background", [996, 520, 1268, 792], alpha=0.71),
        el("QuickButtons/ProductionStats/Icon", [quick_x0, 700, quick_x0 + 26, 740], selectable=True),
        el("QuickButtons/Help/Icon", [quick_x0, 745, quick_x0 + 26, 785], selectable=True),
        el("QuckControls/OptionToggles/BlueprintOptions", [866, 650, 904, 690], selectable=True),
        el("ActionBarParent/Hotbars/BuildBar/ItemSlot (7)/Background", [735, 688, 770, 723]),
        el("ActionBarParent/Hotbars/BuildBar/ItemSlot (8)/Background", [795, 688, 830, 723]),
        el("ObjectivesPanel/Card", [10, 100, 420, 260], alpha=0.71),
        el("ObjectivesPanel/ScrollviewParent/ScrollView/Viewport", [10, 100, 420, 260], sprite="UIMask", maskOnly=True),
        el("CraftQueuePanels/Viewport", [0, 100, 600, 700], sprite="UIMask", maskOnly=True),
    ]
    if inventory:
        elements.append(el("InvAndCraft/InventoryPanel", [208, 6, 778, 610]))
    if quick_on_hotbar:
        elements.append(el("QuickButtons/Extra/Icon", [735, 688, 770, 723], selectable=True))
    if slideout:
        elements.append(el("QuckControls/OptionsPanels/BpControls/Controls", [696, 652, 858, 692],
                           raycast=slideout_raycast, **({"depth": slideout_depth} if slideout_depth is not None else {})))
    if blueprint_window or window_rect:
        rect = window_rect or [392, 68, 850, 444]
        shown = [max(rect[0], 0), max(rect[1], 0), min(rect[2], 1280), min(rect[3], 800)]
        elements.append(el("BlueprintPanelChild/Window", rect, visible=shown))
    if blueprint_backdrop:
        elements.append(el("BlueprintPanelChild/SolidBackdrop", [392, 68, 850, 444], color="#0D1724FA", alpha=0.98, sprite=""))
    for i, e in enumerate(elements):
        e.setdefault("depth", i + (1000 if ul.opened_prefix(e["path"], OPENED) else 0))
        e.setdefault("canvasOrder", 0)
    return {"screen": [1280, 800], "elements": elements}


class OverlapTest(unittest.TestCase):
    def test_blocks_are_two_levels_under_the_canvas(self):
        self.assertEqual(ul.block_of(f"{GP}/QuickButtons/Help/Icon", 2), f"{GP}/QuickButtons")

    def test_a_closed_hud_has_no_overlap_and_masks_do_not_count(self):
        self.assertEqual(ul.overlaps(hud(), opened=OPENED), {})

    def test_the_inventory_over_the_objectives_card_is_an_overlap_only_until_it_is_classified_as_opened(self):
        self.assertIn((f"{GP}/InvAndCraft", f"{GP}/ObjectivesPanel"), ul.overlaps(hud()))

    def test_the_full_screen_technology_panel_is_an_opened_panel_not_hud(self):
        # w752: the shipped list lacked it, so ui_layout.py counted the Technology screen as always-on HUD (4 kept
        # overlaps with the minimap, the hotbar and the quick buttons, and "HUD restored on close: no" because the panel
        # itself was gone after closing).
        census = hud()
        census["elements"].append(el("TechnologySelectionPanel/MainPanel", [0, 56, 1280, 800]))
        self.assertTrue(ul.opened_prefix(f"{GP}/TechnologySelectionPanel/MainPanel", OPENED))
        self.assertEqual(ul.overlaps(census, opened=OPENED), {})

    def test_the_blueprint_slide_out_over_the_hotbar_is_found(self):
        pairs = ul.overlaps(hud(slideout=True))
        self.assertIn((f"{GP}/ActionBarParent", f"{GP}/QuckControls"), pairs)


class Cmd:
    """Runs `ui_layout.py check` on drawn censuses and returns (exit code, printed output)."""

    @staticmethod
    def run(before, after, closed=None, extra=(), spec=None, pins=None):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            args = ["check"]
            for name, census in (("before", before), ("after", after), ("closed", closed)):
                if census is None:
                    continue
                path = Path(tmp) / f"{name}.json"
                path.write_text(json.dumps(census), encoding="utf-8")
                args += [f"--{name}", str(path)]
            if spec is not None:
                path = Path(tmp) / "clusters.json"
                path.write_text(json.dumps(spec), encoding="utf-8")
                args += ["--clusters", str(path)]
            if pins is not None:
                path = Path(tmp) / "pins.json"
                path.write_text(json.dumps(pins), encoding="utf-8")
                args += ["--pins", str(path)]
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ul.main(args + list(extra))
            return code, out.getvalue()


def the_line(out, name):
    return next(l for l in out.splitlines() if l.startswith(name + ":"))


class KeptOverlapTest(unittest.TestCase):
    def test_an_overlap_left_between_blocks_the_change_moved_is_kept(self):
        # Always-on HUD: the quick buttons stand on the hotbar before and after, and the change moved the hotbar.
        before = hud(quick_on_hotbar=True)
        after = hud(quick_on_hotbar=True)
        for e in after["elements"]:
            if "ActionBarParent" in e["path"]:
                e["rect"] = e["visible"] = [e["rect"][0] - 10, e["rect"][1], e["rect"][2] - 10, e["rect"][3]]
        moved = ul.moved_blocks(before, after)
        self.assertIn(f"{GP}/ActionBarParent", moved)
        self.assertNotIn(f"{GP}/MinimapParent", moved)
        code, out = Cmd.run(before, after)
        self.assertEqual(code, 1)
        self.assertIn("KEPT: ", out)

    def test_an_old_overlap_the_change_did_not_touch_is_not_kept(self):
        self.assertEqual(ul.moved_blocks(hud(quick_on_hotbar=True), hud(quick_on_hotbar=True)), set())
        code, out = Cmd.run(hud(quick_on_hotbar=True), hud(quick_on_hotbar=True))
        self.assertIn("0 new, 0 kept", out)


class BackdropTest(unittest.TestCase):
    """w959: the map view fills the screen under the HUD; the Map Controls lie on it by design."""

    def census(self, controls_x):
        return {"screen": [1280, 800], "elements": [
            dict(el("Map/Image", [0, 0, 1280, 800], alpha=1.0), depth=0, canvasOrder=0),
            dict(el("MapControls/Controls/AddMarker", [controls_x, 10, controls_x + 135, 40], selectable=True), depth=5,
                 canvasOrder=0),
        ]}

    def test_a_control_lying_on_the_map_is_not_an_overlap_with_it(self):
        before, after = self.census(500), self.census(650)
        spec = json.loads(ul.default_clusters().read_text(encoding="utf-8"))
        self.assertEqual(ul.overlaps(after, 2, opened=OPENED, backdrops=ul.backdrop_patterns(spec)), {})
        code, out = Cmd.run(before, after)
        self.assertIn("0 new, 0 kept", out)

    def test_without_the_classification_it_still_fails(self):
        self.assertTrue(ul.overlaps(self.census(650), 2, opened=OPENED))

    def test_a_hover_card_over_an_unrelated_panel_is_not_an_overlap_but_two_hover_panels_are(self):
        spec = json.loads(ul.default_clusters().read_text(encoding="utf-8"))
        tr = ul.transient_patterns(spec)
        card = el("HoverDescription(Clone)/Card", [1000, 500, 1260, 600], alpha=0.9)
        tip = el("Tooltip(Clone)/Text", [1100, 550, 1200, 650], alpha=0.9)
        minimap = el("MinimapParent/Background", [996, 520, 1268, 792], alpha=0.71)
        self.assertTrue(ul.overlaps({"elements": [minimap, card]}, 2, opened=OPENED))
        self.assertEqual(ul.overlaps({"elements": [minimap, card]}, 2, opened=OPENED, transient=tr), {})
        both = ul.overlaps({"elements": [card, tip]}, 2, opened=OPENED, transient=tr)
        self.assertEqual(len(both), 1)

    def test_the_shipped_spec_lists_the_map_and_not_the_map_controls(self):
        patterns = ul.backdrop_patterns(json.loads(ul.default_clusters().read_text(encoding="utf-8")))
        self.assertTrue(ul.opened_prefix(f"{GP}/Map/Image", patterns))
        self.assertIsNone(ul.opened_prefix(f"{GP}/MapControls/Controls/AddMarker", patterns))
        self.assertIsNone(ul.opened_prefix(f"{GP}/MinimapParent/MapImage", patterns))


class MenuBackdropTest(unittest.TestCase):
    """w1413: the Esc and title menu's Mask and LeftScrim fill the screen behind its panels; a change inside the Load
    panel's detail column read '2 kept between blocks the change moved' against them, though the menu never moved."""

    MENU = "PersistentObjects/Canvas/MainMenuPanel(Clone)"

    def census(self, name_y):
        m = self.MENU
        return {"screen": [1920, 1080], "elements": [
            dict(path=f"{m}/MenuParent/Mask", kind="Image", rect=[0, 0, 1920, 1080], visible=[0, 0, 1920, 1080],
                 color="#000000B0", alpha=0.7, sprite="", raycast=True, depth=0, canvasOrder=0),
            dict(path=f"{m}/MenuParent/LeftScrim", kind="Image", rect=[0, 0, 700, 1080], visible=[0, 0, 700, 1080],
                 color="#000000B0", alpha=0.7, sprite="", raycast=True, depth=1, canvasOrder=0),
            dict(path=f"{m}/MenuParent/PanelsParent/SaveLoadPanel/Content/Right/Name/Value", kind="Text",
                 rect=[1131, name_y, 1339, name_y + 86], visible=[1131, name_y, 1339, name_y + 86], color="#FFFFFFFF",
                 alpha=1.0, sprite="", raycast=False, depth=6, canvasOrder=0),
            dict(path=f"{m}/MenuParent/PanelsParent/SaveLoadPanel/Background", kind="Image", rect=[528, 272, 1378, 864],
                 visible=[528, 272, 1378, 864], color="#16324AF0", alpha=0.94, sprite="background-main", raycast=True,
                 depth=5, canvasOrder=0),
            dict(path=f"{m}/VersionPanel/VersionString", kind="Text", rect=[1676, 1018, 1876, 1040],
                 visible=[1676, 1018, 1876, 1040], color="#FFFFFFFF", alpha=1.0, sprite="", raycast=False, depth=2,
                 canvasOrder=0),
        ]}

    def test_the_load_panel_and_the_version_lying_on_the_menu_backdrop_are_not_overlaps(self):
        code, out = Cmd.run(self.census(487), self.census(455))
        self.assertIn("0 new, 0 kept", the_line(out, "Overlaps"))

    def test_the_shipped_spec_lists_the_menu_backdrop_and_not_its_panels(self):
        patterns = ul.backdrop_patterns(json.loads(ul.default_clusters().read_text(encoding="utf-8")))
        self.assertTrue(ul.opened_prefix(f"{self.MENU}/MenuParent/Mask", patterns))
        self.assertTrue(ul.opened_prefix(f"{self.MENU}/MenuParent/LeftScrim", patterns))
        self.assertIsNone(ul.opened_prefix(f"{self.MENU}/MenuParent/PanelsParent/SaveLoadPanel/Background", patterns))

    def test_without_the_classification_it_still_counts_them(self):
        self.assertTrue(ul.overlaps(self.census(455), 2, opened=OPENED))


class OpenedPanelTest(unittest.TestCase):
    """w742 (Ben): a panel the player opens on purpose and can close may draw over the HUD; it must sit on top, take
    its clicks, stay on screen and give the HUD back when closed. Always-on HUD overlaps still fail."""

    def test_the_shipped_spec_classifies_the_panels_and_not_the_hud(self):
        patterns = ul.opened_patterns(json.loads(ul.default_clusters().read_text(encoding="utf-8")))
        for path in (f"{GP}/QuckControls/OptionsPanels/BpControls/Controls", f"{GP}/InvAndCraft/InventoryPanel",
                     f"{GP}/BlueprintPanelChild/SolidBackdrop", f"{GP}/LightEntityPanel(Clone)/Window",
                     f"{GP}/StructuredStation/Background"):
            self.assertTrue(ul.opened_prefix(path, patterns), path)
        for path in (f"{GP}/QuckControls/OptionToggles/BlueprintOptions", f"{GP}/ActionBarParent/Hotbars/BuildBar",
                     f"{GP}/ObjectivesPanel/Card", f"{GP}/MinimapParent/Background", "InGameScene/UI Canvas/TopInfoPanel/Bar"):
            self.assertIsNone(ul.opened_prefix(path, patterns), path)

    def test_a_slide_out_over_the_hotbar_passes_when_it_is_on_top_clickable_and_closes_clean(self):
        # w732 / PR #1287: the pair that was a hard-coded exemption is now the general rule.
        code, out = Cmd.run(hud(), hud(slideout=True), closed=hud())
        self.assertEqual(code, 0, out)
        self.assertIn("0 new, 0 kept", the_line(out, "Overlaps"))
        # the open Inventory over the Objectives card is the other pair
        self.assertIn("2 opened-panel pair(s) over the HUD", the_line(out, "Overlaps"))
        self.assertIn("0 under the HUD, 0 not clickable, 0 cut off by the screen edge, HUD restored on close: yes",
                      the_line(out, "Opened panels"))
        self.assertIn("OPENED OVER HUD: ", out)

    def test_the_old_exemption_is_gone_from_the_spec(self):
        self.assertNotIn("byDesign", json.loads(ul.default_clusters().read_text(encoding="utf-8")))

    def test_the_same_overlap_between_always_on_blocks_still_fails(self):
        # The quick buttons are HUD, not a panel the player opens: standing on the hotbar is a defect.
        code, out = Cmd.run(hud(), hud(quick_on_hotbar=True))
        self.assertEqual(code, 1)
        self.assertIn("NEW: ", out)
        self.assertIn("1 new", the_line(out, "Overlaps"))

    def test_a_panel_without_the_classification_counts_as_hud(self):
        code, out = Cmd.run(hud(), hud(slideout=True), spec={"clusters": []})
        self.assertEqual(code, 1)
        self.assertIn("1 new", the_line(out, "Overlaps"))

    def test_a_panel_drawn_under_the_hud_fails(self):
        # w732's first bug: the slide-out stood before the hotbar among the panels, so the hotbar showed through it.
        code, out = Cmd.run(hud(), hud(slideout=True, slideout_depth=-5), closed=hud())
        self.assertEqual(code, 1)
        self.assertIn("UNDER: ", out)
        self.assertNotIn(" 0 under the HUD", the_line(out, "Opened panels"))

    def test_a_panel_already_drawn_under_the_hud_before_is_standing(self):
        # w1475: at 1280x800 docked, master's Station Info draws over the docked window on both sides of the change;
        # that is not the change's to fix, so it is listed as standing and not counted.
        under = hud(slideout=True, slideout_depth=-5)
        code, out = Cmd.run(under, hud(slideout=True, slideout_depth=-5), closed=hud())
        self.assertEqual(code, 0, out)
        self.assertIn(" 0 under the HUD", the_line(out, "Opened panels"))
        self.assertIn("standing (on the before census too, not counted)", the_line(out, "Opened panels"))
        self.assertIn("STANDING UNDER: ", out)

    def test_a_panel_whose_graphics_ignore_clicks_leaves_the_hud_clickable_through_it(self):
        code, out = Cmd.run(hud(), hud(slideout=True, slideout_raycast=False), closed=hud())
        self.assertEqual(code, 1)
        self.assertIn("NOT CLICKABLE: ", out)

    def test_a_panel_cut_off_by_the_screen_edge_fails(self):
        code, out = Cmd.run(hud(), hud(blueprint_window=True, window_rect=[1100, 68, 1400, 444]), closed=hud())
        self.assertEqual(code, 1)
        self.assertIn("CUT OFF: ", out)
        self.assertIn("1 cut off by the screen edge", the_line(out, "Opened panels"))

    def test_a_panel_with_scrolled_content_past_the_edge_is_not_cut_off(self):
        # A scroll list's rows past the viewport are clipped by its mask, so they are not "past the screen edge".
        after = hud(blueprint_window=True)
        after["elements"].append(el("BlueprintPanelChild/List/Row (40)", [400, 300, 800, 1000], depth=1200, canvasOrder=0,
                                    visible=[400, 300, 800, 600]))
        code, out = Cmd.run(hud(), after, closed=hud())
        self.assertNotIn("CUT OFF", out)

    def test_a_text_whose_padded_box_passes_the_edge_but_whose_glyphs_do_not_is_not_cut_off(self):
        # w3827: Station Core's stability-count box reached x 1313 on a 1280 screen; its drawn glyphs (textRect) ended
        # inside the window, whose frame ended at x 1276.
        after = hud(blueprint_window=True, window_rect=[900, 68, 1276, 444])
        after["elements"].append(el("BlueprintPanelChild/Stability/Count", [1200, 100, 1313, 130], kind="TextMeshProUGUI",
                                    depth=1200, canvasOrder=0, text="98%", textRect=[1230, 104, 1268, 126],
                                    visible=[1200, 100, 1280, 130], raycast=False))
        code, out = Cmd.run(hud(), after, closed=hud())
        self.assertNotIn("CUT OFF", out)
        self.assertIn("0 cut off by the screen edge", the_line(out, "Opened panels"))

    def test_a_text_whose_glyphs_pass_the_edge_is_cut_off(self):
        after = hud(blueprint_window=True, window_rect=[900, 68, 1276, 444])
        after["elements"].append(el("BlueprintPanelChild/Stability/Count", [1200, 100, 1313, 130], kind="TextMeshProUGUI",
                                    depth=1200, canvasOrder=0, text="98% stable", textRect=[1230, 104, 1300, 126],
                                    visible=[1200, 100, 1280, 130], raycast=False))
        code, out = Cmd.run(hud(), after, closed=hud())
        self.assertIn("CUT OFF: ", out)
        self.assertIn("reaches 20 px past the screen edge", out)

    def test_closing_must_restore_the_hud(self):
        closed = hud()
        for e in closed["elements"]:
            if "ActionBarParent" in e["path"]:
                e["rect"] = e["visible"] = [e["rect"][0] + 40, e["rect"][1], e["rect"][2] + 40, e["rect"][3]]
        code, out = Cmd.run(hud(), hud(slideout=True), closed=closed)
        self.assertEqual(code, 1)
        self.assertIn("NOT RESTORED: ", out)

    def test_siblings_sharing_a_name_are_matched_by_place_not_order(self):
        # w1329: an objective's three tips are all ObjectivesPanel/.../TipParent/TipText; the census after the close listed
        # them in another order at the same three places, and the check said one was "not where it was".
        tip = "ObjectivesPanel/Content/ObjectiveItem(Clone)/TipParent/TipText"
        places = [[20, 140, 310, 190], [20, 194, 310, 228], [20, 231, 310, 290]]
        covered = {el(tip, places[0])["path"]: list(places)}
        closed = {"elements": [el(tip, r) for r in (places[1], places[2], places[0])]}
        self.assertEqual(ul.restored(closed, covered), [])
        closed["elements"][0] = el(tip, [20, 260, 310, 294])
        self.assertTrue(any("not where it was" in p for p in ul.restored(closed, covered)))

    def test_a_census_without_draw_order_says_it_did_not_measure(self):
        after = hud(slideout=True)
        for e in after["elements"]:
            e.pop("depth", None)
        code, out = Cmd.run(hud(), after)
        self.assertIn("NOT measured", the_line(out, "Opened panels"))

    def test_without_a_closed_census_the_restore_is_not_checked(self):
        code, out = Cmd.run(hud(), hud(slideout=True))
        self.assertIn("HUD restored on close: not checked", the_line(out, "Opened panels"))

    # w3803: a docked window HIDES the HUD (the elements vanish from the open census) instead of covering it; the check
    # once printed "yes (0 covered ...)" there, having compared nothing.
    @staticmethod
    def hidden_case(closed_hotbar):
        before = hud(inventory=False)
        after = hud(inventory=False)
        after["elements"] = [e for e in after["elements"] if "ActionBarParent" not in e["path"]]
        after["elements"].append(el("StationGridWindow/Window", [450, 300, 700, 600]))
        closed = hud(inventory=False)
        closed["elements"] = [e for e in closed["elements"] if "ActionBarParent" not in e["path"]]
        closed["elements"] += closed_hotbar
        return before, after, closed

    def test_a_hidden_hud_element_still_missing_after_close_fails(self):
        before, after, closed = self.hidden_case([])
        code, out = Cmd.run(before, after, closed=closed)
        self.assertEqual(code, 1, out)
        line = the_line(out, "Opened panels")
        self.assertIn("HUD restored on close: no (0 covered, 2 hidden, checked", line)
        self.assertIn("ItemSlot (7)", out)
        self.assertIn("NOT RESTORED", out)

    def test_a_hidden_hud_element_back_within_2_px_passes(self):
        back = [el("ActionBarParent/Hotbars/BuildBar/ItemSlot (7)/Background", [736, 689, 771, 724]),
                el("ActionBarParent/Hotbars/BuildBar/ItemSlot (8)/Background", [795, 688, 830, 723])]
        before, after, closed = self.hidden_case(back)
        code, out = Cmd.run(before, after, closed=closed)
        self.assertNotIn("NOT RESTORED", out)
        self.assertIn("HUD restored on close: yes (0 covered, 2 hidden, checked", the_line(out, "Opened panels"))

    def test_a_hidden_hud_element_back_more_than_2_px_off_fails(self):
        back = [el("ActionBarParent/Hotbars/BuildBar/ItemSlot (7)/Background", [745, 688, 780, 723]),
                el("ActionBarParent/Hotbars/BuildBar/ItemSlot (8)/Background", [795, 688, 830, 723])]
        before, after, closed = self.hidden_case(back)
        code, out = Cmd.run(before, after, closed=closed)
        self.assertEqual(code, 1, out)
        self.assertIn("not where it was", out)

    def test_nothing_covered_or_hidden_is_not_checked_and_pr_evidence_(self):
        code, out = Cmd.run(hud(inventory=False), hud(inventory=False), closed=hud(inventory=False))
        line = the_line(out, "Opened panels")
        self.assertIn("HUD restored on close: not checked (0 covered, 0 hidden", line)

class RealCaseTest(unittest.TestCase):
    """The two real misses of 2026-10-08 (w733), on the rects the lesson records (1280x800, UI scale 0.9, classic layout)
    rebuilt as drawn censuses: the stills of #1272 are on another machine, so the colour test uses stills synthesised
    to the measured on-screen colours (the window 23.8 from the classic Inventory, 2.1 before)."""

    def test_1272_the_blueprints_window_over_objectives_passes_the_overlap_check_and_fails_the_colour(self):
        # no Inventory window open here: two open windows over each other are the Window overlaps line's (WindowCheckTest)
        code, out = Cmd.run(hud(inventory=False), hud(blueprint_backdrop=True, inventory=False), closed=hud(inventory=False),
                            extra=["--touched", "BlueprintPanelChild"])
        self.assertEqual(code, 1)
        self.assertIn("0 new, 0 kept", the_line(out, "Overlaps"))
        self.assertIn("BlueprintPanelChild  x  ObjectivesPanel", out)
        self.assertNotIn("NEW: ", out)
        self.assertIn("ALLOWED: GamePanels/BlueprintPanelChild  x  Objectives card", out)
        self.assertIn("0 under the HUD, 0 not clickable, 0 cut off by the screen edge, HUD restored on close: yes",
                      the_line(out, "Opened panels"))
        self.assertIn("STYLE: ", out)       # the colour is what fails
        self.assertNotIn("DRIFT: ", out)

    def test_1272_still_fails_the_colour_by_delta_e_on_screen(self):
        classic_rgb, window_rgb = (48, 70, 100), (13, 23, 36)   # the classic Inventory; #0D1724 under the window's 0.98 alpha
        try:
            from PIL import Image
        except ImportError:                  # CI's python may lack Pillow: stand in for the screenshot sampling
            Image = None
        with tempfile.TemporaryDirectory() as tmp:
            classic, window = Path(tmp) / "classic.png", Path(tmp) / "after.png"
            real_fills = ul.fills
            if Image:
                Image.new("RGB", (1280, 800), classic_rgb).save(classic)
                Image.new("RGB", (1280, 800), window_rgb).save(window)
            else:
                ul.fills = lambda shot, rect: [classic_rgb if str(shot).endswith("classic.png") else window_rgb]
            try:
                code, out = Cmd.run(hud(), hud(blueprint_backdrop=True), closed=hud(),
                                    extra=["--touched", "BlueprintPanelChild", "--shot", str(window), "--ref-shot", str(classic)])
            finally:
                ul.fills = real_fills
        self.assertEqual(code, 1)
        self.assertRegex(the_line(out, "Style"), r"delta E 23\.\d \(on screen\)")
        self.assertIn("0 new, 0 kept", the_line(out, "Overlaps"))

    def test_1272_with_the_classic_look_would_have_passed(self):
        # clear of the Inventory window (two open windows over each other are the Window overlaps line's: WindowCheckTest)
        code, out = Cmd.run(hud(), hud(window_rect=[800, 68, 1260, 444]), closed=hud(), extra=["--touched", "BlueprintPanelChild"])
        self.assertEqual(code, 0, out)

    def test_1264_the_minimap_buttons_drift_still_fails(self):
        code, out = Cmd.run(hud(quick_x0=968), hud(quick_x0=946), closed=hud(quick_x0=946))
        self.assertEqual(code, 1)
        self.assertIn("DRIFT: bottom-right HUD: QuickButtons's left edge moved -22 px", out)
        self.assertIn("max drift 22 px", the_line(out, "Alignment"))


class ClusterTest(unittest.TestCase):
    SPEC = {"clusters": [{"name": "bottom-right HUD", "anchor": "MinimapParent",
                          "members": ["QuickButtons", "OptionToggles", "Hotbars"]}]}

    def test_buttons_moving_off_the_minimap_drift(self):
        before = ul.cluster_edges(hud(quick_x0=968), self.SPEC)
        after = ul.cluster_edges(hud(quick_x0=946), self.SPEC)
        worst, lines = ul.drift(before, after, 2.0)
        self.assertEqual(worst, 22)
        self.assertTrue(any("QuickButtons's left edge moved -22 px" in l for l in lines), lines)

    def test_a_pixel_is_within_tolerance(self):
        worst, lines = ul.drift(ul.cluster_edges(hud(quick_x0=946), self.SPEC),
                                ul.cluster_edges(hud(quick_x0=947), self.SPEC), 2.0)
        self.assertEqual((worst, lines), (1, []))

    def test_a_tour_log_gives_rects_for_built_players(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "tour.txt"
            log.write_text("  12.00    -> InGameScene/UI Canvas/GamePanels/MinimapParent active True screen x 996..1268 "
                           "y 8..280 of 1280x800\n", encoding="utf-8")
            census = ul.load(log)
            self.assertEqual(census["elements"][0]["rect"], [996.0, 520.0, 1268.0, 792.0])


class StyleTest(unittest.TestCase):
    def test_1272s_backdrop_is_new_flat_and_far_from_the_classic_panel(self):
        summaries, failures = ul.style(hud(), hud(blueprint_backdrop=True), "InventoryPanel")
        self.assertTrue(any("SolidBackdrop (new)" in s for s in summaries), summaries)
        self.assertTrue(any("art 'flat fill' vs 'background-main'" in f for f in failures), failures)

    def test_a_touched_panel_is_checked_even_unchanged_and_the_same_look_passes(self):
        summaries, failures = ul.style(hud(), hud(), "InventoryPanel", touched_fragments=["InventoryPanel"])
        self.assertEqual(failures, [])
        summaries, failures = ul.style(hud(), hud(), "InventoryPanel")
        self.assertEqual((summaries, failures), (["no panel changed colour, alpha or art"], []))

    def test_a_touched_panel_is_compared_with_its_own_look_before(self):
        # w1418: the alert tooltip as its own reference ("Style: nothing checked" until then).
        summaries, failures = ul.style(hud(), hud(), "InventoryPanel", touched_fragments=["InventoryPanel"])
        self.assertTrue(any("InvAndCraft/InventoryPanel (touched) vs" in s and "delta E 0.0" in s for s in summaries), summaries)
        self.assertEqual(failures, [])
        after = hud()
        after["elements"] = [dict(e, color="#0D1724FF") if e["path"].endswith("InventoryPanel") else e for e in after["elements"]]
        _, failures = ul.style(hud(), after, "InventoryPanel", touched_fragments=["InventoryPanel"])
        self.assertTrue(any("delta E" in f for f in failures), failures)
        summaries, _ = ul.style(None, hud(), "InventoryPanel", touched_fragments=["InventoryPanel"])
        self.assertEqual(summaries, [])

    def test_a_missing_reference_panel_is_named_on_the_style_line(self):
        # w5048: `--touched UpgradeTool` with no classic twin open printed "Style: nothing checked" and hid the failure.
        _, out = Cmd.run(hud(), hud(), extra=["--touched", "InventoryPanel", "--ref", "NoSuchPanel"])
        line = the_line(out, "Style")
        self.assertIn("no reference panel matching 'NoSuchPanel'", line)
        self.assertNotIn("nothing checked", line)

    def test_an_animated_element_is_listed_not_measured(self):
        # w4288: a glow that pulses on the clock is caught at another phase in each still (PR #3665, delta E 44.8).
        after = hud()
        after["elements"] = [dict(e, color="#0D1724FF") if e["path"].endswith("InventoryPanel") else e for e in after["elements"]]
        _, failures = ul.style(hud(), after, "InventoryPanel", touched_fragments=["InventoryPanel"])
        self.assertTrue(failures)
        summaries, failures = ul.style(hud(), after, "InventoryPanel", touched_fragments=["InventoryPanel"],
                                       animated=["InvAndCraft/InventoryPanel"])
        self.assertEqual(failures, [])
        self.assertTrue(any("animated" in s and "not measured" in s for s in summaries), summaries)

    def test_a_touched_switch_pairs_with_its_own_window_not_a_same_named_one(self):
        # w4223: the Cargo Hold window and the Player Inventory each hold SortButton/AutoSortCheckbox/Switch, one on
        # (green) and one off (grey); `short()` prints both as the same three names, which read like a suffix pairing.
        # The pairing is by full path, with --ref naming the reference only for a panel that is not touched.
        def two(cargo="#3DB54AFF", mini="#7F7F7FFF"):
            c = hud(inventory=False)
            c["elements"] += [
                el("MiniInventory/InventoryPanel/SortButton/AutoSortCheckbox/Switch", [700, 300, 725, 317], color=mini),
                el("CargoEntityPanel/MainPanel/Content/CargoHoldPanel/SortButton/AutoSortCheckbox/Switch",
                   [17, 351, 42, 368], color=cargo)]
            return c
        for ref in ("MiniInventory", "CargoEntityPanel"):
            summaries, failures = ul.style(two(), two(), ref, touched_fragments=["CargoEntityPanel"])
            line = next(s for s in summaries if s.startswith("SortButton/AutoSortCheckbox/Switch (touched)"))
            self.assertIn("delta E 0.0 (tint)", line, (ref, summaries))
            self.assertEqual(failures, [], ref)
            # the Cargo Hold's own switch turned off does fail
            _, failures = ul.style(two(), two(cargo="#7F7F7FFF"), ref, touched_fragments=["CargoEntityPanel"])
            self.assertTrue(any("delta E" in f for f in failures), (ref, failures))

    def test_a_touched_small_panel_is_measured_against_its_own_look(self):
        # w3050: the craft queue's slots are each under 2 % of the screen, so `--touched CraftQueuePanels` said "no
        # --touched panel is open", and `--ref CraftQueuePanels` found no reference.
        def queue(*icons):
            # one 40x40 slot and its item icons; clones share a path, so the census keeps the last icon drawn
            c = hud()
            c["elements"] += [el("CraftQueuePanels/Content/CraftButton(Clone)/Panel", [10, 700, 50, 740], sprite="icon-button")]
            c["elements"] += [el("CraftQueuePanels/Content/CraftButton(Clone)/Icon", [14 + 50 * i, 704, 46 + 50 * i, 736],
                                 sprite=icon) for i, icon in enumerate(icons)]
            return c
        # the queue's items came in another order: the last icon differs, but the before census draws it there too
        summaries, failures = ul.style(queue("Gear", "Plate"), queue("Plate", "Gear"), "CraftQueuePanels",
                                       touched_fragments=["CraftQueuePanels"])
        self.assertTrue(any("CraftButton(Clone)/Panel (touched) vs Content/CraftButton(Clone)/Panel: delta E 0.0" in s
                            for s in summaries), summaries)
        self.assertTrue(any("drawn at this path before too: content" in s for s in summaries), summaries)
        self.assertEqual(failures, [])
        # art the before census never drew at that path is a new look
        _, failures = ul.style(queue("Wire"), queue("Gear"), "CraftQueuePanels", touched_fragments=["CraftQueuePanels"])
        self.assertTrue(any("art 'Gear' vs 'Wire'" in f for f in failures), failures)

    W3585 = Path(__file__).resolve().parent / "fixtures" / "w3585-planner-pills-{}.json"

    def planner(self, side, tint_chosen=False):
        """w3315's production planner at 1280x800 (master f7a0996c before, the graph branch after), cut to its pills.
        With tint_chosen, a pill with its ChosenMark inside reads #2E8FA6 and the others #1A3A5C, as on screen."""
        census = json.loads(Path(str(self.W3585).format(side)).read_text(encoding="utf-8"))
        if tint_chosen:
            marks = [e["rect"] for e in census["elements"] if e["path"].endswith("Pill/ChosenMark")]
            for e in census["elements"]:
                if e["path"].endswith("Pill/Panel"):
                    chosen = any(ul.area(ul.inter(e["rect"], m)) > 0 for m in marks)
                    e["color"] = "#2E8FA6FF" if chosen else "#1A3A5CFF"
        return census

    def test_same_path_pills_are_matched_by_where_they_stand(self):
        # w3585: the Units and Recipes switches are each pills at one path, one chosen and one not, and the censuses
        # list them in another order; matched by path the chosen pill on the branch met the unchosen one on master
        # (delta E 27.8 on screen for the same pills in the same states).
        summaries, failures = ul.style(self.planner("before", True), self.planner("after", True),
                                       "ProductionPlannerPanel", touched_fragments=["ProductionPlannerPanel"])
        pills = [s for s in summaries if "Pill/Panel" in s and "no twin" not in s]
        self.assertEqual(len(pills), 7, summaries)
        self.assertTrue(all("delta E 0.0" in s for s in pills), pills)
        self.assertEqual(failures, [])

    def test_a_new_pill_with_no_twin_before_is_named_not_failed(self):
        # w3585: the new Table/Graph switch was measured against the whole window's fill (delta E 36.7, its chosen
        # mark 79.1), which failed the Style line unless it carried an 'intended' quote.
        summaries, failures = ul.style(self.planner("before"), self.planner("after"), "ProductionPlannerPanel",
                                       touched_fragments=["ProductionPlannerPanel"])
        new = [s for s in summaries if s.startswith("View/Pill/")]
        self.assertEqual(sorted(new), ["View/Pill/ChosenMark (touched): new, no twin before, not measured"] +
                         ["View/Pill/Panel (touched): new, no twin before, not measured"] * 2)
        self.assertEqual(failures, [])

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "needs Pillow (the CI runner has none)")
    def test_the_planner_pills_read_the_same_on_screen(self):
        shots = str(self.W3585).replace(".json", ".png")
        summaries, failures = ul.style(self.planner("before"), self.planner("after"), "ProductionPlannerPanel",
                                       shot=shots.format("after"), ref_shot=shots.format("before"),
                                       touched_fragments=["ProductionPlannerPanel"])
        for group in ("Units", "Recipes"):
            mine = [s for s in summaries if s.startswith(f"{group}/Pill/Panel")]
            self.assertTrue(mine and all("delta E 0.0 (on screen)" in s for s in mine), summaries)
        self.assertEqual(failures, [])

    W4412 = Path(__file__).resolve().parent / "fixtures" / "w4412-station-grid-1920-classic-big-grid-power-{}.json"

    def station_grid(self, side):
        """The Station Grid window at 1920x1080 classic, big-grid-power, built in w4475 on the shape of w4412's
        censuses (paths from StationGridTable.cs RowView.Create; the real censuses stayed on biscuit and the portal's
        review folder, out of reach of the fixing machine): before, 9 of 11 rows and "+2 more"; after, the window 16 px taller
        and all 11 rows, Radiator and Spawner Chest added inside their groups, so every row below them moved down."""
        return json.loads(Path(str(self.W4412).format(side)).read_text(encoding="utf-8"))

    def test_pooled_rows_pair_by_their_name_when_the_list_shows_more(self):
        # w4412: PR #3713's Style line read Rows/Row/Group delta E 33.7/13.8/50.3 for strips whose colour had not
        # changed: pairing by place met each row with the one that stood there before the list grew.
        summaries, failures = ul.style(self.station_grid("before"), self.station_grid("after"),
                                       "StationGridEntityPanel/MainPanel", touched_fragments=["StationGridEntityPanel"])
        self.assertEqual(failures, [])
        strips = [s for s in summaries if s.startswith("Rows/Row/Group")]
        self.assertEqual(len(strips), 11, summaries)
        self.assertEqual(sum("delta E 0.0 (tint)" in s for s in strips), 9, strips)
        new = sorted(s for s in strips if "not shown before" in s)
        self.assertEqual(new, ["Rows/Row/Group (touched): row 'Radiator' not shown before, not measured",
                               "Rows/Row/Group (touched): row 'Spawner Chest' not shown before, not measured"])

    def test_a_row_that_changed_colour_is_still_caught_when_the_list_shows_more(self):
        after = self.station_grid("after")
        name_y = next(e["rect"][1] for e in after["elements"] if e.get("text") == "Turret")
        for e in after["elements"]:
            if e["path"].endswith("Rows/Row/Group") and e["rect"][1] < name_y < e["rect"][3]:
                e["color"] = "#00FF00FF"
        summaries, failures = ul.style(self.station_grid("before"), after, "StationGridEntityPanel/MainPanel",
                                       touched_fragments=["StationGridEntityPanel"])
        self.assertEqual(len([f for f in failures if f.startswith("Rows/Row/Group")]), 1, failures)

    def test_rows_with_shared_or_missing_names_still_pair_by_place(self):
        for drop in (("Row/NameArea/Name",), ("Row/NameArea/Name", "Row/Count")):
            before, after = self.station_grid("before"), self.station_grid("after")
            for c in (before, after):
                c["elements"] = [e for e in c["elements"] if not e["path"].endswith(drop)]
            row = next(e for e in after["elements"] if e["path"].endswith("Rows/Row"))
            # Without the Name text a row's first text is its count, "x1" on every row: shared, so not a name to pair by.
            self.assertEqual(ul.row_name(row, after), "x1" if len(drop) == 1 else None)
            summaries, _ = ul.style(before, after, "StationGridEntityPanel/MainPanel",
                                    touched_fragments=["StationGridEntityPanel"])
            self.assertFalse(any("not shown before" in s for s in summaries), summaries)

    W3919 = Path(__file__).resolve().parent / "fixtures" / "w3919-connector-pills-1280-classic-{}.json"

    def connector(self, side, tint_chosen=False):
        """w3919's Connector window at 1280x800 classic, the Circuit tab on Filter when true with Ice (after: e-list on
        1b028de6e1; before: b-circuit on master 453f047d85), cut to the window and cropped to (0,150)-(680,610) of the
        screen. The window moved from 208,156 to 3,208 between them, and each census lists its pills in another order.
        With tint_chosen, a pill with its ChosenMark inside reads #2E8FA6 and the others #1A3A5C, as on screen."""
        census = json.loads(Path(str(self.W3919).format(side)).read_text(encoding="utf-8"))
        if tint_chosen:
            marks = [e["rect"] for e in census["elements"] if e["path"].endswith("Pill/ChosenMark")]
            for e in census["elements"]:
                if e["path"].endswith("Pill/Panel"):
                    chosen = any(ul.area(ul.inter(e["rect"], m)) > 0 for m in marks)
                    e["color"] = "#2E8FA6FF" if chosen else "#1A3A5CFF"
        return census

    def test_clones_in_a_moved_window_pair_by_their_place_in_it(self):
        # w3919: the window moved 204 px left and 52 px down, and pairing by screen overlap met each chosen pill of
        # FilterRow and ActionPills2 with the unchosen one before (delta E 27.8 on screen for the same tint and art).
        summaries, failures = ul.style(self.connector("before", True), self.connector("after", True),
                                       "FilterEntityPanel/MainPanel", touched_fragments=["FilterEntityPanel"])
        pills = [s for s in summaries if s.startswith(("FilterRow/Pill/Panel", "ActionPills2/Pill/Panel"))]
        self.assertEqual(len(pills), 4, summaries)
        self.assertTrue(all("delta E 0.0 (tint)" in s for s in pills), pills)
        self.assertEqual(failures, [])

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "needs Pillow (the CI runner has none)")
    def test_the_connector_pills_read_the_same_on_screen_after_the_window_moved(self):
        # w3919's own run: PR #3555's Style line read delta E 27.8 at 1280x800 classic; the same art and tint read 0.0.
        shots = str(self.W3919).replace(".json", ".png")
        summaries, failures = ul.style(self.connector("before"), self.connector("after"), "FilterEntityPanel/MainPanel",
                                       shot=shots.format("after"), ref_shot=shots.format("before"),
                                       touched_fragments=["FilterEntityPanel"])
        pills = [s for s in summaries if s.startswith(("FilterRow/Pill/Panel", "ActionPills2/Pill/Panel"))]
        self.assertEqual(len(pills), 4, summaries)
        self.assertTrue(all("delta E 0.0 (on screen)" in s for s in pills), pills)
        self.assertEqual(failures, [])

    @staticmethod
    def moved_pills(x0, y0, chosen_first, pills=2, sibling=False):
        """A window at x0,y0 with a row of `pills` clones at one path, the first chosen (teal), listed chosen first or
        last."""
        row = []
        for i in range(pills):
            extra = {"sibling": f"0/{i}"} if sibling else {}
            row.append(el("Window/Row/Pill/Panel", [x0 + 10 + 90 * i, y0 + 40, x0 + 90 + 90 * i, y0 + 64],
                          color="#2E8FA6FF" if i == 0 else "#1A3A5CFF", sprite="pill", **extra))
        row = row if chosen_first else row[::-1]
        return {"screen": [1280, 800], "elements": [el("Window", [x0, y0, x0 + 400, y0 + 300], color="#0D1724FF")] + row}

    def test_two_same_path_clones_pair_by_rank_when_the_window_moves(self):
        # The after window sits 200 px left and 60 px down, so neither pill overlaps a pill before and both are
        # nearest the before's chosen one; the lists are in opposite orders too.
        summaries, failures = ul.style(self.moved_pills(300, 100, True), self.moved_pills(100, 160, False), "Window",
                                       touched_fragments=["Window/Row"])
        pills = [s for s in summaries if s.startswith("Row/Pill/Panel")]
        self.assertEqual(len(pills), 2, summaries)
        self.assertTrue(all("delta E 0.0 (tint)" in s for s in pills), pills)
        self.assertEqual(failures, [])

    def test_a_clone_count_change_pairs_by_place_in_the_window(self):
        # Three pills before and two after: no rank pairing, so each pairs with the pill at its place in the window.
        summaries, failures = ul.style(self.moved_pills(300, 100, True, pills=3), self.moved_pills(100, 160, False),
                                       "Window", touched_fragments=["Window/Row"])
        pills = [s for s in summaries if s.startswith("Row/Pill/Panel")]
        self.assertEqual(len(pills), 2, summaries)
        self.assertTrue(all("delta E 0.0 (tint)" in s for s in pills), pills)
        self.assertEqual(failures, [])

    def test_a_sibling_index_pairs_clones_first(self):
        before, after = self.moved_pills(300, 100, True, sibling=True), self.moved_pills(100, 160, False, sibling=True)
        teal = next(e for e in after["elements"] if e.get("sibling") == "0/0")
        mine = [e for e in after["elements"] if e["path"].endswith("Row/Pill/Panel")]
        cands = [e for e in before["elements"] if e["path"].endswith("Row/Pill/Panel")]
        self.assertEqual(ul.twin(teal, cands, mine, after, before)["sibling"], "0/0")

    def test_tint_colour_and_alpha_on_the_same_art(self):
        after = hud()
        after["elements"].append(el("BlueprintPanelChild", [392, 68, 850, 444], color="#0D1724FF", alpha=0.98))
        before = hud()
        before["elements"].append(el("BlueprintPanelChild", [392, 68, 850, 444], alpha=0.5))
        _, failures = ul.style(before, after, "InventoryPanel")
        self.assertTrue(any("delta E" in f for f in failures), failures)


def station_info(x0, y0, w=163, h=121):
    """The Station Info box (GamePanels/BuildInfoPanel) with a frame and two rows, at (x0, y0)."""
    return [el("BuildInfoPanel/Parent", [x0, y0, x0 + w, y0 + h], alpha=0.39),
            el("BuildInfoPanel/Parent/Title", [x0 + 8, y0 + 4, x0 + 90, y0 + 20], kind="TextMeshProUGUI"),
            el("BuildInfoPanel/Parent/Rows/Row/Label", [x0 + 8, y0 + 24, x0 + 70, y0 + 40], kind="TextMeshProUGUI"),
            el("BuildInfoPanel/Parent/Rows/Row/Label", [x0 + 8, y0 + 44, x0 + 70, y0 + 60], kind="TextMeshProUGUI")]


class MovedTest(unittest.TestCase):
    """w826: #1282 moved the Station Info box from above the ability row to the top left on every screen, and put the
    objectives card under the Station strip; Ben: "why is station info at the top left? i didnt tell you to move that"
    and "you did more with the overall layout than i wanted". Every move is listed, one line per object that moved."""

    def census(self, *extra):
        base = hud()
        base["elements"] += [e for group in extra for e in group]
        return base

    def test_nothing_moved_is_zero(self):
        result = ul.moves(self.census(station_info(558, 515)), self.census(station_info(558, 515)))
        self.assertEqual((result["moved"], result["gone"]), ([], []))

    def test_an_animated_element_whose_box_changes_is_not_a_move(self):
        """w6592: the joining screen's spinner turns every frame (JoinConnectingPanel.cs:61), so its drawn box was 25 x 17
        px off in the after still and read as a move nobody asked for."""
        spin = lambda w, h: [el("Joining/Content/Spinner", [600, 400, 600 + w, 400 + h])]
        before, after = self.census(spin(40, 60)), self.census(spin(65, 43))
        self.assertEqual(len(ul.moves(before, after)["moved"]), 1)
        self.assertEqual(ul.moves(before, after, animated=["Content/Spinner"])["moved"], [])

    def test_a_box_that_moved_as_a_whole_is_one_line_at_its_object(self):
        result = ul.moves(self.census(station_info(558, 515)), self.census(station_info(540, 62)))
        self.assertEqual([u["path"] for u in result["moved"]], [f"{GP}/BuildInfoPanel"])
        self.assertEqual([u["path"] for u in result["moved"][0]["parts"]], [f"{GP}/BuildInfoPanel"])
        self.assertEqual(result["moved"][0]["elements"], 4)
        line = ul.describe_move(result["moved"][0])
        self.assertEqual(line, "x -18, y -453 px (was 558,515 163x121, now 540,62 163x121)")

    def test_a_move_under_the_tolerance_is_not_listed_and_a_box_that_grew_says_so(self):
        self.assertEqual(ul.moves(self.census(station_info(558, 515)), self.census(station_info(561, 517)))["moved"], [])
        grown = ul.moves(self.census(station_info(558, 515)), self.census(station_info(558, 515, w=260)))
        self.assertEqual([u["path"] for u in grown["moved"]], [f"{GP}/BuildInfoPanel"])
        self.assertEqual([u["path"] for u in grown["moved"][0]["parts"]], [f"{GP}/BuildInfoPanel/Parent"])
        self.assertIn("x +48, y +0 px, size +97 x +0 px", ul.describe_move(grown["moved"][0]))

    def test_a_world_marker_that_left_the_screen_is_not_gone(self):
        # w7922: a ship's name tag follows its ship; the after tour's ship stood elsewhere, so the tag read as gone
        tag = [el("PlayerNameTagController/NameTag0", [600, 380, 690, 412])]
        result = ul.moves(self.census(tag), self.census(), markers=["PlayerNameTagController/NameTag*"])
        self.assertEqual(result["gone"], [])
        self.assertEqual(result["markers_gone"], [f"{GP}/PlayerNameTagController"])
        lines = ul.moved_lines([result], 4.0, "test")
        self.assertTrue(lines[0].startswith("Moved: 0 element move(s)"), lines[0])
        self.assertTrue(any("world marker at" in s and "PlayerNameTagController" in s for s in lines[1:]), lines)
        # without the list it is gone like any other element
        self.assertEqual(ul.moves(self.census(tag), self.census())["gone"], [f"{GP}/PlayerNameTagController"])

    def test_a_world_marker_is_listed_apart_not_counted(self):
        # w3263: the map search's rings follow the map camera and pulse; at another phase they read as moves nobody asked for
        rings = lambda r: [el("MapSearchRings/Ring/Pulse", [600 - r, 700 - r, 600 + r, 700 + r])]
        result = ul.moves(self.census(rings(49)), self.census(rings(33)), markers=["GamePanels/MapSearchRings"])
        self.assertEqual(result["moved"], [])
        self.assertEqual([u["path"] for u in result["markers"]], [f"{GP}/MapSearchRings"])
        lines = ul.moved_lines([result], 4.0, "test")
        self.assertTrue(lines[0].startswith("Moved: 0 element move(s)"), lines[0])
        self.assertTrue(any("world marker at" in s and "MapSearchRings" in s for s in lines[1:]), lines)
        # without the list it is a move like any other
        self.assertEqual([u["path"] for u in ul.moves(self.census(rings(49)), self.census(rings(33)))["moved"]],
                         [f"{GP}/MapSearchRings"])

    def test_the_rest_of_the_hud_is_not_blamed_for_one_move(self):
        before = self.census(station_info(558, 515))
        after = self.census(station_info(540, 62))
        names = {u["path"] for u in ul.moves(before, after)["moved"]}
        self.assertFalse(any("ObjectivesPanel" in n or "ActionBarParent" in n for n in names), names)

    def test_a_live_bar_whose_fill_follows_its_value_is_not_a_move(self):
        # w1627: a production bar's Fill Area is as wide as its value; two moments of the same screen are no move.
        def bar(fill_w):
            panel = f"{GP}/DysonSegmentPanel/Parent/Content/Production/Slider"
            return [el(panel, [924, 120, 1124, 132]), el(f"{panel}/Fill Area", [930, 120, 930 + fill_w, 132]),
                    el(f"{panel}/Fill Area/Fill", [930, 120, 930 + fill_w, 132], sprite="UISprite")]
        result = ul.moves(self.census(station_info(558, 515), bar(160)), self.census(station_info(558, 515), bar(54)))
        self.assertEqual(result["moved"], [])
        moved = ul.moves(self.census(station_info(558, 515), bar(160)), self.census(station_info(540, 62), bar(54)))
        self.assertEqual([u["path"] for u in moved["moved"]], [f"{GP}/BuildInfoPanel"], "a real move is still listed")

    def test_two_objects_that_moved_differently_are_two_lines(self):
        # w722/w723: the objectives card went down under the strip while the box went to the top left.
        before = self.census(station_info(558, 515))
        after = self.census(station_info(540, 62))
        for e in after["elements"]:
            if "ObjectivesPanel" in e["path"]:
                e["rect"] = [e["rect"][0], e["rect"][1] + 69, e["rect"][2], e["rect"][3] + 69]
        names = sorted(ul.under_canvas(u["path"]) for u in ul.moves(before, after)["moved"])
        self.assertEqual(names, ["GamePanels/BuildInfoPanel", "GamePanels/ObjectivesPanel"])

    def test_a_hidden_block_is_gone_and_a_new_one_is_not_counted(self):
        before = self.census(station_info(558, 515))
        after = self.census([el("NewThing/Icon", [10, 10, 40, 40])])
        result = ul.moves(before, after)
        self.assertEqual(result["gone"], [f"{GP}/BuildInfoPanel"])
        self.assertEqual(result["new"], [f"{GP}/NewThing"])
        lines = ul.moved_lines([result], 4, "test")
        self.assertTrue(lines[0].startswith("Moved: 1 element move(s) over 4 px at 1280x800"))
        self.assertIn("GamePanels/BuildInfoPanel: gone from the screen: mark: ?", lines[1])

    def test_a_mask_only_stencil_quad_is_never_gone(self):
        # w9973: the marker clip's stencil quads draw no colour (maskOnly) and follow each open window; `moves` listed
        # 13 of them "gone from the screen" between two sessions of the same screen.
        before = self.census(station_info(558, 515) + [dict(el("MarkerClipErase/Quad0", [0, 0, 1280, 800]), maskOnly=True),
                                                       dict(el("MarkerClipWrite/Quad1", [300, 200, 600, 500]), maskOnly=True)])
        after = self.census(station_info(558, 515))
        result = ul.moves(before, after)
        self.assertEqual((result["gone"], result["moved"]), ([], []))

    def test_a_block_moved_under_another_parent_in_the_same_place_is_not_gone(self):
        # w1487: the map's arrow went from the canvas root to under GamePanels, so the windows draw over it.
        root = "InGameScene/UI Canvas"
        arrow = [dict(path=f"{root}/PointingArrow(Clone)/MapArrowGlyph", kind="Image", rect=[880, 267, 1105, 413],
                      color="#FFFFFFFF", alpha=1.0, sprite="arrow", raycast=False, visible=[880, 267, 1105, 413]),
                 dict(path=f"{root}/PointingArrow(Clone)/MapArrowGlyph/MapArrowDistance/Text", kind="TextMeshProUGUI",
                      rect=[948, 383, 1020, 401], color="#FFFFFFFF", alpha=1.0, sprite="", raycast=False,
                      visible=[948, 383, 1020, 401])]
        moved_under = [dict(e, path=e["path"].replace(f"{root}/", f"{GP}/")) for e in arrow]
        result = ul.moves(self.census(arrow), self.census(moved_under))
        self.assertEqual((result["gone"], result["new"]), ([], []))
        self.assertEqual(len(result["reparented"]), 1)
        lines = ul.moved_lines([result], 4, "test")
        self.assertTrue(lines[0].startswith("Moved: 0 element move(s)"), lines[0])
        self.assertIn("reparented", lines[1])
        # Under another parent and somewhere else: gone, as before.
        elsewhere = [dict(e, rect=[r + 300 for r in e["rect"]]) for e in moved_under]
        self.assertEqual(len(ul.moves(self.census(arrow), self.census(elsewhere))["gone"]), 1)

    def test_unnamed_siblings_are_paired_in_reading_order(self):
        # The two Row/Label texts share a path; a census lists them in any order.
        before, after = self.census(station_info(558, 515)), self.census(station_info(558, 515))
        after["elements"].reverse()
        self.assertEqual(ul.moves(before, after)["moved"], [])

    def test_moves_prints_one_line_over_both_sizes(self):
        import contextlib
        import io
        big = {"screen": [1920, 1080], "elements": station_info(873, 777)}
        big_after = {"screen": [1920, 1080], "elements": station_info(683, 64)}
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, census in (("b1", big), ("a1", big_after), ("b2", self.census(station_info(558, 515))),
                                 ("a2", self.census(station_info(540, 62)))):
                path = Path(tmp) / f"{name}.json"
                path.write_text(json.dumps(census), encoding="utf-8")
                paths.append(str(path))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ul.main(["moves", "--pair", paths[0], paths[1], "--pair", paths[2], paths[3]])
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn("Moved: 2 element move(s) over 4 px at 1920x1080 undocked, 1280x800 undocked", text)
        self.assertIn("- 1920x1080 undocked GamePanels/BuildInfoPanel: x -190, y -713 px", text)
        self.assertIn("- 1280x800 undocked GamePanels/BuildInfoPanel: x -18, y -453 px", text)


class RecordedMoveTest(unittest.TestCase):
    """w826, MEASURED: editor censuses of develop before #1282 (4762a5bc3) and with it (102e46bed), the classic layout, a
    new game with the tutorial objectives and a selected station (tests/fixtures/w826-1282-*.json). #1282 was the Deck's
    classic layout (w723); Ben had asked for "a new place for Station Info hover panel thing ... in the steam deck ui",
    and it moved the box from above the ability row to the top left on the desktop too. Ben, 2026-10-10: "why is
    station info at the top left? i didnt tell you to move that"."""

    def pair(self, size):
        fixtures = HERE / "fixtures"
        return (ul.load(fixtures / f"w826-1282-before-{size}.json"), ul.load(fixtures / f"w826-1282-after-{size}.json"))

    def test_the_station_info_move_is_listed_at_both_sizes_and_the_unchanged_hud_is_not(self):
        for size, shift in (("1920", "x -312, y -736 px, size +201 x -37 px"), ("1280", "x -30, y -476 px, size +190 x -35 px")):
            result = ul.moves(*self.pair(size))
            names = [ul.under_canvas(b["path"]) for b in result["moved"]]
            self.assertEqual(names[0], "GamePanels/BuildInfoPanel", (size, names))
            self.assertTrue(ul.describe_move(result["moved"][0]).startswith(shift), ul.describe_move(result["moved"][0]))
            for steady in ("GamePanels/ActionBarParent", "GamePanels/MinimapParent", "GamePanels/QuickButtons",
                           "GamePanels/ObjectivesPanel", "GamePanels/TopInfoPanel"):
                self.assertNotIn(steady, names)
            self.assertEqual(result["gone"], [])

    def test_the_census_against_itself_moves_nothing(self):
        before, _ = self.pair("1920")
        self.assertEqual(ul.moves(before, before)["moved"], [])


class PinTest(unittest.TestCase):
    """w894: the places Ben fixed himself (hud-pins.json), checked in every census whatever the PR's parent showed. The
    dock had stacked Station Info and the building hover card top left since w772 (0068ccf9b), so every before/after
    diff after it saw them "unmoved" there. Ben, 2026-10-10: "it seems like you keep moving it to the top on the deck. I
    don't want that" and "put it back over the minimap, stop moving panels around that I don't ask you to move around".
    MEASURED: editor censuses of develop 9798f308c (tests/fixtures/w894-develop-*.json)."""

    SPEC = json.loads(ul.default_pins().read_text(encoding="utf-8"))

    def verdicts(self, name):
        census = ul.load(HERE / "fixtures" / name)
        # These censuses have no "features" (every toggle off), so the inventory rail's pins (w2651) are "not applied".
        return {pin["name"]: v for pin in self.SPEC["pins"] for v in [ul.pin_check(census, pin)[0]] if v != "not applied"}

    def test_todays_docked_layout_breaks_station_info_and_the_hover_card(self):
        census = ul.load(HERE / "fixtures" / "w894-develop-1280-docked.json")
        self.assertEqual(ul.layout_of(census), "docked")
        self.assertEqual(self.verdicts("w894-develop-1280-docked.json"),
                         {"Station Info": "broken", "building hover card": "broken", "Player Inventory": "ok"})

    def test_the_w894_classic_layout_keeps_every_pin_but_the_old_station_info_place(self):
        # w2920 moved Station Info from above the ability row to the bottom-left corner, so these w894 censuses (2026-10)
        # now break its pin and keep every other one.
        for name in ("w894-develop-1920-classic.json", "w894-develop-1280-classic.json"):
            self.assertEqual(ul.layout_of(ul.load(HERE / "fixtures" / name)), "undocked")
            got = self.verdicts(name)
            self.assertEqual(got.pop("Station Info"), "broken", name)
            self.assertEqual(set(got.values()), {"ok"}, name)

    def test_1282_broke_the_station_info_pin_and_its_parent_kept_it(self):
        self.assertEqual(self.verdicts("w826-1282-after-1920.json")["Station Info"], "broken")
        # Its parent's place, centred above the ability row, held until w2920 put the card in the bottom-left corner.
        self.assertEqual(self.verdicts("w826-1282-before-1920.json")["Station Info"], "broken")
        self.assertIn("bottom-left corner", self.SPEC["pins"][0]["where"])

    def test_the_inventory_against_the_left_edge_is_broken(self):
        census = hud()
        census["elements"].append(el("MiniInventory/Content", [6, 300, 470, 560]))
        pin = next(p for p in self.SPEC["pins"] if p["name"] == "Player Inventory")
        self.assertEqual(ul.pin_check(census, pin)[0], "broken")
        census["elements"][-1].update(rect=[60, 300, 524, 560], visible=[60, 300, 524, 560])
        self.assertEqual(ul.pin_check(census, pin)[0], "ok")

    def test_a_pin_not_on_screen_is_not_shown_and_the_command_fails_on_a_broken_one(self):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ul.main(["pins", str(HERE / "fixtures" / "w894-develop-1920-classic.json"),
                            str(HERE / "fixtures" / "w894-develop-1280-docked.json")])
        text = out.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("Pinned: 8 pin(s) in 2 census(es) (1920x1080 undocked, 1280x800 docked): 3 broken, 0 not shown, "
                      "10 not applied", text)
        self.assertIn("BROKEN 1920x1080 undocked (w894-develop-1920-classic.json): Station Info", text)
        self.assertIn("BROKEN 1280x800 docked (w894-develop-1280-docked.json): Station Info", text)
        self.assertIn("BROKEN 1280x800 docked (w894-develop-1280-docked.json): building hover card", text)
        self.assertEqual(ul.pin_check(hud(), self.SPEC["pins"][0])[0], "not shown")

    def test_since_w2920_station_info_stands_left_of_the_station_controls(self):
        """w2580 (FinalFactory #2995) stood the Station Info card on top of the station controls; w2920 put it in the
        bottom-left corner with the controls just right of it, at lothsahn's word ("It should not move up, the station
        movement controls should go to the right of it"). With the controls up the card is measured against them:
        left of them is ok, w2580's place on top of them is broken. Without them (a build before #2995), the old place
        above the ability row still holds."""
        pins = {p["name"]: p for p in self.SPEC["pins"]}
        census = hud()
        census["elements"] += [el("InGameScene/UI Canvas/GamePanels/StationControls", [270, 600, 450, 790]),
                               el("InGameScene/UI Canvas/GamePanels/BuildInfoPanel", [7, 500, 263, 790])]
        self.assertEqual(ul.pin_check(census, pins["Station Info left of the station controls"])[0], "ok")
        verdict, why = ul.pin_check(census, pins["Station Info"])
        self.assertEqual((verdict, why.split(",")[0]), ("ok", "left of StationControls"), "orLeftOf (w2998)")
        census["elements"][-1].update(rect=[270, 400, 526, 592], visible=[270, 400, 526, 592])
        self.assertEqual(ul.pin_check(census, pins["Station Info left of the station controls"])[0], "broken")
        self.assertEqual(ul.pin_check(census, pins["Station Info"])[0], "ok", "the above rule alone passes w2580's place")

    def test_station_info_left_of_the_controls_may_stand_lower_never_higher(self):
        """w2998: orLeftOf, ported from the game's nightly copy (game commits 15309a9b54, 688af855a7): the card left of
        the controls passes with its bottom level with theirs or lower (lifted alone over a hotbar the controls would
        cover), never with it higher, and never further left than maxGap x H."""
        pin = next(p for p in self.SPEC["pins"] if p["name"] == "Station Info")
        census = hud()
        census["elements"] += [el("InGameScene/UI Canvas/GamePanels/StationControls", [270, 600, 450, 760]),
                               el("InGameScene/UI Canvas/GamePanels/BuildInfoPanel", [7, 560, 263, 790])]
        self.assertIn("its bottom 30 px lower", ul.pin_check(census, pin)[1])
        for rect, verdict in (([7, 500, 263, 700], "broken"), ([7, 560, 200, 790], "broken"),
                              ([7, 560, 263, 760], "ok")):
            census["elements"][-1].update(rect=rect, visible=rect)
            self.assertEqual(ul.pin_check(census, pin)[0], verdict, rect)

    def test_station_info_without_the_controls_stays_in_the_bottom_left_corner(self):
        pin = next(p for p in self.SPEC["pins"] if p["name"] == "Station Info")
        census = hud()
        census["elements"].append(el("InGameScene/UI Canvas/GamePanels/BuildInfoPanel", [7, 600, 263, 790]))
        self.assertEqual(ul.pin_check(census, pin)[0], "ok")
        census["elements"][-1].update(rect=[500, 600, 756, 790], visible=[500, 600, 756, 790])
        self.assertEqual(ul.pin_check(census, pin)[0], "broken")

    def test_a_title_screen_census_has_no_hud_pin_and_no_dock(self):
        """w2799: the Mods screen opens only from the title screen (MainMenuPanel.cs:431), where no game runs, so no HUD
        pin can be up and no dock exists: pins said "3 not shown" and the Moved line could never cover 1280x800 docked."""
        import contextlib
        import io
        census = HERE / "fixtures" / "w2799-title-mods-1280.json"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ul.main(["pins", str(census)])
        self.assertEqual(code, 0)
        self.assertIn("(1280x800 title): 0 broken, 0 not shown, 8 on the title screen", out.getvalue())
        loaded = json.loads(census.read_text(encoding="utf-8"))
        self.assertEqual(ul.layout_of(loaded), "title")
        # w3768: a development player's fps counter and the tour's own "layout" key do not make it a game screen.
        loaded["elements"].append(el("PersistentObjects/[Graphy]/FPS/Text", [10, 10, 80, 30]))
        loaded["layout"] = "docked"
        self.assertEqual(ul.layout_of(loaded), "title")
        # w4513: w4451's stencil quad over the whole screen draws no colour (maskOnly), so it is no game element either.
        loaded["elements"].append(dict(el("MarkerClipErase/Quad0", [0, 0, 1280, 800]), maskOnly=True))
        self.assertEqual(ul.layout_of(loaded), "title")
        # w4159: the Workshop upload bar and a confirmation dialog over the Mods window are the title screen's own.
        def at(path, rect):
            return dict(el("x", rect), path=path)
        loaded["elements"].append(at("PersistentObjects/Canvas/LoadingBars/LoadBar/Header", [400, 300, 700, 330]))
        loaded["elements"].append(at("PersistentObjects/Canvas/ConfirmationModalParent(Clone)/Panel", [400, 300, 800, 500]))
        self.assertEqual(ul.layout_of(loaded), "title")
        alone = {"screen": [1280, 800], "elements": [at("PersistentObjects/Canvas/LoadingBars/LoadBar", [400, 300, 700, 360])]}
        self.assertNotEqual(ul.layout_of(alone), "title", "a load bar alone (loading a game) is no title menu")
        loaded["elements"].append(el("PersistentObjects/Canvas/GamePanels/TopInfoPanel", [0, 0, 1280, 40]))
        del loaded["layout"]
        self.assertEqual(ul.layout_of(loaded), "undocked", "a menu over a game lists the HUD too")

    def test_a_hover_card_under_the_docked_window_is_covered_when_another_census_measures_it(self):
        """w2185: the docked layout hides the card while a docked window overlaps its place (HoverCardFit.Covered), so
        a docked census with a building selected (the Player Inventory up) never shows it. MEASURED: the w2185 docked
        1280x800 census, StructuredDock at 751,59 to 1270,322 and no HoverDescription."""
        pin = next(p for p in self.SPEC["pins"] if p["name"] == "building hover card")
        docked = {"screen": [1280, 800], "elements": [el("StructuredDock", [751, 59, 1270, 322])]}
        self.assertEqual(ul.pin_check(docked, pin)[0], "covered")
        low = {"screen": [1280, 800], "elements": [el("StructuredDock", [751, 600, 1270, 790])]}
        self.assertEqual(ul.pin_check(low, pin)[0], "not shown")
        self.assertEqual(ul.pin_check(hud(), pin)[0], "not shown")
        alone, _ = ul.pinned_lines([("docked", docked)], {"pins": [pin]}, "t")
        self.assertIn("0 broken, 1 not shown", alone[0])
        classic = ul.load(HERE / "fixtures" / "w894-develop-1920-classic.json")
        both, _ = ul.pinned_lines([("docked", docked), ("classic", classic)], {"pins": [pin]}, "t")
        self.assertIn("0 broken, 0 not shown, 1 covered by a window by design", both[0])

    def test_a_hover_card_the_docked_window_hides_is_covered_in_moves_not_gone(self):
        """w3196: the Station Grid stacked under a power structure's window made the docked window reach the card's place,
        so the game hid the card (HoverCardFit.Covered); `moves` listed it "gone from the screen" and pr_evidence asked
        the requester's words for a card the game hides by design, where `pins` already said covered (w2185)."""
        card = [el("HoverDescription", [1000, 400, 1270, 560])]
        before = {"screen": [1280, 800], "elements": [el("StructuredDock", [751, 59, 1270, 322])] + card}
        after = {"screen": [1280, 800], "elements": [el("StructuredDock", [751, 59, 1270, 590])]}
        before["elements"].append(el("TopInfoPanel", [0, 0, 1280, 40]))
        after["elements"].append(el("TopInfoPanel", [0, 0, 1280, 40]))
        self.assertEqual(ul.moves(before, after)["gone"], [f"{GP}/HoverDescription"], "without the pins: gone")
        result = ul.moves(before, after, pins=self.SPEC["pins"])
        self.assertEqual(result["gone"], [])
        self.assertEqual([ul.under_canvas(p) for p, _ in result["covered"]], ["GamePanels/HoverDescription"])
        lines = ul.moved_lines([result], 4, "test")
        self.assertTrue(any(line.startswith("  (covered at 1280x800 docked, by design, not counted: "
                                            "GamePanels/HoverDescription: under the docked window") for line in lines), lines)
        # Gone with no window over its place: still gone, still asks.
        bare = {"screen": [1280, 800], "elements": [el("StructuredDock", [751, 600, 1270, 790]),
                                                    el("TopInfoPanel", [0, 0, 1280, 40])]}
        self.assertEqual(ul.moves(before, bare, pins=self.SPEC["pins"])["gone"], [f"{GP}/HoverDescription"])

    def test_a_hover_card_under_a_building_window_in_the_classic_layout_is_covered(self):
        """w2184: the classic layout hides the card too while an open window overlaps it (HoverCardFit.HideUnderAWindow),
        and at 1280x800 a building's window reaches down over the minimap's columns. MEASURED, the w2184 1280x800
        undocked censuses: the minimap at 996,520 to 1268,792, the Circuit tab's window at 721,70 to 1276,505 (master's
        468 at the bottom) and no HoverDescription; at 1920x1080 the card stood at 1651,378 to 1908,805, 427 px tall."""
        pin = next(p for p in self.SPEC["pins"] if p["name"] == "building hover card")
        def classic(*windows):
            return {"screen": [1280, 800], "elements": [el("GamePanels/MinimapParent/Content/Minimap/MapImage",
                                                            [996, 520, 1268, 792]), *windows]}
        circuit = classic(el("GamePanels/LogisticsNetworkEntityPanel/MainPanel", [721, 70, 1276, 505]))
        self.assertEqual(ul.pin_check(circuit, pin)[0], "covered")
        left = classic(el("GamePanels/LogisticsNetworkEntityPanel/MainPanel", [100, 70, 700, 505]))
        self.assertEqual(ul.pin_check(left, pin)[0], "not shown", "a window left of the minimap's columns")
        short = classic(el("GamePanels/LogisticsNetworkEntityPanel/MainPanel", [721, 70, 1276, 200]))
        self.assertEqual(ul.pin_check(short, pin)[0], "not shown", "a window that ends above the card's least height")
        self.assertEqual(ul.pin_check(classic(), pin)[0], "not shown")
        alone, _ = ul.pinned_lines([("circuit", circuit)], {"pins": [pin]}, "t")
        self.assertIn("0 broken, 1 not shown", alone[0])

    def rail_census(self, features=("inventory-rail",), crafting=True, hover=(645, 214, 890, 495), rail=(900, 74, 1254, 600),
                    station=(53, 500, 533, 790)):
        """w2651: the classic layout at 1280x800 with the inventory rail up, Crafting left of it and the hover card left
        of it, Station Info under Crafting in the bottom-left corner (w2920). Modelled on the 1280x800 UI scale 0.9 census of FinalFactory #2946 (the rail's
        right edge at 1254 px, MEASURED there); the other rects are made up to the same shape."""
        elements = [el("MinimapParent/Background", [996, 620, 1268, 792]), el("BuildInfoPanel/Box", list(station)),
                    el("InvAndCraft/InventoryPanel/Frame", list(rail)), el("HoverDescription/Card", list(hover))]
        if crafting:
            elements.append(el("InvAndCraft/UtilityPanel/Frame", [53, 74, 888, 489]))
        return {"screen": [1280, 800], "features": list(features), "elements": elements}

    def pins(self, census):
        return {pin["name"]: ul.pin_check(census, pin)[0] for pin in self.SPEC["pins"]}

    def test_the_rail_has_its_own_places_with_its_toggle_on(self):
        """Ben's note on w2651 (2026-10-31): "Build D, the right rail: a column on the right that never moves", the hover
        card left of the rail and Crafting stopping above Station Info."""
        got = self.pins(self.rail_census())
        self.assertEqual(got["Player Inventory rail"], "ok")
        self.assertEqual(got["building hover card beside the rail"], "ok")
        self.assertEqual(got["Crafting beside the rail"], "ok")
        self.assertEqual(got["Crafting above Station Info"], "ok")
        self.assertEqual(got["building hover card"], "not applied", "over the minimap only while the rail is closed")
        self.assertEqual(got["Player Inventory"], "not applied", "the MiniInventory is merged into the rail")

    def test_the_rail_top_is_measured_from_the_top_bar(self):
        """w2651: the rail's top stands InventoryRail.BelowTopBar under the top bar, not at a share of the height. The
        1728x917 census of FinalFactory #2946 (UI scale 0.9, MEASURED): the top bar's bottom at 96 px, the rail's top at
        117 px, 12.8 % of the height, which a top-12 % rule broke."""
        census = {"screen": [1728, 917], "features": ["inventory-rail"], "elements": [
            el("GamePanels/TopInfoPanel/TechProgressBar", [7, 52, 236, 96]),
            el("GamePanels/TopInfoPanel/PersonalDisplay", [243, 52, 648, 96]),
            el("InvAndCraft/InventoryPanel/Frame", [1264, 117, 1693, 613])]}
        self.assertEqual(self.pins(census)["Player Inventory rail"], "ok")
        census["elements"][2] = el("InvAndCraft/InventoryPanel/Frame", [1264, 200, 1693, 613])
        self.assertEqual(self.pins(census)["Player Inventory rail"], "broken", "far under the top bar")
        census["elements"][2] = el("InvAndCraft/InventoryPanel/Frame", [1264, 60, 1693, 613])
        self.assertEqual(self.pins(census)["Player Inventory rail"], "broken", "over the top bar")

    def test_the_card_beside_the_rail_is_covered_under_a_window_beside_it(self):
        """w2651: Crafting and a building's window open beside the rail, over the card's columns, and the game hides the
        card under them (HoverCardFit.HideUnderAWindow). MEASURED, the 1728x917 censuses of FinalFactory #2946: the rail
        at x 1264, Crafting at 619 to 1252, a Cargo Hold's window at 804 to 1189, and no HoverDescription in either."""
        pin = next(p for p in self.SPEC["pins"] if p["name"] == "building hover card beside the rail")
        def rail(*windows):
            return {"screen": [1728, 917], "features": ["inventory-rail"], "elements": [
                el("InvAndCraft/InventoryPanel/Frame", [1264, 117, 1693, 613]), *windows]}
        crafting = rail(el("InvAndCraft/UtilityPanel/Frame", [619, 117, 1252, 583]))
        cargo = rail(el("CargoEntityPanel/MainPanel", [804, 142, 1189, 367]))
        self.assertEqual(ul.pin_check(crafting, pin)[0], "covered")
        self.assertEqual(ul.pin_check(cargo, pin)[0], "covered")
        far = rail(el("CargoEntityPanel/MainPanel", [100, 142, 500, 367]))
        self.assertEqual(ul.pin_check(far, pin)[0], "not shown", "a window away from the rail hides nothing there")
        self.assertEqual(ul.pin_check(rail(), pin)[0], "not shown")
        alone, _ = ul.pinned_lines([("cargo", cargo)], {"pins": [pin]}, "t")
        self.assertIn("0 broken, 1 not shown", alone[0])
        shown = rail(el("CargoEntityPanel/MainPanel", [804, 142, 1189, 367]), el("HoverDescription/Card", [1007, 380, 1252, 600]))
        both, _ = ul.pinned_lines([("cargo", cargo), ("shown", shown)], {"pins": [pin]}, "t")
        self.assertIn("0 broken, 0 not shown, 1 covered by a window by design", both[0])

    def test_the_rail_pins_break_where_the_rail_moves(self):
        self.assertEqual(self.pins(self.rail_census(rail=(700, 74, 1054, 600)))["Player Inventory rail"], "broken")
        self.assertEqual(self.pins(self.rail_census(rail=(900, 200, 1254, 600)))["Player Inventory rail"], "broken")
        self.assertEqual(self.pins(self.rail_census(hover=(1000, 214, 1245, 495)))["building hover card beside the rail"],
                         "broken", "the hover card over the rail")
        self.assertEqual(self.pins(self.rail_census(station=(53, 420, 533, 790)))["Crafting above Station Info"], "broken")

    def test_with_the_toggle_off_the_rail_pins_do_not_apply(self):
        for features in ((), ("some-other-toggle",)):
            got = self.pins(self.rail_census(features=features))
            for name in ("Player Inventory rail", "building hover card beside the rail", "Crafting beside the rail",
                         "Crafting above Station Info"):
                self.assertEqual(got[name], "not applied", (features, name))
        census = self.rail_census()
        del census["features"]
        self.assertEqual(self.pins(census)["Player Inventory rail"], "not applied", "a census without features: all off")

    def test_with_the_rail_closed_the_hover_card_stays_over_the_minimap(self):
        census = self.rail_census(crafting=False)
        census["elements"] = [e for e in census["elements"] if "/InvAndCraft/" not in e["path"]]
        census["elements"][-1].update(rect=[1030, 300, 1260, 610], visible=[1030, 300, 1260, 610])
        got = self.pins(census)
        self.assertEqual(got["building hover card"], "ok")
        self.assertEqual(got["building hover card beside the rail"], "not applied")
        self.assertEqual(got["Crafting above Station Info"], "not applied")
        self.assertEqual(got["Player Inventory rail"], "not shown")
        lines, broken = ul.pinned_lines([("rail", self.rail_census())], self.SPEC, "t")
        self.assertEqual(broken, 0, lines)
        self.assertIn("0 broken, 0 not shown, 3 not applied (their 'when': the layout, an element up or not, toggles on: "
                      "inventory-rail)", lines[0])

    def test_an_unknown_when_condition_is_refused(self):
        with self.assertRaises(ValueError):
            ul.pin_check(self.rail_census(), {"name": "x", "element": "HoverDescription", "rule": "offLeftEdge",
                                              "minLeft": 0.02, "when": [{"featureIsOn": "inventory-rail"}]})

    def test_moves_refuses_a_pair_of_different_layouts(self):
        with self.assertRaises(ValueError):
            ul.moves(ul.load(HERE / "fixtures" / "w894-develop-1280-classic.json"),
                     ul.load(HERE / "fixtures" / "w894-develop-1280-docked.json"))


SPEC = json.loads(ul.default_clusters().read_text(encoding="utf-8"))


def screen(*elements):
    """A 1280x800 census of just these elements (path, rect) in the order given; a window draws above the HUD."""
    out = []
    for i, (path, rect) in enumerate(elements):
        e = el(path, rect)
        e.setdefault("depth", i + (1000 if ul.opened_prefix(e["path"], OPENED) else 0))
        e.setdefault("canvasOrder", 0)
        out.append(e)
    return {"screen": [1280, 800], "elements": out}


STRIP, INVENTORY, STATION_INFO = "SelectionColumnStrip", "MiniInventory/Background", "BuildInfoPanel/Parent"


def blueprint_bar(save_x0, save_y0):
    """The Blueprints window's action bar with its Save New Blueprint button at (save_x0, save_y0) and a sibling."""
    return [el("BlueprintPanelChild/ActionBar/Background", [392, 400, 850, 444]),
            el("BlueprintPanelChild/ActionBar/SaveNewBlueprint/Icon", [save_x0, save_y0, save_x0 + 120, save_y0 + 30]),
            el("BlueprintPanelChild/ActionBar/SaveNewBlueprint/Label", [save_x0 + 30, save_y0 + 6, save_x0 + 110,
                                                                         save_y0 + 24], kind="TextMeshProUGUI"),
            el("BlueprintPanelChild/ActionBar/Delete/Icon", [700, 408, 760, 438])]


def station_strip(y0):
    """The classic layout's Station controls strip (GamePanels/SelectionColumnStrip) at y0."""
    return [el("SelectionColumnStrip/Frame", [470, y0, 790, y0 + 60]),
            el("SelectionColumnStrip/Frame/Buttons/Pause", [480, y0 + 10, 520, y0 + 50])]


class OptionsTest(unittest.TestCase):
    """w1429: on w1386 Ben asked only to move the Save New Blueprint button ("move the save new blueprint button up so
    that the warning buttons show underneath... and move it so slightly to the right") and had said "keep the station
    controls where they were"; the worker's round-3 options A, B and C for 1280 each moved the station controls panel.
    Ben: "getting extremely worried you guys moved the fucking station controls panel when i told you not to twelve
    times". w826 and w894 checked the pull request's moves; nothing checked the options offered before it."""

    NAMED = ["BlueprintPanelChild/ActionBar/SaveNewBlueprint"]
    PINS = json.loads(ul.default_pins().read_text(encoding="utf-8"))

    def census(self, save=(400, 408), strip_y=470, info=(558, 515)):
        base = hud()
        base["elements"] += blueprint_bar(*save) + station_strip(strip_y) + station_info(*info)
        return base

    def test_an_option_that_moves_the_station_controls_is_out(self):
        check = ul.option_check(self.census(), self.census(save=(410, 360), strip_y=420), self.NAMED, self.PINS)
        self.assertEqual(check["unnamed"], ["GamePanels/SelectionColumnStrip: x +0, y -50 px"])
        self.assertEqual(check["named"], ["GamePanels/BlueprintPanelChild/ActionBar/SaveNewBlueprint: x +10, y -48 px"])

    def test_an_option_that_moves_only_the_named_button_keeps_everything_else(self):
        check = ul.option_check(self.census(), self.census(save=(410, 360)), self.NAMED, self.PINS)
        self.assertEqual(check["unnamed"], [])

    def test_naming_a_child_does_not_name_its_whole_window(self):
        before, after = self.census(), self.census()
        for e in after["elements"]:
            if "BlueprintPanelChild" in e["path"]:
                e["rect"] = [e["rect"][0], e["rect"][1] - 40, e["rect"][2], e["rect"][3] - 40]
        unnamed = ul.option_check(before, after, self.NAMED, self.PINS)["unnamed"]
        self.assertEqual(unnamed, ["GamePanels/BlueprintPanelChild: x +0, y -40 px"])
        self.assertFalse(ul.is_named(f"{GP}/BlueprintPanelChild", self.NAMED))
        self.assertTrue(ul.is_named(f"{GP}/BlueprintPanelChild/ActionBar/SaveNewBlueprint/Label", self.NAMED))
        self.assertFalse(ul.is_named(f"{GP}/BlueprintPanelChild/ActionBar/SaveNewBlueprintOld", self.NAMED))

    def test_a_gone_panel_is_out(self):
        after = self.census()
        after["elements"] = [e for e in after["elements"] if "SelectionColumnStrip" not in e["path"]]
        self.assertEqual(ul.option_check(self.census(), after, self.NAMED, self.PINS)["unnamed"],
                         ["GamePanels/SelectionColumnStrip: gone from the screen"])

    def test_the_command_puts_each_option_in_or_out_and_fails_while_one_is_out(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            paths = {}
            for name, census in (("master", self.census()), ("a", self.census(save=(410, 360), strip_y=420)),
                                 ("b", self.census(save=(410, 360)))):
                paths[name] = Path(tmp) / f"{name}.json"
                paths[name].write_text(json.dumps(census), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ul.main(["options", "--option", "A", str(paths["master"]), str(paths["a"]),
                                "--option", "B", str(paths["master"]), str(paths["b"]), "--named", self.NAMED[0]])
            self.assertEqual(code, 1)
            text = out.getvalue()
            self.assertIn("Options: 2 option(s), 1 keep every element the person did not name in place, 1 OUT (A)", text)
            self.assertIn("- A 1280x800 undocked: OUT, moves what the person did not name: GamePanels/SelectionColumnStrip", text)
            self.assertIn("- B 1280x800 undocked: keeps every unnamed element in place; named moved:", text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ul.main(["options", "--option", "B", str(paths["master"]), str(paths["b"]),
                                "--named", self.NAMED[0]])
            self.assertEqual(code, 0)

    def test_the_recorded_1282_station_info_move_is_out_unless_named(self):
        # MEASURED censuses (w826): offered as an option, #1282's layout moves Station Info and breaks its pin.
        fixtures = HERE / "fixtures"
        before, after = ul.load(fixtures / "w826-1282-before-1920.json"), ul.load(fixtures / "w826-1282-after-1920.json")
        unnamed = ul.option_check(before, after, [], self.PINS)["unnamed"]
        self.assertTrue(any(u.startswith("GamePanels/BuildInfoPanel") for u in unnamed), unnamed)
        # The parent's centred place broke the w2920 pin too, so #1282 breaks no pin its parent kept.
        self.assertFalse(any(u.startswith("pin Station Info broken") for u in unnamed), unnamed)
        named = ul.option_check(before, after, ["BuildInfoPanel"], self.PINS)["unnamed"]
        self.assertFalse(any("BuildInfoPanel" in u or "Station Info" in u for u in named), named)


class WindowOverlapTest(unittest.TestCase):
    """w981: `overlaps` counted only always-on HUD blocks, so the Station strip standing 11 px over the Player Inventory
    (Deck classic, 1280x800 UI 0.8, a Cargo Hold in reach; #1444, w961) was reported as 0 and the w978 worker measured the
    rects by hand. Ben, w873: "yes put the station panel controls above station info and it should be over the player
    inventory": that one pair, with the strip above Station Info, is allow-listed; every other pair is reported."""

    def found(self, census):
        return ul.window_overlaps(census, SPEC)

    def test_the_strip_left_of_station_info_over_the_inventory_is_not_allowed(self):
        # the w978 combined case, the rects measured from the built player: strip 193..482 x 713..791, inventory 26..489 x 448..724
        census = screen((INVENTORY, [26, 448, 489, 724]), (STRIP, [193, 713, 482, 791]), (STATION_INFO, [489, 639, 773, 725]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "not allowed")
        self.assertEqual([round(x) for x in v["rect"]], [193, 713, 482, 724])
        self.assertEqual({v["a"], v["b"]}, {f"{GP}/MiniInventory", f"{GP}/{STRIP}"})
        text = ul.window_overlap_text(v, SPEC)
        self.assertIn("Player Inventory (GamePanels/MiniInventory)", text)
        self.assertIn("Station controls strip (GamePanels/SelectionColumnStrip)", text)
        self.assertIn("overlap rect 193,713 to 482,724 (289x11 px)", text)

    def test_the_strip_above_station_info_over_the_inventory_is_ben_w873(self):
        # develop before w961: the strip stands right above Station Info, centred on it, over the inventory's right edge
        census = screen((INVENTORY, [26, 448, 466, 724]), (STRIP, [444, 536, 818, 626]), (STATION_INFO, [489, 639, 773, 725]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "allowed")
        self.assertIn("yes put the station panel controls above station info and it should be over the player inventory", v["why"])
        self.assertEqual([round(x) for x in v["rect"]], [444, 536, 466, 626])

    def test_the_allowance_follows_the_words_not_the_pair(self):
        # the same strip and inventory, but Station Info is not on screen or the strip is not above it: not allowed
        base = [(INVENTORY, [26, 448, 489, 724]), (STRIP, [444, 536, 818, 626])]
        self.assertEqual(self.found(screen(*base))[0]["status"], "not allowed")
        beside = base + [(STATION_INFO, [900, 639, 1100, 725])]
        self.assertEqual(self.found(screen(*beside))[0]["status"], "not allowed")

    def test_the_strip_over_station_info_or_a_cargo_hold_is_not_allowed(self):
        census = screen((STATION_INFO, [489, 639, 773, 725]), (STRIP, [444, 700, 818, 791]),
                        ("CargoEntityPanel/MainPanel", [84, 176, 436, 382]), ("SelectionColumnStrip/Hint", [300, 300, 440, 330]))
        pairs = {(ul.under_canvas(v["a"]), ul.under_canvas(v["b"]), v["status"], v["kind"]) for v in self.found(census)}
        self.assertEqual(pairs, {
            ("GamePanels/BuildInfoPanel", "GamePanels/SelectionColumnStrip", "not allowed", "window x HUD"),
            ("GamePanels/CargoEntityPanel", "GamePanels/SelectionColumnStrip", "not allowed", "window x window")})

    def test_a_structure_window_over_station_info_is_the_layer_order(self):
        # w2150: a critic flagged the Station Grid and Cargo Hold over Station Info at 1280x800 (w1911/w1966) and a worker
        # built a two-request fix; Ben: "Station UI is a higher layer than tutorial or station info"
        for window in ("StationGridEntityPanel/MainPanel", "CargoEntityPanel/MainPanel", "StructuredDock/Frame"):
            (v,) = self.found(screen((STATION_INFO, [489, 639, 773, 725]), (window, [400, 300, 700, 700])))
            self.assertEqual(v["status"], "allowed", window)
            self.assertIn("Think of it in layers", v["why"])

    def test_a_window_over_a_route_label_on_the_world_is_not_an_overlap(self):
        # w2929: the route preview's stop number is drawn on the world under the whole HUD (the canvas's first sibling), so
        # the Command Core window and the dock frame over it read 1 new and 1 kept at 1280x720 docked
        label = dict(path="InGameScene/UI Canvas/StationRouteLabels/RouteLabel", kind="Image", rect=[671, 428, 863, 455],
                     visible=[671, 428, 863, 455], color="#FFFFFFFF", alpha=1.0, sprite="background-main", raycast=False,
                     depth=1, canvasOrder=-10)
        census = screen(("HaulerEntityPanel/HaulerPanel", [400, 100, 860, 450]))
        census["elements"].insert(0, label)
        self.assertEqual(self.found(census), [])

    def test_the_layer_order_does_not_allow_two_windows_over_each_other(self):
        census = screen(("CargoEntityPanel/MainPanel", [84, 176, 436, 382]), ("StationGridEntityPanel/MainPanel", [300, 300, 700, 600]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "not allowed")

    def test_two_windows_over_each_other_are_found_and_named(self):
        # 1920x1080 classic, the Player Inventory over a Station Grid panel (a census of #1444)
        census = screen((INVENTORY, [500, 500, 1000, 620]), ("StationGridEntityPanel/MainPanel", [924, 300, 1200, 600]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "not allowed")
        self.assertIn("Station Grid (GamePanels/StationGridEntityPanel)", ul.window_overlap_text(v, SPEC))
        self.assertEqual([round(x) for x in v["rect"]], [924, 500, 1000, 600])

    def test_a_window_over_the_objectives_card_is_ben_w742_and_w813(self):
        census = screen(("ObjectivesPanel/Card", [10, 100, 420, 260]), ("BlueprintPanelChild/Window", [200, 68, 600, 444]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "allowed")
        self.assertIn("game Ui panels should just show over top of them", v["why"])

    def test_a_window_over_the_minimap_or_station_info_is_reported(self):
        census = screen(("MinimapParent/Background", [996, 520, 1268, 792]), ("BlueprintPanelChild/Window", [900, 500, 1100, 700]),
                        (STATION_INFO, [489, 639, 773, 725]), ("InvAndCraft/InventoryPanel", [400, 600, 600, 760]))
        statuses = {(ul.under_canvas(v["a"]), ul.under_canvas(v["b"])): v["status"] for v in self.found(census)}
        self.assertEqual(set(statuses.values()), {"not allowed"})
        self.assertIn(("GamePanels/BlueprintPanelChild", "GamePanels/MinimapParent"), statuses)
        self.assertIn(("GamePanels/BuildInfoPanel", "GamePanels/InvAndCraft/InventoryPanel"), statuses)

    def test_the_inventory_and_crafting_windows_are_two_windows_not_their_bounding_box(self):
        # w1911: GamePanels/InvAndCraft holds the Crafting window (UtilityPanel) and the Inventory window (InventoryPanel) side by
        # side, and `InvAndCraft` as an opened-panel path made them ONE window, the union of both: Station Info standing in the
        # gap between them (touching neither) was reported as covered ("InvAndCraft x Station Info", 3440x1440 and 1280x800
        # censuses of master 3ae973117b, a Command Core selected, the Inventory key pressed).
        census = screen(("InvAndCraft/UtilityPanel", [100, 100, 400, 400]), ("InvAndCraft/InventoryPanel", [600, 100, 900, 400]),
                        (STATION_INFO, [450, 300, 550, 380]))
        self.assertEqual(self.found(census), [])
        # and the same Station Info standing under the Crafting window is reported, naming that window
        census = screen(("InvAndCraft/UtilityPanel", [100, 100, 400, 400]), ("InvAndCraft/InventoryPanel", [600, 100, 900, 400]),
                        (STATION_INFO, [350, 300, 450, 380]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "not allowed")
        self.assertEqual({ul.under_canvas(v["a"]), ul.under_canvas(v["b"])},
                         {"GamePanels/BuildInfoPanel", "GamePanels/InvAndCraft/UtilityPanel"})

    def test_a_building_panel_inside_the_docks_frame_is_hosted_not_an_overlap(self):
        # a docked census of #1444: the Station Core panel is the dock's tab, inside StructuredDock's frame
        census = screen(("StructuredDock", [751, 59, 1270, 256]), ("StationCoreEntityPanel/MainPanel/Content/Text", [772, 96, 1134, 231]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "hosting")
        self.assertIn("docs/UI-Architecture.md", v["why"])

    def test_a_docked_turret_window_whose_entity_panel_has_another_name_is_hosted(self):
        # w1684, 1280x800 docked: the Railgun's LaserTurretEntityPanel sits on the object LaserTurretPanel, inside the
        # dock's frame; `*EntityPanel` alone read the pair as KEPT when the window grew by its Connector Inventory row
        census = screen(("StructuredDock", [751, 59, 1270, 307]), ("LaserTurretPanel/MainPanel", [771, 107, 1068, 299]))
        (v,) = self.found(census)
        self.assertEqual(v["status"], "hosting")

    def test_always_on_hud_pairs_stay_overlaps_not_window_overlaps(self):
        census = hud(quick_on_hotbar=True)
        self.assertEqual([v for v in self.found(census) if "Hotbars" in v["example"][1] and "QuickButtons" in v["example"][0]], [])
        self.assertEqual(len(ul.overlaps(census, opened=OPENED)), 1)

    def test_each_allowed_entry_carries_the_requesters_words(self):
        for entry in SPEC["windowOverlaps"]["allowed"]:
            self.assertTrue(entry["who"] and all('"' in quote for quote in entry["who"]), entry)
        for host in SPEC["windowOverlaps"]["hosting"]:
            self.assertTrue(host["source"] and host["tenants"], host)

    def test_an_unknown_condition_is_an_error_not_a_silent_pass(self):
        spec = json.loads(json.dumps(SPEC))
        spec["windowOverlaps"]["allowed"][0]["when"] = {"nearby": "BuildInfoPanel"}
        census = screen((INVENTORY, [26, 448, 489, 724]), (STRIP, [193, 713, 482, 791]))
        with self.assertRaises(ValueError):
            ul.window_overlaps(census, spec)


class WindowCheckTest(unittest.TestCase):
    """The census pair: a window overlap that is new, or kept between windows the change moved, fails; one both censuses
    show and the change did not touch is listed as standing."""

    INVENTORY_BOX = [26, 448, 489, 724]

    @staticmethod
    def check(*args, **kw):
        # No pins: these drawn censuses keep Station Info centred above the strip, its place before w2920, and this
        # class checks window overlaps only (PinTest checks the places).
        return Cmd.run(*args, pins={"pins": []}, **kw)
    BEFORE = [(INVENTORY, [26, 448, 466, 724]), (STRIP, [444, 536, 818, 626]), (STATION_INFO, [489, 639, 773, 725])]

    def test_1444_moves_the_strip_onto_the_inventory_and_fails(self):
        after = screen((INVENTORY, [26, 448, 466, 724]), (STRIP, [193, 713, 482, 791]), (STATION_INFO, [489, 639, 773, 725]))
        code, out = self.check(screen(*self.BEFORE), after)
        self.assertEqual(code, 1)
        self.assertIn("1 not allowed after, 0 before, 1 new, 0 kept", the_line(out, "Window overlaps"))
        self.assertIn("  NEW: Player Inventory (GamePanels/MiniInventory)  x  Station controls strip", out)
        self.assertIn("overlap rect 193,713 to 466,724 (273x11 px)", out)
        self.assertIn("0 new, 0 kept", the_line(out, "Overlaps"))

    def test_the_allowed_overlap_before_is_listed_and_does_not_fail(self):
        code, out = self.check(screen(*self.BEFORE), screen(*self.BEFORE))
        self.assertEqual(code, 0, out)
        self.assertIn("0 not allowed after, 0 before, 0 new, 0 kept between windows the change moved, 0 standing; 1 allow-listed",
                      the_line(out, "Window overlaps"))
        self.assertIn("  ALLOWED: Player Inventory", out)

    def test_1447_moves_the_inventory_and_leaves_the_overlap_kept(self):
        strip_left = [(STRIP, [193, 713, 482, 791]), (STATION_INFO, [489, 639, 773, 725])]
        before = screen((INVENTORY, [3, 448, 466, 724]), *strip_left)
        after = screen((INVENTORY, self.INVENTORY_BOX), *strip_left)
        code, out = self.check(before, after)
        self.assertEqual(code, 1)
        self.assertIn("0 new, 1 kept between windows the change moved, 0 standing", the_line(out, "Window overlaps"))
        self.assertIn("  KEPT: ", out)

    def test_an_overlap_neither_window_moved_stands_and_does_not_fail(self):
        census = screen((INVENTORY, self.INVENTORY_BOX), (STRIP, [193, 713, 482, 791]), (STATION_INFO, [489, 639, 773, 725]))
        code, out = self.check(census, census)
        self.assertEqual(code, 0, out)
        self.assertIn("0 new, 0 kept between windows the change moved, 1 standing", the_line(out, "Window overlaps"))
        self.assertIn("  STANDING: ", out)

    def test_parts_moved_inside_a_window_leave_an_unchanged_overlap_standing(self):
        # w1058, game PR #1512: one row added inside the full-screen Technology screen moved its inner parts; its
        # overlaps with the HUD were the same rects before and after, and were called kept.
        others = [(STRIP, [193, 713, 482, 791]), (STATION_INFO, [489, 639, 773, 725])]
        before = screen((INVENTORY, self.INVENTORY_BOX), ("MiniInventory/Content/Row", [40, 500, 200, 520]), *others)
        after = screen((INVENTORY, self.INVENTORY_BOX), ("MiniInventory/Content/Row", [40, 540, 200, 560]), *others)
        code, out = self.check(before, after)
        self.assertEqual(code, 0, out)
        self.assertIn("0 new, 0 kept between windows the change moved, 1 standing", the_line(out, "Window overlaps"))

    def test_overlaps_command_reports_every_window_overlap_and_fails_on_one(self):
        import contextlib
        import io
        census = screen((INVENTORY, self.INVENTORY_BOX), (STRIP, [193, 713, 482, 791]), (STATION_INFO, [489, 639, 773, 725]))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "census.json"
            path.write_text(json.dumps(census), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ul.main(["overlaps", str(path)])
        self.assertEqual(code, 1)
        self.assertIn("0 overlapping block pairs between always-on HUD blocks", out.getvalue())
        self.assertIn("1 window overlap(s) not allowed, 0 allow-listed", out.getvalue())
        self.assertIn("NOT ALLOWED: Player Inventory (GamePanels/MiniInventory)  x  Station controls strip", out.getvalue())


class HudBlockAllowanceTest(unittest.TestCase):
    """w2996: an hud-clusters.json windowOverlaps.allowed entry naming two always-on HUD blocks exactly (no '*', no `when`)
    allows that pair in `check` and `overlaps` too: the chat lines over the Objectives card (Ben, 2026-11-03: "It can
    appear over stuff because it's not always showing though"). The censuses are drawn from the 1920x1080 HUD column of
    w2975's tours (chat lines just posted, the card above them), not recorded."""

    CANVAS = "InGameScene/UI Canvas"

    def census(self, chat_y0):
        return {"screen": [1920, 1080], "elements": [
            el("ObjectivesPanel/Card", [10, 330, 470, 610], alpha=0.71),
            el("ObjectivesPanel/ScrollviewParent/ScrollView/Viewport/Content/Objective/Text", [24, 560, 450, 590],
               kind="TextMeshProUGUI"),
            el("MinimapParent/Background", [1600, 760, 1910, 1070], alpha=0.71),
            dict(path=f"{self.CANVAS}/ChatPanel/Lines/ChatLine(Clone)/Text", kind="TextMeshProUGUI",
                 rect=[10, chat_y0, 640, chat_y0 + 60], visible=[10, chat_y0, 640, chat_y0 + 60], color="#FFFFFFFF",
                 alpha=1.0, sprite=None, raycast=False),
        ]}

    def spec_with(self, *entries):
        spec = json.loads(ul.default_clusters().read_text(encoding="utf-8"))
        spec["windowOverlaps"]["allowed"] = [e for e in spec["windowOverlaps"]["allowed"]
                                             if "ChatPanel" not in (e["a"], e["b"])] + list(entries)
        return spec

    WORDS = "It can appear over stuff because it's not always showing though"

    def test_the_chat_lines_over_the_objectives_card_print_allowed_with_bens_words(self):
        code, out = Cmd.run(self.census(700), self.census(570))
        line = the_line(out, "Overlaps")
        self.assertIn("0 new, 0 kept between blocks the change moved, 1 allowed", line)
        self.assertIn("ALLOWED: UI Canvas/ChatPanel/Lines  x  UI Canvas/GamePanels/ObjectivesPanel", out)
        self.assertIn(self.WORDS, out)
        self.assertNotIn("NEW: ", out)
        self.assertEqual(code, 0, out)

    def test_a_kept_overlap_between_the_two_is_allowed_too(self):
        code, out = Cmd.run(self.census(560), self.census(570))
        self.assertIn("0 new, 0 kept between blocks the change moved, 1 allowed", the_line(out, "Overlaps"))
        self.assertNotIn("KEPT: ", out)
        self.assertEqual(code, 0, out)

    def test_without_the_entry_the_same_pair_is_new(self):
        code, out = Cmd.run(self.census(700), self.census(570), spec=self.spec_with())
        self.assertIn("1 new, 0 kept between blocks the change moved, 0 allowed", the_line(out, "Overlaps"))
        self.assertIn("NEW: UI Canvas/ChatPanel/Lines  x  UI Canvas/GamePanels/ObjectivesPanel", out)
        self.assertEqual(code, 1)

    def test_a_pair_the_entry_does_not_name_is_still_new(self):
        before, after = self.census(700), self.census(700)
        after["elements"][-1]["rect"] = after["elements"][-1]["visible"] = [1500, 1000, 1700, 1060]
        code, out = Cmd.run(before, after)
        self.assertIn("1 new, 0 kept between blocks the change moved, 0 allowed", the_line(out, "Overlaps"))
        self.assertIn("MinimapParent", out.split("NEW: ")[1].splitlines()[0])
        self.assertEqual(code, 1)

    def test_a_glob_or_a_when_entry_keeps_its_window_only_meaning(self):
        for entry in ({"a": "*", "b": "ObjectivesPanel", "who": ["Ben, w742"]},
                      {"a": "ChatPanel", "b": "Obj*", "who": ["glob"]},
                      {"a": "ChatPanel", "b": "ObjectivesPanel", "when": {"aStandsAbove": "BuildInfoPanel"}, "who": ["when"]}):
            with self.subTest(entry=entry):
                self.assertIsNone(ul.block_allowance({"windowOverlaps": {"allowed": [entry]}},
                                                     f"{self.CANVAS}/ChatPanel/Lines/ChatLine/Text", f"{GP}/ObjectivesPanel/Card"))
                code, out = Cmd.run(self.census(700), self.census(570), spec=self.spec_with(entry))
                self.assertIn("1 new", the_line(out, "Overlaps"))
                self.assertEqual(code, 1)

    def test_either_order_matches_and_the_default_file_holds_the_entry(self):
        spec = json.loads(ul.default_clusters().read_text(encoding="utf-8"))
        chat, card = f"{self.CANVAS}/ChatPanel/Lines/ChatLine(Clone)/Text", f"{GP}/ObjectivesPanel/Card"
        self.assertIn(self.WORDS, ul.block_allowance(spec, chat, card))
        self.assertIn(self.WORDS, ul.block_allowance(spec, card, chat))
        self.assertIsNone(ul.block_allowance(spec, chat, f"{GP}/MinimapParent/Background"))

    def test_overlaps_command_marks_the_pair_allowed(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "census.json"
            path.write_text(json.dumps(self.census(570)), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ul.main(["overlaps", str(path)])
        self.assertIn("1 overlapping block pairs between always-on HUD blocks (block depth 2), 1 allowed", out.getvalue())
        self.assertIn("; ALLOWED: Ben, w2984, 2026-11-03", out.getvalue())
        self.assertEqual(code, 0)


class RecordedWindowTest(unittest.TestCase):
    """w981, on censuses of built development players of #1444's head (64482cf0b, w961), 1280x800 UI 0.8 and 1920x1080
    UI 0.9 classic, a Cargo Hold / Command Core in reach (specs/w961-station-panel-left/run_tour.sh, NOTUT=1). The old
    `overlaps` printed 0 block pairs on every one of them."""

    def census(self, name):
        return ul.load(HERE / "fixtures" / name)

    def test_the_station_strip_over_the_player_inventory_is_reported_with_its_rect(self):
        census = self.census("w981-1444-1280-classic-cargo-hold-locked.json")
        self.assertEqual(ul.overlaps(census, opened=OPENED), {})
        (v,) = ul.window_overlaps(census, SPEC)
        self.assertEqual(v["status"], "not allowed")
        self.assertEqual([round(x) for x in v["rect"]], [193, 713, 466, 724])
        self.assertIn("Player Inventory (GamePanels/MiniInventory)  x  Station controls strip (GamePanels/SelectionColumnStrip)",
                      ul.window_overlap_text(v, SPEC))

    def test_two_windows_over_each_other_at_1920_are_reported(self):
        (v,) = ul.window_overlaps(self.census("w981-1444-1920-classic-flying.json"), SPEC)
        self.assertEqual(v["status"], "not allowed")
        self.assertEqual({ul.under_canvas(v["a"]), ul.under_canvas(v["b"])},
                         {"GamePanels/MiniInventory", "GamePanels/StationGridEntityPanel"})

    def test_develop_before_1444_has_the_strip_over_the_inventory_that_ben_w873_asked_for(self):
        # develop 84dc2f03f, the same tour: the strip stands above Station Info over the inventory's right edge, 22x90 px
        census = self.census("w981-develop-84dc2f03f-1280-classic-cargo-hold-locked.json")
        (v,) = ul.window_overlaps(census, SPEC)
        self.assertEqual(v["status"], "allowed")
        self.assertEqual([round(x) for x in v["rect"]], [444, 536, 466, 626])

    def test_develop_to_1444_is_a_new_window_overlap_and_the_old_check_saw_nothing(self):
        before = self.census("w981-develop-84dc2f03f-1280-classic-cargo-hold-locked.json")
        after = self.census("w981-1444-1280-classic-cargo-hold-locked.json")
        self.assertEqual(ul.overlaps(before, opened=OPENED), ul.overlaps(after, opened=OPENED))
        diff = ul.window_diff(before, after, SPEC)
        self.assertEqual((len(diff["new"]), len(diff["kept"]), len(diff["standing"])), (1, 0, 0))
        code, out = Cmd.run(before, after)
        self.assertEqual(code, 1)
        self.assertIn("1 not allowed after, 0 before, 1 new, 0 kept", the_line(out, "Window overlaps"))
        self.assertIn("0 new, 0 kept", the_line(out, "Overlaps"))


    def test_w1004_repeated_inventory_slots_are_no_move_and_develop_s_overlaps_stand(self):
        # w1004 (game PR #1466, a glyph colour change): the same tour on develop 59713ef45 and the PR; `moves` found 0
        # moves, but keyed by path alone the Player Inventory's item-slot(Clone) siblings read as moved 300-400 px and
        # develop's three window overlaps were called kept between windows the change moved
        before = self.census("w1004-develop-59713ef45-1280-classic-cargo-hold.json")
        after = self.census("w1004-1466-1280-classic-cargo-hold.json")
        self.assertEqual(ul.moves(before, after)["moved"], [])
        self.assertEqual(ul.moved_units(before, after, SPEC), set())
        diff = ul.window_diff(before, after, SPEC)
        # w1911: four pairs, not three: the Crafting and Inventory windows are two windows now, each against the Station Grid
        self.assertEqual((len(diff["new"]), len(diff["kept"]), len(diff["standing"])), (0, 0, 4))


class RepeatedSiblingsTest(unittest.TestCase):
    def test_siblings_that_share_a_path_are_matched_in_reading_order(self):
        def census():
            c = hud()
            for i in range(3):
                c["elements"].append(el("MiniInventory/Content/Inventory/item-slot(Clone)/Background",
                                        [600 + 38 * i, 320, 625 + 38 * i, 345], depth=2000 + i, canvasOrder=0))
            return c

        self.assertEqual(ul.moved_blocks(census(), census()), set())
        self.assertEqual(ul.moved_units(census(), census(), SPEC), set())
        moved = census()
        for e in moved["elements"]:
            if "item-slot" in e["path"]:
                e["rect"] = e["visible"] = [e["rect"][0] + 10, 320, e["rect"][2] + 10, 345]
        self.assertEqual(ul.moved_blocks(census(), moved), {f"{GP}/MiniInventory"})


class CoveredTextTest(unittest.TestCase):
    """w727: the Technology tab's "Excess Research 0.0" label wrapped to a second line that ran under the hub's tab bar. Its
    RectTransform box was clear of the bar, so every rect check passed; the census now holds `textRect`, the drawn glyph bounds."""
    HUB = "InGameScene/UI Canvas/StructuredHub/Tab"

    def census(self, text_rect, bar_alpha=1.0, bar_depth=20, text_extra=None):
        label = dict(path=f"{self.HUB}/Technology/Queue/Excess Research", kind="TextMeshProUGUI", rect=[40, 90, 240, 112],
                     visible=[40, 90, 240, 112], color="#FFFFFFFF", alpha=1.0, sprite="", raycast=False, selectable=False,
                     maskOnly=False, canvasOrder=0, depth=10, text="Excess Research 0.0", textRect=text_rect)
        label.update(text_extra or {})
        bar = dict(path="InGameScene/UI Canvas/StructuredHub/TabBar/Background", kind="Image", rect=[0, 40, 1280, 100],
                   visible=[0, 40, 1280, 100], color="#101820FF", alpha=bar_alpha, sprite="background-main", raycast=True,
                   selectable=False, maskOnly=False, canvasOrder=0, depth=bar_depth)
        return {"screen": [1280, 800], "elements": [label, bar]}

    def test_a_label_whose_drawn_text_reaches_under_the_bar_is_covered(self):
        found = ul.covered_text(self.census([40, 70, 200, 112]), OPENED)
        self.assertEqual(1, len(found))
        self.assertEqual("Excess Research 0.0", found[0]["text"])
        self.assertGreater(found[0]["share"], 0.2)
        self.assertIn("TabBar/Background", found[0]["by"])

    def test_the_same_label_clear_of_the_bar_is_not(self):
        self.assertEqual([], ul.covered_text(self.census([40, 104, 200, 126]), OPENED))

    def test_a_bar_drawn_below_the_text_does_not_cover_it(self):
        self.assertEqual([], ul.covered_text(self.census([40, 70, 200, 112], bar_depth=5), OPENED))

    def test_a_translucent_element_does_not_cover_it(self):
        self.assertEqual([], ul.covered_text(self.census([40, 70, 200, 112], bar_alpha=0.5), OPENED))

    def test_a_hollow_selection_frame_does_not_cover_the_text_inside_it(self):
        # the real Technology census (w727): the selected tile's orange `SelectionFrame` (sprite TechDependencyBorder) is a ring
        # whose rect holds the tile's own cost text
        census = self.census([40, 70, 200, 112])
        census["elements"][1].update(path=census["elements"][1]["path"].replace("TabBar/Background", "TechButton/SelectionFrame"),
                                     sprite="TechDependencyBorder")
        self.assertEqual([], ul.covered_text(census, OPENED))

    def test_a_census_without_text_bounds_is_not_measured(self):
        census = self.census([40, 70, 200, 112])
        del census["elements"][0]["textRect"]
        self.assertEqual([], ul.covered_text(census, OPENED))

    def test_a_masked_text_is_skipped(self):
        self.assertEqual([], ul.covered_text(self.census([40, 70, 200, 112], text_extra={"visible": [40, 100, 240, 112]}), OPENED))

    def test_the_command_exits_one_on_a_covered_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "c.json"
            path.write_text(json.dumps(self.census([40, 70, 200, 112])), encoding="utf-8")
            self.assertEqual(1, ul.main(["covered-text", str(path)]))
            path.write_text(json.dumps(self.census([40, 104, 200, 126])), encoding="utf-8")
            self.assertEqual(0, ul.main(["covered-text", str(path)]))


class ShapeTest(unittest.TestCase):
    """w1396: what a player calls obviously broken, judged on one census. The fixtures are the w1386 Deck tour's censuses of
    the stills Ben answered with "the light panel is really messed up obviously" (2026-10-16), trimmed to the windows."""

    SPRITES = {"SwitchOn": (225, 150, False), "SwitchOff": (225, 150, False), "item-slot": (64, 64, False),
               "background-main": (64, 64, True), "borderless-primary": (64, 64, True), "x-button": (64, 64, False)}

    @staticmethod
    def fixture(name):
        return ul.load(HERE / "fixtures" / f"{name}.json")

    def test_the_docked_light_switch_drawn_as_a_bar_is_stretched(self):
        found = ul.shape(self.fixture("w1386-docked-lamp"), self.SPRITES)["stretched"]
        self.assertEqual([s["path"].split("/")[-1] for s in found], ["Switch"])
        self.assertGreater(found[0]["ratio"], 10)  # 225x150 drawn 485x23: 14x off its own aspect

    # w2102 (Ben, 2026-10-26: "the overdriver bonus and production icons are stretched"): the docked Station Grid's square
    # 256x256 bonus icons drawn 34x20 px, 1.67x off their aspect, which the 2x line passed. The after census draws them 20x20.
    def test_small_icons_squashed_under_two_x_are_stretched(self):
        found = ul.shape(self.fixture("w2102-docked-bonus-icons-before"), {})["stretched"]
        self.assertEqual(sorted(s["sprite"] for s in found), ["Tex_skill_03", "Tex_skill_63"])
        self.assertTrue(all(1.6 < s["ratio"] < ul.STRETCH_RATIO for s in found))
        self.assertEqual(ul.shape(self.fixture("w2102-docked-bonus-icons-after"), {})["stretched"], [])

    def test_a_big_image_off_by_the_same_ratio_is_not(self):
        census = self.fixture("w2102-docked-bonus-icons-before")
        for e in census["elements"]:
            x0, y0, x1, y1 = e["rect"]
            e["rect"] = e["visible"] = [x0, y0, x0 + (x1 - x0) * 4, y0 + (y1 - y0) * 4]  # 136x81: no longer an icon
        self.assertEqual(ul.shape(census, {})["stretched"], [])

    def test_the_same_switch_at_its_own_shape_is_not(self):
        found = ul.shape(self.fixture("w1386-1920-lamp"), self.SPRITES)["stretched"]
        self.assertEqual(found, [])  # 36x24 at 1920x1080

    def test_a_switch_that_keeps_its_aspect_or_is_sliced_is_not_stretched(self):
        census = self.fixture("w1386-docked-lamp")
        switch = next(e for e in census["elements"] if e["path"].endswith("/Switch"))
        switch["preserveAspect"] = True
        self.assertEqual(ul.shape(census, self.SPRITES)["stretched"], [])
        switch["preserveAspect"] = False
        self.assertEqual(ul.shape(census, dict(self.SPRITES, SwitchOn=(225, 150, True)))["stretched"], [])

    def test_the_census_sprite_size_wins_over_the_repo(self):
        census = self.fixture("w1386-docked-lamp")
        switch = next(e for e in census["elements"] if e["path"].endswith("/Switch"))
        switch["spriteSize"], switch["spriteBorder"], switch["imageType"] = [485, 23], [0, 0, 0, 0], "Simple"
        self.assertEqual(ul.shape(census, self.SPRITES)["stretched"], [])

    def test_an_unknown_sprite_is_named_not_judged(self):
        out = ul.shape(self.fixture("w1386-docked-lamp"), {})
        self.assertEqual(out["stretched"], [])
        self.assertIn("SwitchOn", out["unknown_sprites"])

    # w1468 (PR #1937): the projector panel's side, turn and reset buttons, like the game's TabSettingsButton and
    # MainMenuButton, put `transparent-block` (512x512, every pixel alpha 0) behind them as their hit area, drawn 91x32
    # at colour alpha 1. It draws nothing, and the shape line read 45 STRETCHED.
    QUIET = {"path": f"{GP}/BlueprintProjectorEntityPanel/MainPanel/Content/Sides/Side1", "kind": "Image",
             "rect": [453, 468, 544, 501], "visible": [453, 468, 544, 501], "color": "#FFFFFFFF", "alpha": 1.0,
             "sprite": "transparent-block", "spriteSize": [512, 512], "spriteBorder": [0, 0, 0, 0], "imageType": "Sliced",
             "preserveAspect": False}

    # w1486 (PR #1936): the Oracle shop's last row, half under its scroll view's mask at 1920x1080. The census gives the
    # icon's own rect and the part that shows; the shape read the clipped part as the drawn shape (6 STRETCHED, master too).
    CLIPPED = {"path": f"{GP}/OracleEntityPanelParent/OraclePanel/ActivatedContent/ScrollView/Viewport/Content/"
                       "OracleShopItem(Clone)/ShopImageAndLevel/ShopItemImage", "kind": "Image",
               "rect": [1385.4, 447.3, 1428.6, 490.5], "visible": [1385.4, 447.3, 1428.6, 468.7], "color": "#FFFFFFFF",
               "alpha": 1.0, "sprite": "afterburner", "spriteSize": [512, 512], "spriteBorder": [0, 0, 0, 0],
               "imageType": "Simple", "preserveAspect": False}

    def test_a_row_cut_by_its_scroll_view_is_not_stretched(self):
        census = {"screen": [1920, 1080], "elements": [dict(self.CLIPPED)]}
        self.assertEqual(ul.shape(census)["stretched"], [])

    def test_the_same_icon_drawn_off_its_shape_still_is(self):
        squashed = dict(self.CLIPPED, rect=[1385.4, 447.3, 1428.6, 468.7])
        self.assertEqual(len(ul.shape({"screen": [1920, 1080], "elements": [squashed]})["stretched"]), 1)

    # w3099: a craft-queue slot's progress fill caught at low progress (the census of the 1280x800 / 0.9 after still).
    PROGRESS = {"path": "InGameScene/UI Canvas/GamePanels/CraftQueuePanels/Viewport/Content/ItemCraftQueue/ContentParent/"
                        "CraftButton(Clone)/Slider/Fill Area/Fill", "kind": "Image", "rect": [281.3, 729.6, 292.7, 775.4],
                "visible": [281.3, 729.6, 292.7, 775.4], "alpha": 0.714, "sprite": "fill", "maskOnly": False,
                "spriteSize": [256.0, 256.0], "spriteBorder": [0.0, 0.0, 0.0, 0.0], "imageType": "Simple",
                "preserveAspect": False}

    def test_a_progress_bars_fill_is_sized_by_its_value_not_stretched(self):
        census = {"screen": [1280, 800], "elements": [dict(self.PROGRESS)]}
        self.assertEqual(ul.shape(census)["stretched"], [])

    def test_the_same_sprite_outside_a_slider_still_is(self):
        bar = dict(self.PROGRESS, path="InGameScene/UI Canvas/GamePanels/CraftQueuePanels/Fill")
        self.assertEqual(len(ul.shape({"screen": [1280, 800], "elements": [bar]})["stretched"]), 1)

    def test_a_sliver_showing_under_a_mask_is_not_judged(self):
        sliver = dict(self.CLIPPED, rect=[1385.4, 447.3, 1428.6, 490.5], visible=[1385.4, 447.3, 1428.6, 450.3])
        self.assertEqual(ul.shape({"screen": [1920, 1080], "elements": [sliver]})["stretched"], [])

    @staticmethod
    def write_png(path, alpha):
        from PIL import Image  # noqa: PLC0415
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGBA", (64, 64), (255, 255, 255, alpha)).save(path)

    def test_a_transparent_hit_area_is_flagged_without_the_repo(self):
        census = {"screen": [1920, 1080], "elements": [dict(self.QUIET)]}
        self.assertEqual(len(ul.shape(census)["stretched"]), 1)  # nothing says it draws nothing

    def test_a_sprite_whose_every_pixel_is_transparent_is_not_stretched(self):
        census = {"screen": [1920, 1080], "elements": [dict(self.QUIET)]}
        self.assertEqual(ul.shape(census, invisible={"transparent-block"})["stretched"], [])

    def test_invisible_sprites_reads_the_pixels(self):
        try:
            import PIL  # noqa: F401, PLC0415
        except ImportError:
            self.skipTest("Pillow")
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp, "Assets")
            self.write_png(assets / "UI" / "transparent-block.png", 0)
            self.write_png(assets / "UI" / "selected-tab.png", 255)
            self.write_png(assets / "A" / "twice.png", 0)
            self.write_png(assets / "B" / "twice.png", 128)  # two files of one name, one drawn: not skipped
            self.assertEqual(ul.invisible_sprites(tmp, {"transparent-block", "selected-tab", "twice", "missing"}),
                             {"transparent-block"})
            self.assertEqual(ul.invisible_sprites(None, {"transparent-block"}), set())

    def test_the_shape_command_drops_a_transparent_hit_area_with_the_repo(self):
        try:
            import PIL  # noqa: F401, PLC0415
        except ImportError:
            self.skipTest("Pillow")
        import contextlib  # noqa: PLC0415
        import io  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as tmp:
            self.write_png(Path(tmp, "Assets", "Art", "UI", "UI2", "transparent-block.png"), 0)
            census = Path(tmp, "a-1920-projector-off-layout.json")
            census.write_text(json.dumps({"screen": [1920, 1080], "elements": [dict(self.QUIET)]}), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(0, ul.main(["shape", str(census), "--repo", tmp]))
            self.assertIn("Shape: 0 stretched", out.getvalue())
            self.assertIn("not judged: transparent-block: every pixel transparent", out.getvalue())

    def test_the_1920_light_panel_is_mostly_empty(self):
        found = ul.shape(self.fixture("w1386-1920-lamp"), self.SPRITES)["sparse"]
        self.assertEqual([s["path"].split("/")[-2:] for s in found], [["LightEntityPanel", "MainPanel"]])
        self.assertGreaterEqual(found[0]["hole"], ul.HOLE_SHARE)

    def test_the_cargo_hold_with_less_coverage_is_not(self):
        out = ul.shape(self.fixture("w1386-1920-cargo-hold"), self.SPRITES)
        self.assertEqual(out["sparse"], [])  # 24 % covered, but its largest hole is 25 %: rows across the whole panel

    def test_a_narrow_dialog_of_many_lines_is_a_wall_of_text(self):
        def dialog(lines):
            return {"screen": [1920, 1080], "elements": [
                el("ConfirmationModalParent", [710, 300, 1210, 780], sprite="background-main"),
                el("ConfirmationModalParent/ConfirmationText", [730, 320, 1190, 700], kind="TextMeshProUGUI", sprite="",
                   text="Content removed from this save", lines=lines, fontSize=16.0)]}
        self.assertEqual(len(ul.shape(dialog(14), self.SPRITES)["walls"]), 1)
        self.assertEqual(ul.shape(dialog(5), self.SPRITES)["walls"], [])

    def test_a_census_without_line_counts_says_walls_are_not_measured(self):
        lines, flagged = ul.shape_lines([("docked", ul.shape(self.fixture("w1386-docked-lamp"), self.SPRITES))])
        self.assertEqual(flagged, 1)
        self.assertIn("walls of text not measured", lines[0])
        self.assertTrue(lines[0].startswith("Shape: 1 stretched, 0 mostly empty, 0 wall(s) of text over 1 census(es)"))

    def test_the_command_exits_one_on_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "Assets" / "UI"
            repo.mkdir(parents=True)
            png = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + (225).to_bytes(4, "big") + (150).to_bytes(4, "big")
            (repo / "SwitchOn.png").write_bytes(png)
            (repo / "SwitchOn.png.meta").write_text("  spriteMode: 1\n  spriteBorder: {x: 0, y: 0, z: 0, w: 0}\n")
            self.assertEqual(ul.sprite_sizes(tmp), {"SwitchOn": (225, 150, False)})
            code = ul.main(["shape", "--repo", tmp, str(HERE / "fixtures" / "w1386-docked-lamp.json")])
        self.assertEqual(code, 1)


class CommandTest(unittest.TestCase):
    def test_check_prints_the_three_lines_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            b, a = Path(tmp) / "before.json", Path(tmp) / "after.json"
            b.write_text(json.dumps(hud(quick_x0=968)), encoding="utf-8")
            a.write_text(json.dumps(hud(quick_x0=946, slideout=True)), encoding="utf-8")
            self.assertEqual(ul.main(["check", "--before", str(b), "--after", str(a)]), 1)
            self.assertEqual(ul.main(["check", "--before", str(b), "--after", str(b)]), 0)


@unittest.skipUnless(importlib.util.find_spec("PIL"), "needs Pillow (the CI runner has none)")
class SamplePanelFillTest(unittest.TestCase):
    FIXTURES = Path(__file__).resolve().parent / "fixtures"

    def test_new_rows_in_a_window_do_not_move_its_colour(self):
        # w1475: the Station Grid window at 1280x800 before and after two new rows; the median pixel read delta E 12.1
        # (the rows shifted the content under it), the window's fill is the same (#133754 against #123654)
        before = ul.sample(self.FIXTURES / "w1475-station-grid-1280-before.png", [0, 0, 567, 432])
        after = ul.sample(self.FIXTURES / "w1475-station-grid-1280-after.png", [0, 0, 567, 432])
        self.assertLess(ul.delta_e(after, before), 3)

    def test_a_recoloured_window_still_reads_far_off(self):
        from PIL import Image  # noqa: PLC0415
        with Image.open(self.FIXTURES / "w1475-station-grid-1280-after.png") as image:
            tinted = Image.eval(image.convert("RGB"), lambda v: min(255, v + 40))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "tinted.png"
            tinted.save(path)
            before = ul.sample(self.FIXTURES / "w1475-station-grid-1280-before.png", [0, 0, 567, 432])
            self.assertGreater(ul.delta_e(ul.sample(path, [0, 0, 567, 432]), before), 10)

    PANEL, CARDS = (44, 82, 108), (18, 52, 76)   # w3237: the Information window's two fills

    def two_fills(self, d, name, panel_rows, rgb=None):
        from PIL import Image  # noqa: PLC0415
        image = Image.new("RGB", (400, 400), rgb or self.CARDS)
        image.paste(Image.new("RGB", (400, panel_rows), self.PANEL if rgb is None else tuple(min(255, v + 40) for v in self.PANEL)))
        path = Path(d) / name
        image.save(path)
        return path

    def test_a_window_with_two_near_equal_fills_does_not_flip_its_colour(self):
        # w3237: the fix's crop had more panel pixels, HEAD's more card pixels; the largest bucket flipped and the
        # Style line read delta E 12.6 for a window that only moved
        with tempfile.TemporaryDirectory() as d:
            before, after = self.two_fills(d, "head.png", 180), self.two_fills(d, "fix.png", 220)
            self.assertGreater(ul.delta_e(ul.sample(before, [0, 0, 400, 400]), ul.sample(after, [0, 0, 400, 400])), 10)
            code, out = Cmd.run(hud(), hud(blueprint_backdrop=True), closed=hud(),
                                extra=["--touched", "BlueprintPanelChild", "--shot", str(after), "--ref-shot", str(before)])
        self.assertRegex(the_line(out, "Style"), r"delta E 0\.\d \(on screen\)")

    # w4223: the Cargo Hold's Auto-Sort switch (on: green track, white knob) cut from a 1280x800 classic still; the
    # switch's census rect inside this 60x40 crop. Its rect is 25x17 px, so the old 4x downscale left 24 pixels.
    SWITCH, SWITCH_RECT = "w4223-cargo-hold-autosort-switch-on.png", [17.6, 13.9, 43.0, 30.8]

    def shifted(self, d, name, levels, grey=False):
        from PIL import Image  # noqa: PLC0415
        with Image.open(self.FIXTURES / self.SWITCH) as image:
            rgb = image.convert("RGB")
        if grey:   # the switch off: its green track drawn grey
            rgb = Image.eval(rgb.convert("L"), lambda v: v).convert("RGB")
        rgb = Image.eval(rgb, lambda v: max(0, min(255, v + levels)))
        path = Path(d) / name
        rgb.save(path)
        return path

    def test_a_small_unchanged_switch_does_not_flip_its_colour_on_a_slight_brightness_change(self):
        # w4223: `check --touched CargoEntityPanel` read the Cargo Hold's switch at delta E 62.2 (on screen) at 1280x800
        # classic while its rect, colour and mean pixel (97,163,138 against 99,166,139) were unchanged: 24 downscaled
        # pixels in 8-level buckets, so a 2- or 3-level shift moved the largest bucket (delta E 45.7 at +3, 47.9 at -2
        # on this crop before the fix). Pairing was not the cause: style() pairs by the full path.
        base = ul.fills(self.FIXTURES / self.SWITCH, self.SWITCH_RECT)
        with tempfile.TemporaryDirectory() as d:
            for levels in (-6, -3, -2, 2, 3, 6):
                moved = ul.fills(self.shifted(d, f"s{levels}.png", levels), self.SWITCH_RECT)
                self.assertLess(ul.fill_distance(moved, base), 3, f"{levels:+d} levels: {base} against {moved}")

    def test_a_switch_turned_off_still_reads_far_off(self):
        base = ul.fills(self.FIXTURES / self.SWITCH, self.SWITCH_RECT)
        with tempfile.TemporaryDirectory() as d:
            off = ul.fills(self.shifted(d, "off.png", 0, grey=True), self.SWITCH_RECT)
        self.assertGreater(ul.fill_distance(off, base), 10, f"{base} against {off}")

    def test_a_recoloured_two_fill_window_still_reads_far_off(self):
        with tempfile.TemporaryDirectory() as d:
            before = self.two_fills(d, "head.png", 180)
            after = self.two_fills(d, "fix.png", 220, rgb=(60, 100, 140))
            near = min(ul.delta_e(a, b) for a in ul.fills(after, [0, 0, 400, 400]) for b in ul.fills(before, [0, 0, 400, 400]))
        self.assertGreater(near, 10)


class SampleWithoutPillowTest(unittest.TestCase):
    def test_a_missing_pillow_says_how_to_get_it(self):
        # w807: a bare "ModuleNotFoundError: No module named 'PIL'" was all a Mac with no Pillow printed
        saved = sys.modules.get("PIL", False)
        sys.modules["PIL"] = None  # makes `from PIL import Image` raise ImportError
        try:
            with self.assertRaises(SystemExit) as raised:
                ul.sample("nowhere.png", [0, 0, 10, 10])
        finally:
            if saved is False:
                sys.modules.pop("PIL", None)
            else:
                sys.modules["PIL"] = saved
        self.assertIn("pillow", str(raised.exception).lower())
        self.assertIn("venv", str(raised.exception))


class HudDataTest(unittest.TestCase):
    """w2998: hud-pins.json and hud-clusters.json live in the game repo; hud_data finds them from the environment or from
    a game checkout above the working directory, and only when a command needs one."""

    NAMES = ("hud-pins.json", "hud-clusters.json")

    def setUp(self):
        self.saved = {key: os.environ.pop(key, None) for key in ("FF_HUD_DATA", "FF_GAME_REPO")}
        self.cwd = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()

    def tearDown(self):
        os.chdir(self.cwd)
        for key, value in self.saved.items():
            os.environ.pop(key, None)
            if value is not None:
                os.environ[key] = value
        self.tmp.cleanup()

    def checkout(self, name):
        folder = self.root / name / "scripts" / "nightly" / "ui_layout"
        folder.mkdir(parents=True)
        for file in self.NAMES:
            (folder / file).write_text("{}", encoding="utf-8")
        return folder

    def test_a_game_checkout_above_the_working_directory_is_found(self):
        folder = self.checkout("game")
        nested = self.root / "game" / "Assets" / "Scripts"
        nested.mkdir(parents=True)
        os.chdir(nested)
        self.assertEqual(ul.hud_data("hud-pins.json"), folder / "hud-pins.json")
        self.assertEqual(ul.default_clusters(), folder / "hud-clusters.json")

    def test_ff_game_repo_wins_over_the_walk(self):
        self.checkout("here")
        there = self.checkout("there")
        os.chdir(self.root / "here")
        os.environ["FF_GAME_REPO"] = str(self.root / "there")
        self.assertEqual(ul.default_pins(), there / "hud-pins.json")

    def test_ff_hud_data_wins_over_ff_game_repo(self):
        self.checkout("there")
        data = self.root / "data"
        data.mkdir()
        (data / "hud-pins.json").write_text("{}", encoding="utf-8")
        os.environ["FF_GAME_REPO"] = str(self.root / "there")
        os.environ["FF_HUD_DATA"] = str(data)
        self.assertEqual(ul.default_pins(), data / "hud-pins.json")

    def test_with_nothing_found_a_command_stops_with_the_message_and_import_still_works(self):
        import subprocess
        census = self.root / "census.json"
        census.write_text(json.dumps({"elements": []}), encoding="utf-8")
        env = {key: value for key, value in os.environ.items() if key not in ("FF_HUD_DATA", "FF_GAME_REPO")}
        script = HERE.parent / "ui_layout.py"
        imported = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, {str(HERE.parent)!r}); import ui_layout"],
                                  cwd=self.root, env=env, capture_output=True, text=True)
        self.assertEqual(imported.returncode, 0, imported.stderr)
        ran = subprocess.run([sys.executable, str(script), "pins", str(census)], cwd=self.root, env=env,
                             capture_output=True, text=True)
        self.assertNotEqual(ran.returncode, 0)
        self.assertIn("scripts/nightly/ui_layout/ (w2998)", ran.stderr)
        self.assertIn("set FF_GAME_REPO, or pass --pins/--clusters", ran.stderr)
        self.assertEqual(len(ran.stderr.strip().splitlines()), 1, ran.stderr)

    def test_an_explicit_pins_file_needs_no_game_checkout(self):
        import contextlib
        import io
        census = self.root / "census.json"
        census.write_text((HERE / "fixtures" / "w894-develop-1920-classic.json").read_text(encoding="utf-8"), encoding="utf-8")
        os.chdir(self.root)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ul.main(["pins", str(census), "--pins", str(HERE / "fixtures" / "hud-pins.json")])
        self.assertIn("Pinned:", out.getvalue())


class PinHighlightFrameTest(unittest.TestCase):
    """w3069: the tutorial highlight frame (StationControls/RedAlertFrame/AlertCompact) hangs 7 to 10 px below the station
    controls while "Manually move or land any station" is up. The Station Info pin read it as part of the controls and
    broke on 'bottoms level' in every docked d1 census. MEASURED: w3063's census, built player, 1280x720 docked."""

    SPEC = json.loads((HERE / "fixtures" / "hud-pins.json").read_text(encoding="utf-8"))
    PIN = next(p for p in SPEC["pins"] if p["name"] == "Station Info")

    def census(self):
        return ul.load(HERE / "fixtures" / "w3063-d1-cc-alerts-chat-layout.json")

    def test_the_fixture_has_the_frame_below_the_controls(self):
        c = self.census()
        self.assertLess(ul.find(c, "StationControls", ("RedAlertFrame",))[3], ul.find(c, "StationControls")[3] - 5)

    def test_station_info_reads_ok_with_the_highlight_frame_up(self):
        self.assertEqual(ul.pin_check(self.census(), self.PIN)[0], "ok")

    def test_no_pin_of_the_census_is_broken(self):
        c = self.census()
        self.assertEqual([p["name"] for p in self.SPEC["pins"] if ul.pin_check(c, p)[0] == "broken"], [])

    def test_a_real_break_still_fails(self):
        # The controls moved under Station Info: shift everything at or under StationControls left onto it.
        c = self.census()
        dx = ul.find(c, "BuildInfoPanel")[0] - ul.find(c, "StationControls")[0] + 20
        for e in c["elements"]:
            if "StationControls" in e["path"].split("/"):
                for key in ("rect", "visible"):
                    if e.get(key):
                        e[key] = [e[key][0] + dx, e[key][1], e[key][2] + dx, e[key][3]]
        verdict, what = ul.pin_check(c, self.PIN)
        self.assertEqual(verdict, "broken", what)


class ChildPopupTest(unittest.TestCase):
    """w4504: the Circuit Module's entity picker opened over its own window was flagged as an overlap. lothsahn: "These are
    popup dialogs from the prior window where the user has to make a selection and then returns to the prior window. Never
    worry about overlap in cases like this." A popup over the window that opened it is a `child popup`, by design; the same
    popup over an unrelated window or a HUD block is still graded."""
    CIRCUIT, PICKER = "CircuitEntityPanel/MainPanel", "Modal/LogisticsRequestFilterPanel/Background"
    GRID = "StationGridEntityPanel/MainPanel"

    def statuses(self, census, spec=SPEC):
        return {(o["a"].split("/")[-1], o["b"].split("/")[-1]): o["status"] for o in ul.window_overlaps(census, spec)}

    def pair(self, census, a, b, spec=SPEC):
        found = [o for o in ul.window_overlaps(census, spec) if {a, b} <= {o["a"].split("/")[-1], o["b"].split("/")[-1]}]
        self.assertEqual(1, len(found), ul.window_overlaps(census, spec))
        return found[0]

    def test_a_picker_over_the_window_that_opened_it_is_a_child_popup(self):
        census = screen((self.CIRCUIT, [600, 100, 1000, 600]), (self.PICKER, [650, 150, 900, 500]))
        found = self.pair(census, "CircuitEntityPanel", "LogisticsRequestFilterPanel")
        self.assertEqual("child popup", found["status"])
        self.assertIn("lothsahn", found["why"])

    def test_the_same_picker_over_an_unrelated_window_is_still_graded(self):
        # the picker's own window sits clear on the left; the picker reaches over the Station Grid as well
        census = screen((self.CIRCUIT, [100, 100, 500, 600]), (self.GRID, [700, 100, 1100, 600]),
                        (self.PICKER, [300, 150, 800, 500]))
        self.assertEqual("child popup", self.pair(census, "CircuitEntityPanel", "LogisticsRequestFilterPanel")["status"])
        self.assertEqual("not allowed", self.pair(census, "StationGridEntityPanel", "LogisticsRequestFilterPanel")["status"])

    def test_a_picker_over_a_hud_block_is_still_graded(self):
        census = screen((STATION_INFO, [900, 560, 1180, 700]), (self.CIRCUIT, [100, 100, 500, 600]),
                        (self.PICKER, [300, 150, 1000, 650]))
        found = [o for o in ul.window_overlaps(census, SPEC) if o["kind"] == "window x HUD"]
        self.assertEqual(["not allowed"], [o["status"] for o in found], found)

    def test_a_named_parent_wins_over_the_largest_cover(self):
        # the picker covers more of the Station Grid, but hud-clusters.json names the Circuit window as its opener
        spec = json.loads(json.dumps(SPEC))
        spec["childPopups"] = {"parents": [{"popup": "LogisticsRequestFilterPanel", "parents": ["CircuitEntityPanel"]}]}
        census = screen((self.CIRCUIT, [100, 100, 500, 600]), (self.GRID, [520, 100, 1100, 600]),
                        (self.PICKER, [450, 150, 900, 500]))
        self.assertEqual("child popup", self.pair(census, "CircuitEntityPanel", "LogisticsRequestFilterPanel", spec)["status"])
        self.assertEqual("not allowed", self.pair(census, "StationGridEntityPanel", "LogisticsRequestFilterPanel", spec)["status"])
        self.assertEqual("child popup", self.pair(census, "StationGridEntityPanel", "LogisticsRequestFilterPanel")["status"])

    def test_check_passes_a_picker_opened_over_its_window_with_no_standing_note(self):
        before = screen((self.CIRCUIT, [600, 100, 1000, 600]))
        after = screen((self.CIRCUIT, [600, 100, 1000, 600]), (self.PICKER, [650, 150, 900, 500]))
        code, out = Cmd.run(before, after, spec=SPEC)
        line = the_line(out, "Window overlaps")
        self.assertIn("0 not allowed after", line)
        self.assertIn("0 new", line)
        self.assertIn("0 standing", line)
        self.assertIn("1 child popup", line)
        self.assertIn("CHILD POPUP", out)
        # the control: the same picker over an unrelated window that the before census did not hold is a new overlap
        grid = screen((self.CIRCUIT, [100, 100, 500, 600]), (self.GRID, [700, 100, 1100, 600]))
        code, out = Cmd.run(grid, screen((self.CIRCUIT, [100, 100, 500, 600]), (self.GRID, [700, 100, 1100, 600]),
                                         (self.PICKER, [300, 150, 800, 500])), spec=SPEC)
        self.assertEqual(1, code)
        self.assertIn("1 new", the_line(out, "Window overlaps"))

    def test_text_of_the_opener_under_its_picker_is_not_covered_text(self):
        label = dict(path=f"{GP}/{self.CIRCUIT}/Title", kind="TextMeshProUGUI", rect=[320, 160, 580, 190],
                     visible=[320, 160, 580, 190], color="#FFFFFFFF", alpha=1.0, sprite="", raycast=False, selectable=False,
                     maskOnly=False, canvasOrder=0, depth=1000.5, text="Circuit Module", textRect=[320, 160, 580, 190])
        grid_label = dict(label, path=f"{GP}/{self.GRID}/Title", text="Station Grid", depth=1001.5)
        for case, extra, expect in (("opener", [], []), ("unrelated", [(self.GRID, [700, 100, 1100, 600])], ["Station Grid"])):
            census = screen((self.CIRCUIT, [300, 100, 700, 600]), *extra, (self.PICKER, [450, 150, 800, 500]))
            census["elements"].insert(1, label)
            if extra:
                grid_label.update(rect=[720, 160, 880, 190], visible=[720, 160, 880, 190], textRect=[720, 160, 880, 190])
                census["elements"].insert(3, grid_label)
            found = [f["text"] for f in ul.covered_text(census, OPENED, spec=SPEC)]
            self.assertEqual(expect, found, case)
            self.assertIn("Circuit Module", [f["text"] for f in ul.covered_text(census, OPENED)], case)


if __name__ == "__main__":
    unittest.main()
