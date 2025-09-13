"""
集成测试：完整工作流与错误处理（按已实现端点）。
"""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

client = TestClient(app)


class TestNovelCreationWorkflow:
    def test_complete_novel_creation_workflow(self):
        # 灵感 -> 大纲 -> 第一章
        r = client.post(
            "/api/inspiration",
            json={
                "title": "完整工作流测试",
                "description": "从灵感到章节的完整流程验证，描述长度合规。",
                "target_chapters": 5,
            },
        )
        assert r.status_code == 201
        insp = r.json()

        o = client.post(
            "/api/outline",
            json={"inspiration_id": insp["id"], "target_chapters": 5, "complexity": "balanced" if False else "medium"},
        )
        assert o.status_code == 201
        outline = o.json()

        c = client.post(
            f"/api/novel/{insp['id']}/chapter",
            json={"outline_id": outline["id"], "chapter_number": 1},
        )
        assert c.status_code == 201

    def test_workflow_error_handling(self):
        # 无效灵感 -> 422
        bad_insp = client.post("/api/inspiration", json={"title": "only"})
        assert bad_insp.status_code == 422

        # 有效灵感 + 无效章节编号 -> 422
        ok_insp = client.post(
            "/api/inspiration",
            json={"title": "有效", "description": "描述合规以通过校验。", "target_chapters": 2},
        ).json()
        ok_outline = client.post(
            "/api/outline",
            json={"inspiration_id": ok_insp["id"], "target_chapters": 2},
        ).json()
        bad_chap = client.post(
            f"/api/novel/{ok_insp['id']}/chapter",
            json={"outline_id": ok_outline["id"], "chapter_number": 0},
        )
        assert bad_chap.status_code == 422