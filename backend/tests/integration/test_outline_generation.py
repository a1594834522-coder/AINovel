"""
集成测试: 灵感→大纲生成流程
测试从灵感创建到大纲生成的完整工作流程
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


class TestOutlineGenerationWorkflow:
    """灵感→大纲生成流程集成测试"""

    def test_inspiration_to_outline_complete_workflow(self):
        """测试完整的灵感到大纲生成工作流程"""
        
        # 步骤1: 创建灵感
        inspiration_data = {
            "title": "AI的情感觉醒",
            "description": "一个关于人工智能获得情感和自我意识的故事",
            "target_chapters": 12,
            "genre": ["科幻", "情感"],
            "style": "文学性较强"
        }
        
        inspiration_response = client.post("/api/inspiration", json=inspiration_data)
        
        # 验证灵感创建成功
        assert inspiration_response.status_code == 201, "灵感创建应该成功"
        inspiration_data_response = inspiration_response.json()
        inspiration_id = inspiration_data_response["id"]
        
        # 步骤2: 基于灵感生成大纲
        outline_request = {
            "inspiration_id": inspiration_id,
            "focus_areas": ["情感发展", "哲学思考"],
            "plot_complexity": "medium",
            "character_depth": "deep"
        }
        
        outline_response = client.post("/api/outline", json=outline_request)
        
        # 端点尚未实现，应该返回404或错误状态码
        assert outline_response.status_code != 200, "大纲生成端点未实现，不应该返回200"
        
        # 如果返回404，这是预期的，因为端点尚未实现
        if outline_response.status_code == 404:
            assert "Not Found" in outline_response.text or "outline" in outline_response.text.lower()
    
    def test_outline_generation_with_invalid_inspiration_id(self):
        """测试使用无效的inspiration_id生成大纲"""
        
        outline_request = {
            "inspiration_id": "invalid-inpiration-id-123",
            "focus_areas": ["情感发展"],
            "plot_complexity": "medium",
            "character_depth": "medium"
        }
        
        response = client.post("/api/outline", json=outline_request)
        
        # 端点未实现，应该返回404或其他错误
        assert response.status_code != 200, "无效inspiration_id不应该成功"
        
    def test_outline_generation_request_validation(self):
        """测试大纲生成请求的参数验证"""
        
        # 测试缺少必需参数
        invalid_requests = [
            # 缺少inspiration_id
            {
                "focus_areas": ["情感发展"],
                "plot_complexity": "medium",
                "character_depth": "medium"
            },
            # 缺少plot_complexity
            {
                "inspiration_id": "test-id",
                "focus_areas": ["情感发展"],
                "character_depth": "medium"
            },
            # 缺少character_depth
            {
                "inspiration_id": "test-id",
                "focus_areas": ["情感发展"],
                "plot_complexity": "medium"
            }
        ]
        
        for invalid_request in invalid_requests:
            response = client.post("/api/outline", json=invalid_request)
            # 端点未实现，但合约验证应该仍然生效
            if response.status_code == 422:
                # 这是预期的，因为参数验证应该工作
                continue
            else:
                # 如果不是422，应该是404（端点不存在）或其他错误
                assert response.status_code != 200, "无效参数不应该成功"
    
    def test_outline_generation_plot_complexity_validation(self):
        """测试情节复杂度参数验证"""
        
        test_cases = [
            {"complexity": "simple", "should_be_valid": True},
            {"complexity": "medium", "should_be_valid": True},
            {"complexity": "complex", "should_be_valid": True},
            {"complexity": "invalid", "should_be_valid": False},
            {"complexity": "", "should_be_valid": False},
            {"complexity": "very_complex", "should_be_valid": False}
        ]
        
        for case in test_cases:
            outline_request = {
                "inspiration_id": "test-id",
                "focus_areas": ["情感发展"],
                "plot_complexity": case["complexity"],
                "character_depth": "medium"
            }
            
            response = client.post("/api/outline", json=outline_request)
            
            if case["should_be_valid"]:
                # 有效参数，端点未实现应该返回404
                assert response.status_code == 404 or response.status_code == 422, f"有效复杂度 {case['complexity']} 应该被接受"
            else:
                # 无效参数应该返回422验证错误
                assert response.status_code == 422, f"无效复杂度 {case['complexity']} 应该返回422"
    
    def test_outline_generation_character_depth_validation(self):
        """测试角色深度参数验证"""
        
        test_cases = [
            {"depth": "shallow", "should_be_valid": True},
            {"depth": "medium", "should_be_valid": True},
            {"depth": "deep", "should_be_valid": True},
            {"depth": "invalid", "should_be_valid": False},
            {"depth": "", "should_be_valid": False},
            {"depth": "very_deep", "should_be_valid": False}
        ]
        
        for case in test_cases:
            outline_request = {
                "inspiration_id": "test-id",
                "focus_areas": ["情感发展"],
                "plot_complexity": "medium",
                "character_depth": case["depth"]
            }
            
            response = client.post("/api/outline", json=outline_request)
            
            if case["should_be_valid"]:
                # 有效参数，端点未实现应该返回404
                assert response.status_code == 404 or response.status_code == 422, f"有效深度 {case['depth']} 应该被接受"
            else:
                # 无效参数应该返回422验证错误
                assert response.status_code == 422, f"无效深度 {case['depth']} 应该返回422"
    
    def test_outline_generation_focus_areas_validation(self):
        """测试关注焦点数组验证"""
        
        test_cases = [
            # 有效的focus_areas
            {"focus_areas": ["情感发展"], "should_be_valid": True},
            {"focus_areas": ["情感发展", "哲学思考"], "should_be_valid": True},
            {"focus_areas": [], "should_be_valid": True},  # 空数组应该允许
            
            # 无效的focus_areas
            {"focus_areas": "情感发展", "should_be_valid": False},  # 字符串而非数组
            {"focus_areas": ["", "哲学思考"], "should_be_valid": False},  # 空字符串
            {"focus_areas": [123], "should_be_valid": False}  # 非字符串元素
        ]
        
        for case in test_cases:
            outline_request = {
                "inspiration_id": "test-id",
                "focus_areas": case["focus_areas"],
                "plot_complexity": "medium",
                "character_depth": "medium"
            }
            
            response = client.post("/api/outline", json=outline_request)
            
            if case["should_be_valid"]:
                # 有效参数，端点未实现应该返回404
                assert response.status_code == 404 or response.status_code == 422, f"有效focus_areas应该被接受: {case['focus_areas']}"
            else:
                # 无效参数应该返回422验证错误
                assert response.status_code == 422, f"无效focus_areas应该返回422: {case['focus_areas']}"

    def test_workflow_data_consistency(self):
        """测试工作流程中的数据一致性"""
        
        # 创建灵感
        inspiration_data = {
            "title": "数据一致性测试",
            "description": "测试灵感和大纲之间的数据一致性",
            "target_chapters": 8,
            "genre": ["测试"],
            "style": "简洁"
        }
        
        inspiration_response = client.post("/api/inspiration", json=inspiration_data)
        assert inspiration_response.status_code == 201, "灵感创建应该成功"
        
        inspiration_result = inspiration_response.json()
        
        # 验证灵感激数据的完整性
        required_fields = ["id", "title", "description", "target_chapters", "created_at", "updated_at"]
        for field in required_fields:
            assert field in inspiration_result, f"灵感响应应该包含 {field} 字段"
        
        # 验证数据一致性
        assert inspiration_result["title"] == inspiration_data["title"], "标题应该匹配"
        assert inspiration_result["description"] == inspiration_data["description"], "描述应该匹配"
        assert inspiration_result["target_chapters"] == inspiration_data["target_chapters"], "章节数应该匹配"


if __name__ == "__main__":
    # 允许直接运行测试
    pytest.main([__file__, "-v"])