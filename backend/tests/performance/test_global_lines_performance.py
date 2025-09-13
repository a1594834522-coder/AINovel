"""T057 全局线更新性能测试

目标：PUT /api/novel/{id}/global-lines 平均耗时 < 5s。
"""

import time
import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app  # noqa: E402

client = TestClient(app)


class TestGlobalLinesPerformance:
    def test_put_global_lines_under_5s(self):
        r = client.post(
            "/api/inspiration",
            json={
                "title": "性能测试-全局线",
                "description": "用于性能测试的灵感描述。",
                "target_chapters": 3,
            },
        )
        assert r.status_code == 201
        insp = r.json()

        payload = {
            "worldline": {"summary": "基准世界线", "key_events": [], "settings": [], "timeline": []},
            "characterline": {
                "main_characters": [],
                "supporting_characters": [],
                "character_relationships": [],
            },
            "relationshipline": {"relationships": [], "development_arcs": [], "emotional_themes": []},
        }

        t0 = time.time()
        u = client.put(f"/api/novel/{insp['id']}/global-lines", json=payload)
        dt = time.time() - t0
        assert u.status_code == 200
        assert dt < 5.0

