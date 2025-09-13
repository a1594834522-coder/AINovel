"""
错误处理与异常场景测试：验证系统在异常输入或边界情况下的健壮性与可预期性。
与规范对齐：
- 无效 JSON -> 422
- 请求体缺字段/类型错误 -> 422
- GET 全局线：未知 novel_id 可返回默认值 200（或实现为 404）
"""

import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# 添加 src 到路径（tests 以 backend 为 rootdir）
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

client = TestClient(app)


class TestErrorHandlingScenarios:
    def test_malformed_json_requests(self):
        # 1) 非法 JSON
        r = client.post(
            "/api/inspiration",
            data="{invalid json}",
            headers={"content-type": "application/json"},
        )
        assert r.status_code == 422

        # 2) 声称 JSON 但 body 不是 JSON
        r = client.post(
            "/api/inspiration",
            data="not json at all",
            headers={"content-type": "application/json"},
        )
        assert r.status_code == 422

        # 3) 缺少 content-type
        r = client.post("/api/inspiration", data='{"title": "test"}')
        assert r.status_code in [201, 422, 415]

        # 4) 表单而非 JSON
        r = client.post(
            "/api/inspiration",
            data="title=test&description=test",
            headers={"content-type": "application/x-www-form-urlencoded"},
        )
        assert r.status_code == 422

    def test_validation_error_responses(self):
        cases = [
            {"payload": {"title": "只有标题"}},
            {
                "payload": {
                    "title": "类型错误",
                    "description": "测试",
                    "target_chapters": "not-int",
                }
            },
            {
                "payload": {
                    "title": "范围测试",
                    "description": "测试",
                    "target_chapters": 0,
                }
            },
            {
                "payload": {
                    "title": "数组类型错误",
                    "description": "测试",
                    "target_chapters": 5,
                    "genre": "should-be-array",
                }
            },
        ]

        for c in cases:
            r = client.post("/api/inspiration", json=c["payload"])
            assert r.status_code == 422
            data = r.json()
            assert "detail" in data

    def test_resource_not_found_or_default(self):
        # GET 未知 novel 的全局线：实现可能返回 200(默认) 或 404
        r = client.get("/api/novel/non-existent-id-12345/global-lines")
        assert r.status_code in [200, 404]

        # PUT 结构无效：按规范应 422
        r = client.put(
            "/api/novel/non-existent-id-67890/global-lines",
            json={"main_plot": "测试主线"},
        )
        assert r.status_code == 422