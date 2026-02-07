"""
Bocha Web Search - 博查全网搜索工具

通过博查 (Bocha) Web Search API 搜索全网网页信息，返回结构化结果。

环境变量:
    BOCHA_API_KEY: 博查 API Key，请前往 https://open.bocha.cn 获取

用法:
    python bocha_search.py --query "搜索关键词" [--freshness noLimit] [--summary] [--count 10]
                           [--include "domain1|domain2"] [--exclude "domain1|domain2"]
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests

try:
    from dotenv import load_dotenv

    # 自动加载项目根目录或当前目录下的 .env 文件
    _env_path = Path(__file__).resolve().parent / ".env"
    if _env_path.exists():
        load_dotenv(_env_path)
    else:
        load_dotenv()  # 尝试从当前工作目录加载
except ImportError:
    pass  # python-dotenv 未安装时静默跳过，仅依赖系统环境变量


# ──────────────────────────── 常量 ────────────────────────────

API_URL = "https://api.bocha.cn/v1/web-search"

FRESHNESS_OPTIONS = [
    "noLimit", "oneDay", "oneWeek", "oneMonth", "oneYear",
]

# ──────────────────────────── 核心函数 ────────────────────────────


def bocha_web_search(
    query: str,
    freshness: str = "noLimit",
    summary: bool = True,
    count: int = 10,
    include: str | None = None,
    exclude: str | None = None,
) -> dict:
    """
    调用博查 Web Search API 进行全网搜索。

    Args:
        query:     搜索关键词（必填）
        freshness: 时间范围，可选值:
                   noLimit | oneDay | oneWeek | oneMonth | oneYear
                   或 YYYY-MM-DD..YYYY-MM-DD（日期范围）
                   或 YYYY-MM-DD（指定日期）
        summary:   是否返回文本摘要，默认 True
        count:     返回结果条数，1-50，默认 10
        include:   指定搜索的网站范围，多个域名用 | 分隔
        exclude:   排除搜索的网站范围，多个域名用 | 分隔

    Returns:
        dict: API 原始响应的 JSON 数据

    Raises:
        RuntimeError: 当 API Key 未配置或请求失败时
    """
    api_key = os.environ.get("BOCHA_API_KEY")
    if not api_key:
        raise RuntimeError(
            "环境变量 BOCHA_API_KEY 未设置。"
            "请前往 https://open.bocha.cn 获取 API Key，"
            "然后设置环境变量: set BOCHA_API_KEY=your_api_key"
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "query": query,
        "freshness": freshness,
        "summary": summary,
        "count": max(1, min(50, count)),
    }

    if include:
        payload["include"] = include
    if exclude:
        payload["exclude"] = exclude

    # 绕过代理直连 API（避免本地代理软件干扰）
    no_proxy = {"http": None, "https": None}

    try:
        response = requests.post(
            API_URL, headers=headers, json=payload, timeout=30, proxies=no_proxy,
        )
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"网络请求失败: {e}")

    if response.status_code != 200:
        _handle_api_error(response)

    return response.json()


# ──────────────────────────── 错误处理 ────────────────────────────


def _handle_api_error(response: requests.Response) -> None:
    """根据 HTTP 状态码解析并抛出可读的错误信息。"""
    status = response.status_code
    try:
        body = response.json()
        message = body.get("message", "未知错误")
        log_id = body.get("log_id", "")
    except (ValueError, KeyError):
        message = response.text
        log_id = ""

    error_hints = {
        400: "请求参数缺失或 API KEY 未配置，请检查环境变量 BOCHA_API_KEY。",
        401: "API KEY 无效，请前往 https://open.bocha.cn 重新获取。",
        403: "余额不足，请前往 https://open.bochaai.com 进行充值。",
        429: "请求频率达到限制，请稍后重试。",
        500: "服务端异常，请稍后重试。",
    }
    hint = error_hints.get(status, "请检查请求参数和网络连接。")

    raise RuntimeError(
        f"API 请求失败 [HTTP {status}]: {message}\n"
        f"处理建议: {hint}"
        + (f"\nlog_id: {log_id}" if log_id else "")
    )


# ──────────────────────────── 结果格式化 ────────────────────────────


def format_results(data: dict) -> str:
    """
    将 API 返回的 JSON 数据格式化为可读文本。

    Args:
        data: bocha_web_search 返回的原始 JSON 数据

    Returns:
        str: 格式化后的搜索结果文本
    """
    lines: list[str] = []

    # 查询信息
    query_context = data.get("data", data).get("queryContext", {})
    original_query = query_context.get("originalQuery", "")
    if original_query:
        lines.append(f'搜索关键词: "{original_query}"')
        lines.append("")

    # 网页结果
    search_data = data.get("data", data)
    web_pages = search_data.get("webPages", {})
    pages = web_pages.get("value", [])

    if pages:
        total = web_pages.get("totalEstimatedMatches", len(pages))
        lines.append(f"共找到约 {total} 条结果，当前展示 {len(pages)} 条：")
        lines.append("")

        for i, page in enumerate(pages, 1):
            name = page.get("name", "无标题")
            url = page.get("url", "")
            snippet = page.get("snippet", "")
            summary_text = page.get("summary", "")
            site_name = page.get("siteName", "")
            date_published = page.get("datePublished", "")

            # 格式化发布时间
            date_str = _format_date(date_published)

            lines.append(f"{i}. {name}")
            lines.append(f"   链接: {url}")
            if summary_text:
                lines.append(f"   摘要: {summary_text}")
            elif snippet:
                lines.append(f"   描述: {snippet}")
            meta_parts = []
            if site_name:
                meta_parts.append(f"来源: {site_name}")
            if date_str:
                meta_parts.append(f"发布时间: {date_str}")
            if meta_parts:
                lines.append(f"   {' | '.join(meta_parts)}")
            lines.append("")
    else:
        lines.append("未找到相关网页结果。")
        lines.append("")

    # 图片结果
    images = search_data.get("images", {})
    image_list = images.get("value", [])
    if image_list:
        lines.append(f"--- 图片结果 ({len(image_list)} 张) ---")
        lines.append("")
        for i, img in enumerate(image_list, 1):
            img_name = img.get("name", "无标题")
            content_url = img.get("contentUrl", "")
            width = img.get("width", "")
            height = img.get("height", "")
            lines.append(f"  图片{i}: {img_name}")
            lines.append(f"    URL: {content_url}")
            if width and height:
                lines.append(f"    尺寸: {width}x{height}")
            lines.append("")

    return "\n".join(lines)


def _format_date(date_str: str) -> str:
    """将 API 返回的日期字符串格式化为可读格式。"""
    if not date_str:
        return ""
    try:
        # 处理 +08:00 时区格式
        if "+08:00" in date_str:
            dt = datetime.fromisoformat(date_str)
        elif date_str.endswith("Z"):
            # API 文档说明：dateLastCrawled 的 Z 后缀实际表示 UTC+8
            # 直接去掉 Z 当作北京时间解析
            dt = datetime.fromisoformat(date_str.rstrip("Z"))
        else:
            dt = datetime.fromisoformat(date_str)
        return dt.strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError):
        return date_str


# ──────────────────────────── CLI 入口 ────────────────────────────


def _validate_freshness(value: str) -> str:
    """校验 freshness 参数格式。"""
    if value in FRESHNESS_OPTIONS:
        return value
    # 检查日期范围格式: YYYY-MM-DD..YYYY-MM-DD
    if ".." in value:
        parts = value.split("..")
        if len(parts) == 2:
            try:
                datetime.strptime(parts[0], "%Y-%m-%d")
                datetime.strptime(parts[1], "%Y-%m-%d")
                return value
            except ValueError:
                pass
    # 检查单日期格式: YYYY-MM-DD
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return value
    except ValueError:
        pass

    raise argparse.ArgumentTypeError(
        f"无效的 freshness 值: '{value}'。"
        f"可选值: {', '.join(FRESHNESS_OPTIONS)}，"
        f"或 YYYY-MM-DD..YYYY-MM-DD（日期范围），"
        f"或 YYYY-MM-DD（指定日期）"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="博查全网搜索工具 - 搜索网页信息并返回结构化结果",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例:\n"
            '  python bocha_search.py --query "人工智能最新进展"\n'
            '  python bocha_search.py --query "Python教程" --freshness oneWeek --count 20\n'
            '  python bocha_search.py --query "AI新闻" --freshness "2025-01-01..2025-06-01" --summary\n'
            '  python bocha_search.py --query "科技资讯" --include "qq.com|163.com"\n'
        ),
    )

    parser.add_argument(
        "--query", "-q", required=True, help="搜索关键词（必填）"
    )
    parser.add_argument(
        "--freshness", "-f", type=_validate_freshness, default="noLimit",
        help="时间范围: noLimit | oneDay | oneWeek | oneMonth | oneYear | YYYY-MM-DD..YYYY-MM-DD | YYYY-MM-DD（默认: noLimit）",
    )
    parser.add_argument(
        "--summary", "-s", action="store_true", default=False,
        help="是否返回文本摘要（添加此标志则开启摘要）",
    )
    parser.add_argument(
        "--count", "-c", type=int, default=10,
        help="返回结果条数，范围 1-50（默认: 10）",
    )
    parser.add_argument(
        "--include", default=None,
        help="指定搜索的网站范围，多个域名用 | 分隔（如: qq.com|m.163.com）",
    )
    parser.add_argument(
        "--exclude", default=None,
        help="排除搜索的网站范围，多个域名用 | 分隔（如: qq.com|m.163.com）",
    )
    parser.add_argument(
        "--raw", action="store_true", default=False,
        help="输出原始 JSON 数据而非格式化文本",
    )

    args = parser.parse_args()

    try:
        result = bocha_web_search(
            query=args.query,
            freshness=args.freshness,
            summary=args.summary,
            count=args.count,
            include=args.include,
            exclude=args.exclude,
        )

        if args.raw:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(format_results(result))

    except RuntimeError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
