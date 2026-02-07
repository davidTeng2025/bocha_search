"""
bocha_search 单元测试

测试覆盖：
- 参数校验（freshness 格式）
- 结果格式化
- 错误处理
- API 调用（Mock）

注意：不包含实际 API 调用测试（需要有效 API Key）。
      如需集成测试，请配置 BOCHA_API_KEY 环境变量后运行：
      pytest tests/ -m integration
"""

import argparse
import importlib.util
import json
import os
from unittest.mock import MagicMock, patch

import pytest

# 通过文件路径加载 scripts/bocha_search.py，避免与包同名的循环导入
_script_path = os.path.join(os.path.dirname(__file__), "..", "scripts", "bocha_search.py")
_spec = importlib.util.spec_from_file_location("_bocha_search_impl", _script_path)
_bocha = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bocha)

bocha_web_search = _bocha.bocha_web_search
format_results = _bocha.format_results
_format_date = _bocha._format_date
_handle_api_error = _bocha._handle_api_error
_validate_freshness = _bocha._validate_freshness

# 保存原始 requests 模块引用，用于 mock
_requests_mod = _bocha.requests


# ──────────────────────────── 测试数据 ────────────────────────────

SAMPLE_API_RESPONSE = {
    "data": {
        "queryContext": {"originalQuery": "人工智能"},
        "webPages": {
            "totalEstimatedMatches": 1000,
            "value": [
                {
                    "id": "1",
                    "name": "人工智能入门指南",
                    "url": "https://example.com/ai-guide",
                    "snippet": "这是一篇关于人工智能的入门指南...",
                    "summary": "本文详细介绍了人工智能的基础概念、发展历程和应用场景。",
                    "siteName": "AI学习网",
                    "siteIcon": "https://example.com/icon.png",
                    "datePublished": "2025-03-15T10:30:00+08:00",
                },
                {
                    "id": "2",
                    "name": "AI最新研究进展",
                    "url": "https://example.com/ai-research",
                    "snippet": "2025年AI领域最新研究成果汇总...",
                    "siteName": "科技前沿",
                    "datePublished": "2025-04-01T14:00:00Z",
                },
            ],
        },
        "images": {
            "value": [
                {
                    "name": "AI概念图",
                    "contentUrl": "https://example.com/ai.jpg",
                    "width": 1920,
                    "height": 1080,
                },
            ],
        },
    }
}

SAMPLE_EMPTY_RESPONSE = {
    "data": {
        "queryContext": {"originalQuery": "xyznonexistent"},
        "webPages": {"totalEstimatedMatches": 0, "value": []},
    }
}


# ──────────────────────────── freshness 校验测试 ────────────────────────────


class TestValidateFreshness:
    """测试 freshness 参数校验逻辑。"""

    def test_valid_preset_values(self):
        assert _validate_freshness("noLimit") == "noLimit"
        assert _validate_freshness("oneDay") == "oneDay"
        assert _validate_freshness("oneWeek") == "oneWeek"
        assert _validate_freshness("oneMonth") == "oneMonth"
        assert _validate_freshness("oneYear") == "oneYear"

    def test_valid_date_range(self):
        assert _validate_freshness("2025-01-01..2025-06-01") == "2025-01-01..2025-06-01"

    def test_valid_single_date(self):
        assert _validate_freshness("2025-04-06") == "2025-04-06"

    def test_invalid_value(self):
        with pytest.raises(argparse.ArgumentTypeError):
            _validate_freshness("invalid")

    def test_invalid_date_format(self):
        with pytest.raises(argparse.ArgumentTypeError):
            _validate_freshness("2025/01/01")

    def test_invalid_date_range(self):
        with pytest.raises(argparse.ArgumentTypeError):
            _validate_freshness("2025-13-01..2025-06-01")


# ──────────────────────────── 日期格式化测试 ────────────────────────────


class TestFormatDate:
    """测试日期格式化逻辑。"""

    def test_empty_string(self):
        assert _format_date("") == ""

    def test_utc8_format(self):
        result = _format_date("2025-03-15T10:30:00+08:00")
        assert result == "2025-03-15 10:30"

    def test_z_suffix_format(self):
        result = _format_date("2025-02-23T08:18:30Z")
        assert result == "2025-02-23 08:18"

    def test_plain_iso_format(self):
        result = _format_date("2025-06-01T12:00:00")
        assert result == "2025-06-01 12:00"

    def test_invalid_date_returns_original(self):
        assert _format_date("not-a-date") == "not-a-date"


# ──────────────────────────── 结果格式化测试 ────────────────────────────


class TestFormatResults:
    """测试搜索结果格式化逻辑。"""

    def test_normal_results(self):
        output = format_results(SAMPLE_API_RESPONSE)
        assert '搜索关键词: "人工智能"' in output
        assert "人工智能入门指南" in output
        assert "https://example.com/ai-guide" in output
        assert "AI学习网" in output
        assert "AI最新研究进展" in output
        assert "共找到约 1000 条结果" in output

    def test_summary_displayed(self):
        output = format_results(SAMPLE_API_RESPONSE)
        assert "本文详细介绍了人工智能的基础概念" in output

    def test_snippet_fallback(self):
        """当没有 summary 时应显示 snippet。"""
        output = format_results(SAMPLE_API_RESPONSE)
        assert "2025年AI领域最新研究成果汇总" in output

    def test_image_results(self):
        output = format_results(SAMPLE_API_RESPONSE)
        assert "图片结果" in output
        assert "AI概念图" in output
        assert "1920x1080" in output

    def test_empty_results(self):
        output = format_results(SAMPLE_EMPTY_RESPONSE)
        assert "未找到相关网页结果" in output


# ──────────────────────────── 错误处理测试 ────────────────────────────


class TestHandleApiError:
    """测试 API 错误处理逻辑。"""

    def _make_mock_response(self, status_code: int, json_body: dict):
        mock = MagicMock()
        mock.status_code = status_code
        mock.json.return_value = json_body
        return mock

    def test_400_error(self):
        resp = self._make_mock_response(400, {"message": "Missing parameter query", "log_id": "abc123"})
        with pytest.raises(RuntimeError, match="HTTP 400"):
            _handle_api_error(resp)

    def test_401_error(self):
        resp = self._make_mock_response(401, {"message": "Invalid API KEY", "log_id": "abc123"})
        with pytest.raises(RuntimeError, match="API KEY 无效"):
            _handle_api_error(resp)

    def test_403_error(self):
        resp = self._make_mock_response(403, {"message": "You do not have enough money", "log_id": "abc123"})
        with pytest.raises(RuntimeError, match="余额不足"):
            _handle_api_error(resp)

    def test_429_error(self):
        resp = self._make_mock_response(429, {"message": "You have reached the request limit", "log_id": "abc123"})
        with pytest.raises(RuntimeError, match="请求频率"):
            _handle_api_error(resp)

    def test_500_error(self):
        resp = self._make_mock_response(500, {"message": "Internal error", "log_id": "abc123"})
        with pytest.raises(RuntimeError, match="服务端异常"):
            _handle_api_error(resp)


# ──────────────────────────── API 调用测试（Mock） ────────────────────────────


class TestBochaWebSearch:
    """测试核心搜索函数（使用 Mock，不实际调用 API）。"""

    def test_missing_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("BOCHA_API_KEY", None)
            with pytest.raises(RuntimeError, match="BOCHA_API_KEY 未设置"):
                bocha_web_search(query="test")

    @patch.object(_requests_mod, "post")
    def test_successful_search(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = SAMPLE_API_RESPONSE
        mock_post.return_value = mock_resp

        with patch.dict(os.environ, {"BOCHA_API_KEY": "test-key"}):
            result = bocha_web_search(query="人工智能", summary=True)

        assert result == SAMPLE_API_RESPONSE
        mock_post.assert_called_once()

        call_kwargs = mock_post.call_args
        assert call_kwargs[1]["json"]["query"] == "人工智能"
        assert call_kwargs[1]["json"]["summary"] is True

    @patch.object(_requests_mod, "post")
    def test_count_clamping(self, mock_post):
        """测试 count 参数被限制在 1-50 范围内。"""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = SAMPLE_API_RESPONSE
        mock_post.return_value = mock_resp

        with patch.dict(os.environ, {"BOCHA_API_KEY": "test-key"}):
            bocha_web_search(query="test", count=100)

        call_kwargs = mock_post.call_args
        assert call_kwargs[1]["json"]["count"] == 50

        with patch.dict(os.environ, {"BOCHA_API_KEY": "test-key"}):
            bocha_web_search(query="test", count=-5)

        call_kwargs = mock_post.call_args
        assert call_kwargs[1]["json"]["count"] == 1

    @patch.object(_requests_mod, "post")
    def test_include_exclude_params(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = SAMPLE_API_RESPONSE
        mock_post.return_value = mock_resp

        with patch.dict(os.environ, {"BOCHA_API_KEY": "test-key"}):
            bocha_web_search(query="test", include="qq.com|163.com", exclude="csdn.net")

        call_kwargs = mock_post.call_args
        assert call_kwargs[1]["json"]["include"] == "qq.com|163.com"
        assert call_kwargs[1]["json"]["exclude"] == "csdn.net"

    @patch.object(_requests_mod, "post")
    def test_network_error(self, mock_post):
        import requests as req

        mock_post.side_effect = req.exceptions.ConnectionError("Network unreachable")

        with patch.dict(os.environ, {"BOCHA_API_KEY": "test-key"}):
            with pytest.raises(RuntimeError, match="网络请求失败"):
                bocha_web_search(query="test")


# ──────────────────────────── 集成测试（需要真实 API Key） ────────────────────────────


@pytest.mark.integration
class TestIntegration:
    """
    集成测试 - 需要配置 BOCHA_API_KEY 环境变量。

    运行方式：
        pytest tests/ -m integration
    """

    @pytest.fixture(autouse=True)
    def check_api_key(self):
        if not os.environ.get("BOCHA_API_KEY"):
            pytest.skip("BOCHA_API_KEY 未设置，跳过集成测试")

    def test_real_search(self):
        result = bocha_web_search(query="Python", summary=True, count=3)
        assert "data" in result or "webPages" in result

    def test_real_search_with_freshness(self):
        result = bocha_web_search(query="AI新闻", freshness="oneWeek", count=3)
        assert "data" in result or "webPages" in result
