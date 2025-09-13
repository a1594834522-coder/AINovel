"""
合约测试 for POST /api/inspiration
测试API合约符合OpenAPI规范
"""

import pytest
import sys
from pathlib import Path
from httpx import AsyncClient

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))
from main import app

# 创建测试客户端
from fastapi.testclient import TestClient
client = TestClient(app)


class TestInspirationPostContract:
    """POST /api/inspiration 端点合约测试"""

    def test_post_inspiration_contract(self):
        """测试POST /api/inspiration符合合约规范"""
        # 测试请求体验证 - 缺少必填字段应该失败
        response = client.post(
            "/api/inspiration",
            json={
                "title": "测试灵感"
                # 缺少description和target_chapters
            }
        )
        assert response.status_code == 422, "缺少必填字段应该返回422错误"

    def test_post_inspiration_valid_request(self):
        """测试有效的灵感创建请求"""
        response = client.post(
            "/api/inspiration",
            json={
                "title": "AI的情感觉醒",
                "description": "一个关于人工智能获得情感和自我意识的故事",
                "target_chapters": 12,
                "genre": ["科幻", "情感"],
                "style": "文学性较强"
            }
        )
        # 端点已实现，应该返回201 Created
        assert response.status_code == 201, "有效请求应该返回201 Created"
        
        # 验证响应结构
        data = response.json()
        assert "id" in data, "响应应该包含id字段"
        assert data["title"] == "AI的情感觉醒", "标题应该匹配"
        assert data["target_chapters"] == 12, "章节数应该匹配"

    def test_post_inspiration_invalid_chapters(self):
        """测试无效的章节数验证"""
        response = client.post(
            "/api/inspiration",
            json={
                "title": "测试",
                "description": "测试描述",
                "target_chapters": 0  # 无效的章节数
            }
        )
        assert response.status_code == 422, "无效章节数应该返回422错误"

    def test_post_inspiration_response_schema(self):
        """测试响应格式符合合约"""
        response = client.post(
            "/api/inspiration",
            json={
                "title": "测试灵感",
                "description": "测试描述",
                "target_chapters": 5
            }
        )
        
        # 检查响应内容类型
        assert "content-type" in response.headers
        assert "application/json" in response.headers["content-type"]

        # 如果端点实现，应该检查响应结构
        if response.status_code == 201:
            data = response.json()
            assert "id" in data, "响应应该包含id字段"
            assert "title" in data, "响应应该包含title字段"
            assert "description" in data, "响应应该包含description字段"
            assert "target_chapters" in data, "响应应该包含target_chapters字段"
            assert "created_at" in data, "响应应该包含created_at字段"
            assert "updated_at" in data, "响应应该包含updated_at字段"

    def test_post_inspiration_genre_validation(self):
        """测试题材类型数组验证"""
        # 测试无效的题材类型格式
        response = client.post(
            "/api/inspiration",
            json={
                "title": "测试",
                "description": "测试描述",
                "target_chapters": 5,
                "genre": "不是数组"  # 应该是数组
            }
        )
        assert response.status_code == 422, "无效的genre格式应该返回422错误"


if __name__ == "__main__":
    # 允许直接运行测试
    pytest.main([__file__, "-v"])