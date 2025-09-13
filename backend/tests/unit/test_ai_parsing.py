import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from services.ai_service import _parse_outline_json, _extract_json_text, _maybe_extract_json_field


def test_extract_json_text_variants():
    raw1 = '{"chapters": [{"chapter_number": 1, "title": "A", "summary": "S"}]}'
    assert _extract_json_text(raw1) == raw1

    raw2 = """
```json
{
  "chapters": [{"chapter_number": 1, "title": "A", "summary": "S"}]
}
```
""".strip()
    assert _extract_json_text(raw2).startswith("{")


def test_parse_outline_json_and_fill():
    raw = '{"chapters": [{"chapter_number": 1, "title": "A", "summary": "S", "key_events": ["k1"]}]}'
    parsed = _parse_outline_json(raw, expected_chapters=3)
    assert parsed and len(parsed) == 3
    assert parsed[0]["title"] == "A"


def test_maybe_extract_json_field():
    raw = '{"content": "Hello World"}'
    assert _maybe_extract_json_field(raw, "content") == "Hello World"

