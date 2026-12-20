# 115-backend
115-backend
# Week 2 Tool Use 紀錄表

| 步驟 | 模型建議 | 程式實際執行 |
| :--- | :--- | :--- |
| **第一次 API 回應** | `name: http_get`, `arguments: {"url":"https://example.com"}` | 尚未執行；只收到建議（`id: "call-b72635b3-b3da-4c8f-8111-4bc857cf01d4"`） |
| **工具執行** | 無 | `status_code: 200`, `body_summary: "<!doctype html><html lang=en><head><meta charset=utf-8><link rel=icon href=data:,><meta name=viewport content=\"width=dev"` |
| **第二次 API 請求** | 無 | `tool_call_id: "call-b72635b3-b3da-4c8f-8111-4bc857cf01d4"`（與第一次的 `id` 相同） |
| **第二次 API 回應** | 無 | `choices[0].message.content` (回傳 `reply: 抓取成功 ( HTTP 200 ) ，我看到的是 example.com 的標準示範頁面，包含一個標題為「 Example Domain 」的主標題、一段說明此頁面用作技術文件示範的段落，以及一個指向 iana.org 的「 More information... 」連結。`) |

## Week 3 執行紀錄（循序多步 `tool_call`）

- **總執行步數**：3 步（2 步循序 `tool_call` + 1 步 `final`）
- **總 `messages` 變化**：`2 -> 4 -> 6 -> 6`（含 `system` 與 `user` 初始 2 筆；每步 `tool_call` 新增 `+1 assistant` + `+1 tool` 共 `+2` 筆，`final` 階段未再新增）
- **Step 1 (`tool_call`)**：`messages 2 -> 4`（`+2`，抓取 `https://example.com`）
- **Step 2 (`tool_call`)**：`messages 4 -> 6`（`+2`，抓取 `https://example.org`）
- **Step 3 (`final`)**：`messages 6 -> 6`（`delta +0`、`total +4`，`stop: no tool_calls`，輸出最終彙整回覆）

| Step | 階段 | `messages` 變化 | 新增訊息組成 | 停止／流轉原因 |
| :---: | :--- | :---: | :--- | :--- |
| 1 | `tool_call` | `2 -> 4` (`+2`) | `+1 assistant`（1 個 `http_get`）+ `+1 tool`（`example.com`） | 進入下一輪決定下一步 |
| 2 | `tool_call` | `4 -> 6` (`+2`) | `+1 assistant`（1 個 `http_get`）+ `+1 tool`（`example.org`） | 進入下一輪彙整結果 |
| 3 | `final` | `6 -> 6` (`+0`) | 無新增 | `stop: no tool_calls`，輸出最終回覆 |

```text
status: 200
step 1 tool_call  http_get  messages 2 -> 4 (+2)
status: 200
step 2 tool_call  http_get  messages 4 -> 6 (+2)
status: 200
step 3 final  messages 6 -> 6 (delta +0, total +4)  stop: no tool_calls
summary: tool_call_lines=2, messages 2 -> 6
```
