"""T056 章节生成性能测试

目标：POST /api/novel/{id}/chapter 平均耗时 < 30s（本地应远小于该阈值）。
"""

import time
import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app  # noqa: E402

client = TestClient(app)


class TestChapterPerformance:
    def test_create_chapter_under_30s(self):
        r = client.post(
            "/api/inspiration",
            json={
                "title": "性能测试-章节",
                "description": "用于性能基线的描述文本，足够长以通过校验。",
                "target_chapters": 5,
            },
        )
        assert r.status_code == 201
        insp = r.json()

        o = client.post(
            "/api/outline",
            json={"inspiration_id": insp["id"], "target_chapters": 5, "complexity": "medium"},
        )
        assert o.status_code == 201
        outline = o.json()

        t0 = time.time()
        c = client.post(
            f"/api/novel/{insp['id']}/chapter",
            json={"outline_id": outline["id"], "chapter_number": 1, "writing_style": "detailed"},
        )
        dt = time.time() - t0
        assert c.status_code == 201
        # 目标阈值（本地实现应远小于此值）
        assert dt < 30.0

