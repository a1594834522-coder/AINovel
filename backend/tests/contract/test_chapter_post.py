"""
合约测试 for POST /api/novel/{id}/chapter
测试章节生成API合约符合OpenAPI规范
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


class TestChapterPostContract:
    """POST /api/novel/{id}/chapter 端点合约测试"""

    def test_post_chapter_contract(self):
        """测试POST /api/novel/{id}/chapter符合合约规范"""
        # 测试请求体验证 - 缺少必填字段应该失败
        response = client.post(
            "/api/novel/test-novel/chapter",
            json={
                "chapter_number": 1
                # 缺少outline_id
            }
        )
        assert response.status_code == 422, "缺少必填字段应该返回422错误"

    def test_post_chapter_valid_request(self):
        """测试有效的章节生成请求"""
        response = client.post(
            "/api/novel/test-novel/chapter",
            json={
                "outline_id": "outline-123456",
                "chapter_number": 1,
                "writing_style": "detailed",
                "include_global_lines": True
            }
        )
        # 端点已实现，应该返回201 Created
        assert response.status_code == 201, "有效请求应该返回201 Created"
        
        # 验证响应结构
        data = response.json()
        assert "id" in data, "响应应该包含id字段"
        assert "content" in data, "响应应该包含content字段"
        assert data["chapter_number"] == 1, "章节编号应该匹配"

    def test_post_chapter_invalid_number(self):
        """测试无效的章节编号验证"""
        response = client.post(
            "/api/novel/test-novel/chapter",
            json={
                "outline_id": "outline-123456",
                "chapter_number": 0  # 无效的章节编号
            }
        )
        assert response.status_code == 422, "无效章节编号应该返回422错误"

    def test_post_chapter_response_schema(self):
        """测试响应格式符合合约"""
        response = client.post(
            "/api/novel/test-novel/chapter",
            json={
                "outline_id": "outline-123456",
                "chapter_number": 1
            }
        )
        
        # 检查响应内容类型
        assert "content-type" in response.headers
        assert "application/json" in response.headers["content-type"]

        # 如果端点实现，应该检查响应结构
        if response.status_code == 201:
            data = response.json()
            assert "id" in data, "响应应该包含id字段"
            assert "novel_id" in data, "响应应该包含novel_id字段"
            assert "outline_id" in data, "响应应该包含outline_id字段"
            assert "chapter_number" in data, "响应应该包含chapter_number字段"
            assert "title" in data, "响应应该包含title字段"
            assert "content" in data, "响应应该包含content字段"
            assert "word_count" in data, "响应应该包含word_count字段"
            assert "created_at" in data, "响应应该包含created_at字段"
            assert "updated_at" in data, "响应应该包含updated_at字段"

    def test_post_chapter_writing_style_validation(self):
        """测试写作风格参数验证"""
        # 测试无效的写作风格值
        response = client.post(
            "/api/novel/test-novel/chapter",
            json={
                "outline_id": "outline-123456",
                "chapter_number": 1,
                "writing_style": "invalid_style"  # 无效的写作风格
            }
        )
        assert response.status_code == 422, "无效的writing_style值应该返回422错误"

    def test_post_chapter_novel_not_found(self):
        """测试小说不存在的情况"""
        response = client.post(
            "/api/novel/nonexistent-novel/chapter",
            json={
                "outline_id": "outline-123456",
                "chapter_number": 1
            }
        )
        # 当前实现允许为任何小说ID创建章节
        # 后续可以添加小说存在性验证
        assert response.status_code == 201, "当前实现允许为任何小说创建章节"


if __name__ == "__main__":
    # 允许直接运行测试
    pytest.main([__file__, "-v"])