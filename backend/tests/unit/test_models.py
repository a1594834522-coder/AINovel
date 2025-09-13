"""模型单元测试（T051）

验证 Pydantic 模型的关键校验规则。
"""

import pytest
from pydantic import ValidationError

from models.inspiration import InspirationCreate
from models.outline import OutlineCreate
from models.chapter import ChapterCreate
from models.global_lines import GlobalLinesCreate, Worldline, Characterline, Relationshipline


def test_inspiration_create_validation():
    # 合法
    ok = InspirationCreate(title="测试标题", description="足够长的描述文本1234567890", target_chapters=10)
    assert ok.target_chapters == 10

    # 章节数越界
    with pytest.raises(ValidationError):
        InspirationCreate(title="a", description="足够长的描述文本", target_chapters=0)


def test_outline_create_validation():
    # 合法
    ok = OutlineCreate(inspiration_id="insp-1", target_chapters=5, complexity="medium", pacing="balanced")
    assert ok.complexity in {"simple", "medium", "complex"}

    # 非法 complexity
    with pytest.raises(ValidationError):
        OutlineCreate(inspiration_id="x", target_chapters=5, complexity="invalid", pacing="balanced")


def test_chapter_create_validation():
    # 合法
    ok = ChapterCreate(outline_id="ol-1", chapter_number=1, writing_style="detailed")
    assert ok.chapter_number == 1

    # 非法写作风格
    with pytest.raises(ValidationError):
        ChapterCreate(outline_id="ol-1", chapter_number=1, writing_style="bad-style")


def test_global_lines_create_validation():
    payload = GlobalLinesCreate(
        worldline=Worldline(summary="", key_events=[], settings=[]),
        characterline=Characterline(main_characters=[], supporting_characters=[]),
        relationshipline=Relationshipline(relationships=[], development_arcs=[]),
    )
    assert payload.worldline.key_events == []

