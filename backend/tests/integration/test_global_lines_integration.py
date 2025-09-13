"""
集成测试：全局线读写流程（对齐契约）。
"""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

client = TestClient(app)


class TestGlobalLinesWorkflowExpect200:
    def test_get_then_put_global_lines(self):
        # 先创建一个灵感，作为 novel_id 的来源
        r = client.post(
            "/api/inspiration",
            json={
                "title": "全局线测试小说",
                "description": "用于测试全局线 API",
                "target_chapters": 3,
            },
        )
        assert r.status_code == 201
        novel_id = r.json()["id"]

        # GET 应返回 200（默认全局线）
        g = client.get(f"/api/novel/{novel_id}/global-lines")
        assert g.status_code == 200
        body = g.json()
        for k in ("worldline", "characterline", "relationshipline", "updated_at"):
            assert k in body

        # PUT 合法结构应 200
        payload = {
            "worldline": {"summary": "世界观", "key_events": [], "settings": [], "timeline": []},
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
        u = client.put(f"/api/novel/{novel_id}/global-lines", json=payload)
        assert u.status_code == 200
        data = u.json()
        assert data["worldline"]["summary"] == "世界观"

    def test_put_invalid_payload_returns_422(self):
        novel_id = "test-novel-invalid"
        bad = client.put(
            f"/api/novel/{novel_id}/global-lines", json={"main_plot": "无效结构"}
        )
        assert bad.status_code == 422