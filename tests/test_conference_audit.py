import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "scripts"))
from audit_conference_composition import audit  # noqa: E402
from build_styled_pptx import build_pptx  # noqa: E402
from pptx import Presentation  # noqa: E402


STYLE = {
    "ux_mode": "conference_pitch",
    "colors": {"background": "#FFFFFF", "text_primary": "#111111", "text_muted": "#333333", "accent": "#006666"},
    "typography": {"heading_font": "Arial", "body_font": "Arial", "title_pt": 36, "body_pt": 20, "caption_pt": 12, "kpi_number_pt": 32},
    "layout_grammar": {"margin_x_pct": 5, "margin_y_pct": 6, "target_whitespace_ratio": 0.5},
}
COMPOSITION = {
    "deck_chrome": {"enabled": True, "font_size_pt": 12, "header_text": "Agenda", "show_slide_number": False},
    "slides": [{
        "slide_id": "s1", "slide_role": "content", "background_hex": "#FFFFFF",
        "elements": [{
            "id": "title", "type": "text", "x_pct": 6, "y_pct": 8,
            "w_pct": 80, "h_pct": 12, "content": "One clear conclusion",
            "style": {"text_role": "title", "font_size_pt": 36, "color_hex": "#111111"},
        }],
    }],
}


class ConferenceAuditTests(unittest.TestCase):
    def test_valid_slide_passes(self):
        self.assertEqual(audit(STYLE, COMPOSITION)["critical_violations"], [])

    def test_pptx_builder_accepts_valid_conference_slide(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "deck.pptx"
            build_pptx(STYLE, COMPOSITION, str(path))
            self.assertEqual(len(Presentation(str(path)).slides), 1)

    def test_small_low_contrast_crowded_slide_fails(self):
        deck = copy.deepcopy(COMPOSITION)
        title = deck["slides"][0]["elements"][0]
        title["content"] = "word " * 40
        title["style"].update({"font_size_pt": 16, "color_hex": "#DDDDDD"})
        title["x_pct"] = 2
        deck["deck_chrome"]["font_size_pt"] = 9.5
        errors = audit(STYLE, deck)["critical_violations"]
        self.assertTrue(any("visible words exceed" in error for error in errors))
        self.assertTrue(any("title 16pt" in error for error in errors))
        self.assertTrue(any("contrast" in error for error in errors))
        self.assertTrue(any("safe margin" in error for error in errors))
        self.assertTrue(any("deck_chrome" in error for error in errors))

    def test_conference_style_schema_rejects_small_body(self):
        schema = json.loads((ROOT / "schemas" / "style_dna.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft7Validator.check_schema(schema)
        validator = jsonschema.Draft7Validator(schema)
        fragment = {"ux_mode": "conference_pitch", "typography": {"body_pt": 12}}
        errors = list(validator.iter_errors(fragment))
        self.assertTrue(any("body_pt" in str(error) for error in errors))


if __name__ == "__main__":
    unittest.main()
