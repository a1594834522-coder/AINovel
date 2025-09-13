"""工具函数单测（T053）"""

from optimization import token_usage


def test_token_estimation_and_stats():
    token_usage.reset_stats()
    token_usage.record_usage("m", prompt_text="abcd" * 4, completion_text="xyz" * 8)
    stats = token_usage.get_stats()["m"]
    # 估算大于0
    assert stats.prompt_tokens > 0
    assert stats.completion_tokens > 0
    assert stats.total_calls == 1

