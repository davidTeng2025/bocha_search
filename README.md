# Bocha Web Search

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

基于 [博查 (Bocha) Web Search API](https://open.bocha.cn) 的全网搜索工具，同时也是一个 [Cursor Agent Skill](https://docs.cursor.com)。支持关键词搜索、时间范围筛选、文本摘要等功能，搜索结果准确、摘要完整，适合 AI Agent 及日常信息检索使用。

## 功能特性

- **全网搜索**：搜索网页、图片等多类型内容
- **时间范围筛选**：支持一天/一周/一月/一年/自定义日期范围
- **文本摘要**：可选返回网页内容的文本摘要
- **站点过滤**：指定或排除特定网站域名
- **结构化输出**：格式化文本输出 & 原始 JSON 输出
- **CLI & SDK 双模式**：命令行直接使用，也可作为 Python 模块导入
- **Cursor Agent Skill**：可直接作为 Cursor 的 Agent Skill 使用

## 快速开始

### 1. 安装

```bash
# 克隆项目
git clone https://github.com/your-username/bocha-search.git
cd bocha-search

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 API Key

前往 [博查 AI 开放平台](https://open.bocha.cn) 注册并获取 API Key，然后设置环境变量：

**Linux / macOS：**

```bash
export BOCHA_API_KEY="your_api_key_here"
```

**Windows PowerShell：**

```powershell
$env:BOCHA_API_KEY = "your_api_key_here"
```

**Windows 永久设置：**

```powershell
[System.Environment]::SetEnvironmentVariable("BOCHA_API_KEY", "your_api_key_here", "User")
```

或者复制 `.env.example` 为 `.env` 文件并填入你的 API Key：

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key
```

### 3. 使用

#### 命令行方式

```bash
# 基本搜索
python scripts/bocha_search.py --query "人工智能最新进展"

# 搜索并返回摘要
python scripts/bocha_search.py --query "Python 教程" --summary

# 指定时间范围（一周内）
python scripts/bocha_search.py --query "AI 新闻" --freshness oneWeek --summary

# 自定义日期范围
python scripts/bocha_search.py --query "科技资讯" --freshness "2025-01-01..2025-06-01" --summary

# 指定返回条数
python scripts/bocha_search.py --query "机器学习" --count 20 --summary

# 指定搜索网站
python scripts/bocha_search.py --query "新闻" --include "qq.com|163.com"

# 排除特定网站
python scripts/bocha_search.py --query "教程" --exclude "csdn.net"

# 输出原始 JSON
python scripts/bocha_search.py --query "量子计算" --summary --raw
```

#### Python SDK 方式

```python
import sys
sys.path.insert(0, "scripts")
from bocha_search import bocha_web_search, format_results

# 基本搜索
result = bocha_web_search(query="人工智能最新进展", summary=True)
print(format_results(result))

# 带时间范围的搜索
result = bocha_web_search(
    query="AI 新闻",
    freshness="oneWeek",
    summary=True,
    count=20,
)
print(format_results(result))
```

## 作为 Cursor Agent Skill 使用

将本项目克隆到 Cursor 的 Skills 目录即可：

```bash
# 项目级 Skill
git clone https://github.com/your-username/bocha-search.git .cursor/skills/bocha-search

# 个人级 Skill（所有项目可用）
git clone https://github.com/your-username/bocha-search.git ~/.cursor/skills/bocha-search
```

克隆后 Cursor Agent 会自动识别 `SKILL.md`，当用户提到"搜索"、"博查"、"bocha"等关键词时自动激活。

## 参数说明

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|:----:|--------|------|
| `query` | str | 是 | - | 搜索关键词 |
| `freshness` | str | 否 | `noLimit` | 时间范围（见下表） |
| `summary` | bool | 否 | `False` | 是否返回文本摘要 |
| `count` | int | 否 | `10` | 返回结果条数（1-50） |
| `include` | str | 否 | `None` | 指定搜索的网站，多个域名用 `\|` 分隔 |
| `exclude` | str | 否 | `None` | 排除的网站，多个域名用 `\|` 分隔 |

### freshness 时间范围取值

| 值 | 说明 |
|----|------|
| `noLimit` | 不限时间（默认，推荐） |
| `oneDay` | 一天内 |
| `oneWeek` | 一周内 |
| `oneMonth` | 一个月内 |
| `oneYear` | 一年内 |
| `YYYY-MM-DD..YYYY-MM-DD` | 自定义日期范围，如 `2025-01-01..2025-06-01` |
| `YYYY-MM-DD` | 指定日期，如 `2025-04-06` |

> **提示**：推荐使用 `noLimit`，搜索算法会自动优化时间范围，效果更佳。指定时间范围可能导致该范围内无相关网页而返回空结果。

## 项目结构

```
bocha-search/
├── SKILL.md                 # Cursor Agent Skill 定义（含 YAML frontmatter）
├── reference.md             # API 响应格式详细文档
├── examples.md              # CLI & SDK 使用示例
├── scripts/
│   └── bocha_search.py      # 核心搜索模块（CLI + SDK）
├── tests/
│   ├── __init__.py
│   └── test_bocha_search.py # 单元测试
├── __init__.py              # Python 包导出
├── .env.example             # 环境变量模板
├── .gitignore
├── LICENSE                  # MIT 许可证
├── pyproject.toml           # 包管理配置
├── requirements.txt         # 依赖列表
└── README.md                # 项目文档
```

## 测试

```bash
# 运行单元测试
pytest tests/

# 运行集成测试（需要 BOCHA_API_KEY）
pytest tests/ -m integration
```

## 错误码

| HTTP 状态码 | 原因 | 处理方式 |
|:-----------:|------|----------|
| 400 | 参数缺失 | 检查 query 参数和 BOCHA_API_KEY 环境变量 |
| 401 | API KEY 无效 | 前往 https://open.bocha.cn 重新获取 |
| 403 | 余额不足 | 前往 https://open.bochaai.com 充值 |
| 429 | 频率限制 | 稍后重试 |
| 500 | 服务端异常 | 稍后重试 |

## 许可证

本项目采用 [MIT License](LICENSE) 开源许可证。

## 致谢

- [博查 AI 开放平台](https://open.bocha.cn) 提供 Web Search API 服务
