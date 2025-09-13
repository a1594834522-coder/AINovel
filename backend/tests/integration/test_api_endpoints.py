"""
API 端到端与性能基准测试（与规范一致）。
"""

import time
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

client = TestClient(app)


class TestAPIEndpointToEndpoint:
    def test_inspiration_to_outline_chain(self):
        # 1) 创建灵感
        payload = {
            "title": "科幻冒险：星际迷航",
            "description": "关于探索与抉择的太空史诗，满足最小长度要求。",
            "target_chapters": 10,
            "genre": ["科幻", "冒险"],
            "style": "硬科幻"
        }
        t0 = time.time()
        r1 = client.post("/api/inspiration", json=payload)
        t_ins = time.time() - t0
        assert r1.status_code == 201
        insp = r1.json()

        # 2) 基于灵感生成大纲
        t1 = time.time()
        r2 = client.post(
            "/api/outline",
            json={
                "inspiration_id": insp["id"],
                "target_chapters": 10,
                "complexity": "medium",
                "pacing": "fast",
            },
        )
        t_out = time.time() - t1
        assert r2.status_code == 201
        outline = r2.json()
        assert outline["inspiration_id"] == insp["id"]
        assert len(outline["chapters"]) == 10

        # 简单性能断言（本地内存实现应 <1s）
        assert t_ins < 1.0
        assert t_out < 1.0

    def test_chapter_creation_with_context(self):
        r1 = client.post(
            "/api/inspiration",
            json={"title": "魔法学院", "description": "成长物语与友谊的历程，十字以上", "target_chapters": 5},
        )
        insp = r1.json()
        r2 = client.post(
            "/api/outline",
            json={"inspiration_id": insp["id"], "target_chapters": 5, "complexity": "medium"},
        )
        outline = r2.json()

        r3 = client.post(
            f"/api/novel/{insp['id']}/chapter",
            json={"outline_id": outline["id"], "chapter_number": 1, "writing_style": "detailed"},
        )
        assert r3.status_code == 201
        chapter = r3.json()
        assert chapter["content"] and len(chapter["content"]) > 500

    def test_global_lines_crud_operations(self):
        # 创建灵感获取 novel_id
        r = client.post(
            "/api/inspiration",
            json={"title": "全局线小说", "description": "用于全局线测试的有效描述文本", "target_chapters": 3},
        )
        novel_id = r.json()["id"]

        # GET 默认
        g = client.get(f"/api/novel/{novel_id}/global-lines")
        assert g.status_code == 200

        # PUT 合法结构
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

    def test_error_recovery_workflow(self):
        # 先发一个无效请求
        bad = client.post("/api/inspiration", json={"title": "只有标题"})
        assert bad.status_code == 422
        # 再发有效请求应成功
        ok = client.post(
            "/api/inspiration",
            json={"title": "修复后成功", "description": "这是有效的说明文本，长度超过十个字符", "target_chapters": 3},
        )
        assert ok.status_code == 201


class TestPerformanceBenchmark:
    def test_bulk_inspiration_creation(self):
        times = []
        for i in range(10):
            t0 = time.time()
            r = client.post(
                "/api/inspiration",
                json={"title": f"批量{i}", "description": "有效的性能测试描述文本", "target_chapters": 3},
            )
            assert r.status_code == 201
            times.append(time.time() - t0)
        avg = sum(times) / len(times)
        assert avg < 1.0

