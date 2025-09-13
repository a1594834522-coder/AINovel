"""
集成测试：章节创建流程（按已实现端点对齐）。
"""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

client = TestClient(app)


class TestChapterCreationWorkflow:
    def test_complete_chapter_creation_workflow(self):
        # 1) 创建灵感
        r = client.post(
            "/api/inspiration",
            json={
                "title": "虚拟世界的边界",
                "description": "关于虚拟世界与真实意识碰撞的故事，长度足够。",
                "target_chapters": 5,
            },
        )
        assert r.status_code == 201
        insp = r.json()

        # 2) 生成大纲
        o = client.post(
            "/api/outline",
            json={"inspiration_id": insp["id"], "target_chapters": 5, "complexity": "medium"},
        )
        assert o.status_code == 201
        outline = o.json()

        # 3) 创建第一章
        c = client.post(
            f"/api/novel/{insp['id']}/chapter",
            json={"outline_id": outline["id"], "chapter_number": 1, "writing_style": "detailed"},
        )
        assert c.status_code == 201
        body = c.json()
        assert body["chapter_number"] == 1
        assert len(body["content"]) > 500

    def test_sequential_chapter_creation(self):
        r = client.post(
            "/api/inspiration",
            json={
                "title": "连续章节测试",
                "description": "测试连续创建多个章节的流程，描述长度合规。",
                "target_chapters": 3,
            },
        )
        insp = r.json()
        o = client.post(
            "/api/outline",
            json={"inspiration_id": insp["id"], "target_chapters": 3, "complexity": "simple"},
        ).json()

        # 创建三章并验证
        for i in range(1, 4):
            res = client.post(
                f"/api/novel/{insp['id']}/chapter",
                json={"outline_id": o["id"], "chapter_number": i},
            )
            assert res.status_code == 201
            chap = res.json()
            assert chap["chapter_number"] == i

        # 按编号获取第二章
        g = client.get(f"/api/novel/{insp['id']}/chapter/number/2")
        assert g.status_code == 200
        assert g.json()["chapter_number"] == 2