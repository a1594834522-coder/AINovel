"""
合约测试 for POST /api/outline
测试大纲生成API合约符合OpenAPI规范
"""

import pytest
import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

# 创建测试客户端
from fastapi.testclient import TestClient
client = TestClient(app)


class TestOutlinePostContract:
    """POST /api/outline 端点合约测试"""

    def test_post_outline_contract(self):
        """测试POST /api/outline符合合约规范"""
        # 测试请求体验证 - 缺少必填字段应该失败
        response = client.post(
            "/api/outline",
            json={
                "inspiration_id": "test-id"
                # 缺少target_chapters
            }
        )
        assert response.status_code == 422, "缺少必填字段应该返回422错误"

    def test_post_outline_valid_request(self):
        """测试有效的大纲生成请求"""
        response = client.post(
            "/api/outline",
            json={
                "inspiration_id": "insp-123456",
                "target_chapters": 12,
                "complexity": "medium",
                "pacing": "balanced"
            }
        )
        # 端点已实现，应该返回201 Created
        assert response.status_code == 201, "有效请求应该返回201 Created"
        
        # 验证响应结构
        data = response.json()
        assert "id" in data, "响应应该包含id字段"
        assert "chapters" in data, "响应应该包含chapters数组"
        assert len(data["chapters"]) == 12, "应该生成12个章节"

    def test_post_outline_invalid_chapters(self):
        """测试无效的章节数验证"""
        response = client.post(
            "/api/outline",
            json={
                "inspiration_id": "insp-123456",
                "target_chapters": 0  # 无效的章节数
            }
        )
        assert response.status_code == 422, "无效章节数应该返回422错误"

    def test_post_outline_response_schema(self):
        """测试响应格式符合合约"""
        response = client.post(
            "/api/outline",
            json={
                "inspiration_id": "insp-123456",
                "target_chapters": 8
            }
        )
        
        # 检查响应内容类型
        assert "content-type" in response.headers
        assert "application/json" in response.headers["content-type"]

        # 如果端点实现，应该检查响应结构
        if response.status_code == 201:
            data = response.json()
            assert "id" in data, "响应应该包含id字段"
            assert "inspiration_id" in data, "响应应该包含inspiration_id字段"
            assert "target_chapters" in data, "响应应该包含target_chapters字段"
            assert "chapters" in data, "响应应该包含chapters数组"
            assert "created_at" in data, "响应应该包含created_at字段"
            assert "updated_at" in data, "响应应该包含updated_at字段"

    def test_post_outline_complexity_validation(self):
        """测试复杂度参数验证"""
        # 测试无效的复杂度值
        response = client.post(
            "/api/outline",
            json={
                "inspiration_id": "insp-123456",
                "target_chapters": 8,
                "complexity": "invalid_value"  # 无效的复杂度值
            }
        )
        assert response.status_code == 422, "无效的complexity值应该返回422错误"


if __name__ == "__main__":
    # 允许直接运行测试
    pytest.main([__file__, "-v"])