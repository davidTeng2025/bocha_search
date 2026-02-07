# Bocha Search Usage Examples

## CLI Examples

### Basic search

```bash
python scripts/bocha_search.py --query "人工智能最新进展" --summary
```

### Search within time range

```bash
# Last week
python scripts/bocha_search.py --query "AI新闻" --freshness oneWeek --summary

# Custom date range
python scripts/bocha_search.py --query "科技资讯" --freshness "2025-01-01..2025-06-01" --summary

# Specific date
python scripts/bocha_search.py --query "发布会" --freshness "2025-04-06" --summary
```

### Control result count

```bash
python scripts/bocha_search.py --query "机器学习教程" --count 20 --summary
```

### Filter by domain

```bash
# Only search specific sites
python scripts/bocha_search.py --query "新闻" --include "qq.com|163.com" --summary

# Exclude specific sites
python scripts/bocha_search.py --query "Python教程" --exclude "csdn.net" --summary
```

### Raw JSON output

```bash
python scripts/bocha_search.py --query "量子计算" --summary --raw
```

## Python SDK Examples

### Basic search

```python
import sys
sys.path.insert(0, "scripts")
from bocha_search import bocha_web_search, format_results

result = bocha_web_search(query="人工智能最新进展", summary=True)
print(format_results(result))
```

### Search with time range

```python
result = bocha_web_search(
    query="AI新闻",
    freshness="oneWeek",
    summary=True,
    count=20,
)
print(format_results(result))
```

### Custom date range

```python
result = bocha_web_search(
    query="ESG报告",
    freshness="2025-01-01..2025-12-31",
    summary=True,
    count=50,
)
print(format_results(result))
```

### Domain filtering

```python
result = bocha_web_search(
    query="技术博客",
    include="github.com|juejin.cn",
    summary=True,
)
print(format_results(result))
```

### Raw JSON processing

```python
import json

result = bocha_web_search(query="量子计算", summary=True)
print(json.dumps(result, ensure_ascii=False, indent=2))

# Access specific fields
pages = result.get("data", {}).get("webPages", {}).get("value", [])
for page in pages:
    print(f"{page['name']}: {page['url']}")
```

## Sample output (formatted)

```
搜索关键词: "人工智能最新进展"

共找到约 12300 条结果，当前展示 10 条：

1. 人工智能入门指南
   链接: https://example.com/ai-guide
   摘要: 本文详细介绍了人工智能的基础概念、发展历程和应用场景。
   来源: AI学习网 | 发布时间: 2025-03-15 10:30

2. AI最新研究进展
   链接: https://example.com/ai-research
   描述: 2025年AI领域最新研究成果汇总...
   来源: 科技前沿 | 发布时间: 2025-04-01 14:00
```
