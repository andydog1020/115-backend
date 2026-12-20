# 115-backend
115-backend
# Week 2 Tool Use 紀錄表

| 步驟 | 模型建議 | 程式實際執行 |
| :--- | :--- | :--- |
| **第一次 API 回應** | `name: http_get`, `arguments: {"url":"https://example.com"}` | 尚未執行；只收到建議（`id: "call-b72635b3-b3da-4c8f-8111-4bc857cf01d4"`） |
| **工具執行** | 無 | `status_code: 200`, `body_summary: "<!doctype html><html lang=en><head><meta charset=utf-8><link rel=icon href=data:,><meta name=viewport content=\"width=dev"` |
| **第二次 API 請求** | 無 | `tool_call_id: "call-b72635b3-b3da-4c8f-8111-4bc857cf01d4"`（與第一次的 `id` 相同） |
| **第二次 API 回應** | 無 | `choices[0].message.content` (回傳 `reply: 抓取成功 ( HTTP 200 ) ，我看到的是 example.com 的標準示範頁面，包含一個標題為「 Example Domain 」的主標題、一段說明此頁面用作技術文件示範的段落，以及一個指向 iana.org 的「 More information... 」連結。`) |

## Week 3 執行紀錄

- **總執行步數**：2 步（1 次平行工具呼叫收斂 + 1 次最終回覆）
- **總 `messages` 變化**：`1 -> 4 -> 4`（淨增加 `+3` 筆：1 筆 `assistant` tool_calls + 2 筆 `tool` 結果；`final` 階段未再新增）
- **Step 1 (`tool_call`)**：`messages 1 -> 4`（1 筆 `user` + 1 筆 `assistant` 含 2 個 `tool_calls` + 2 筆 `tool` 回傳）
- **Step 2 (`final`)**：`messages 4`（`stop: no tool_calls`，直接輸出彙整回覆）

| Step | 階段 | `messages` 變化 | 新增訊息組成 | 停止／流轉原因 |
| :---: | :--- | :---: | :--- | :--- |
| 1 | `tool_call` | `1 -> 4` (`+3`) | `+1 assistant`（2 個 `http_get` `tool_calls`）+ `2 tool`（`example.com`、`example.org` 回傳） | 進入下一輪將工具結果交給模型彙整 |
| 2 | `final` | `4 -> 4` (`+0`) | 無新增 | `stop: no tool_calls`，輸出最終彙整回覆 |

```text
status: 200
step 1 tool_call  http_get, http_get  messages 1 -> 4
status: 200
step 2 final  messages 4  stop: no tool_calls
```
