"""
Bocha Web Search - 博查全网搜索工具

基于博查 (Bocha) Web Search API 的 Python SDK，
支持全网网页搜索、时间范围筛选、文本摘要等功能。

用法::

    from bocha_search import bocha_web_search, format_results

    result = bocha_web_search(query="人工智能", summary=True)
    print(format_results(result))

环境变量:
    BOCHA_API_KEY: 博查 API Key，请前往 https://open.bocha.cn 获取
"""

import importlib.util
import os

# 通过文件路径直接加载 scripts/bocha_search.py，避免与包同名导致循环导入
_script_path = os.path.join(os.path.dirname(__file__), "scripts", "bocha_search.py")
_spec = importlib.util.spec_from_file_location("_bocha_search_impl", _script_path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

bocha_web_search = _mod.bocha_web_search
format_results = _mod.format_results
main = _mod.main
API_URL = _mod.API_URL
FRESHNESS_OPTIONS = _mod.FRESHNESS_OPTIONS

__version__ = "1.0.0"
__all__ = [
    "bocha_web_search",
    "format_results",
    "main",
    "API_URL",
    "FRESHNESS_OPTIONS",
]
