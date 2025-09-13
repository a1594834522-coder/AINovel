"""
集成测试：用户修改影响创作（简化为与已实现端点一致的可验证场景）。
"""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

client = TestClient(app)


class TestUserModificationWorkflow:
    def test_user_modification_impact_on_chapter_creation(self):
        # 创建灵感与大纲
        r = client.post(
            "/api/inspiration",
            json={
                "title": "用户修改影响测试",
                "description": "用于测试修改全局线后继续创作章节的流程。",
                "target_chapters": 4,
            },
        )
        assert r.status_code == 201
        insp = r.json()
        o = client.post(
            "/api/outline",
            json={"inspiration_id": insp["id"], "target_chapters": 4, "complexity": "medium"},
        ).json()

        # 先创建第 1 章
        c1 = client.post(
            f"/api/novel/{insp['id']}/chapter",
            json={"outline_id": o["id"], "chapter_number": 1},
        )
        assert c1.status_code == 201

        # 用户修改全局线（PUT 合法结构）
        put_payload = {
            "worldline": {"summary": "新增设定", "key_events": [], "settings": [], "timeline": []},
            "characterline": {
                "main_characters": [],
                "supporting_characters": [],
                "character_relationships": [],
            },
            "relationshipline": {
                "relationships": [],
                "development_arcs": [],
                "emotional_themes": [],
            },
        }
        u = client.put(f"/api/novel/{insp['id']}/global-lines", json=put_payload)
        assert u.status_code == 200

        # 再创建第 2 章，验证仍可正常创作
        c2 = client.post(
            f"/api/novel/{insp['id']}/chapter",
            json={"outline_id": o["id"], "chapter_number": 2},
        )
        assert c2.status_code == 201

    def test_invalid_global_lines_update_returns_422(self):
        r = client.post(
            "/api/inspiration",
            json={
                "title": "无效全局线更新测试",
                "description": "发送不符合契约结构的更新应返回 422。",
                "target_chapters": 3,
            },
        )
        insp = r.json()
        bad = client.put(
            f"/api/novel/{insp['id']}/global-lines", json={"main_plot": "invalid"}
        )
        assert bad.status_code == 422