# Bocha Web Search API Reference

## Endpoint

- URL: `https://api.bocha.cn/v1/web-search`
- Method: `POST`

## Request headers

| Header | Value | Description |
|--------|-------|-------------|
| Authorization | `Bearer {API_KEY}` | Authentication |
| Content-Type | `application/json` | Request body format |

## Request body

| Param | Type | Required | Description |
|-------|------|:--------:|-------------|
| query | String | Yes | Search keywords |
| freshness | String | No | Time range: `noLimit` (default), `oneDay`, `oneWeek`, `oneMonth`, `oneYear`, `YYYY-MM-DD..YYYY-MM-DD`, `YYYY-MM-DD` |
| summary | Boolean | No | Return text summary. `true` / `false` (default) |
| count | Int | No | Result count, 1-50. Default 10 |
| include | String | No | Restrict to domains, separated by `\|` or `,`. Max 100 |
| exclude | String | No | Exclude domains, separated by `\|` or `,`. Max 100 |

## Response schema

### Top level: SearchData

| Field | Type | Description |
|-------|------|-------------|
| _type | String | `"SearchResponse"` |
| queryContext | WebSearchQueryContext | Query metadata |
| webPages | WebSearchWebPages | Web page results |
| images | WebSearchImages | Image results |
| videos | WebSearchVideos | Video results (not yet available) |

### WebSearchQueryContext

| Field | Type |
|-------|------|
| originalQuery | String |

### WebSearchWebPages

| Field | Type | Description |
|-------|------|-------------|
| webSearchUrl | String | Search URL |
| totalEstimatedMatches | int | Estimated total matches |
| value | List\<WebPageValue\> | Page results |
| someResultsRemoved | boolean | Whether safety filtering removed results |

### WebPageValue

| Field | Type | Description |
|-------|------|-------------|
| id | String | Sort ID |
| name | String | Page title |
| url | String | Page URL |
| displayUrl | String | Decoded display URL |
| snippet | String | Short description |
| summary | String | Text summary (when `summary=true`) |
| siteName | String | Site name |
| siteIcon | String | Site icon URL |
| datePublished | String | Publish time (e.g. `2025-02-23T08:18:30+08:00`), UTC+8 |
| dateLastCrawled | String | Actually publish time (legacy name). Value like `2025-02-23T08:18:30Z` represents UTC+8, not UTC |
| cachedPageUrl | String | Cached page URL |
| language | String | Page language |
| isFamilyFriendly | boolean | Family-friendly flag |
| isNavigational | boolean | Navigational page flag |

> **Note on dateLastCrawled**: The `Z` suffix is misleading — the time is actually UTC+8. Use `datePublished` instead, or replace `Z` with `+08:00` for correct parsing.

### WebSearchImages

| Field | Type |
|-------|------|
| id | String |
| readLink | String |
| webSearchUrl | String |
| isFamilyFriendly | boolean |
| value | List\<ImageValue\> |

### ImageValue

| Field | Type | Description |
|-------|------|-------------|
| name | String | Image name |
| contentUrl | String | Image URL |
| hostPageUrl | String | Host page URL |
| width | int | Width in pixels |
| height | int | Height in pixels |
| thumbnailUrl | String | Thumbnail URL |
| datePublished | String | Publish date |
| contentSize | String | File size |
| encodingFormat | String | Image format |

## Error codes

| HTTP Code | Message | Cause | Resolution |
|:---------:|---------|-------|------------|
| 400 | Missing parameter query | Missing params | Check request body |
| 400 | The API KEY is missing | No Authorization header | Add Bearer token |
| 401 | Invalid API KEY | Invalid key | Re-obtain from https://open.bocha.cn |
| 403 | You do not have enough money | Insufficient balance | Top up at https://open.bochaai.com |
| 429 | You have reached the request limit | Rate limited | Retry later |
| 500 | (various) | Server error | Retry later |
