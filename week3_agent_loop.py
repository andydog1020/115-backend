import json
import os

import requests

API_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL = "qwen/qwen4-35b-a3b"
MAX_STEPS = 5

HTTP_GET_TOOL = {
    "type": "function",
    "function": {
        "name": "http_get",
        "description": "Fetch a URL with HTTP GET. Return status code and a short body summary.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Absolute http(s) URL to fetch.",
                }
            },
            "required": ["url"],
        },
    },
}

SYSTEM_PROMPT = (
    "你是只能循序呼叫工具的 Agent。每次回覆最多只能發出 1 個 tool_call，"
    "等收到工具結果後再決定下一步，不要一次平行呼叫多個工具。"
)


def call_model(messages):
    api_key = os.environ["NVIDIA_API_KEY"]
    resp = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": messages,
            "tools": [HTTP_GET_TOOL],
            "parallel_tool_calls": False,
            "max_tokens": 512,
            "temperature": 1,
            "top_p": 0.95,
        },
        timeout=60,
    )
    print("status:", resp.status_code)
    data = resp.json()
    if not resp.ok:
        print("error:", data.get("error", data))
        raise SystemExit(1)
    return data["choices"][0]["message"]


def http_get(url):
    resp = requests.get(url, timeout=10)
    return {
        "status_code": resp.status_code,
        "body_summary": resp.text[:120],
    }


def dispatch(name, arguments):
    if name != "http_get":
        raise ValueError(f"unknown tool: {name}")
    args = json.loads(arguments)
    return http_get(args["url"])


def run(task):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]
    initial_count = len(messages)
    tool_call_steps = 0

    for step in range(1, MAX_STEPS + 1):
        before = len(messages)
        message = call_model(messages)
        calls = message.get("tool_calls") or []

        if not calls:
            print(
                f"step {step} final  messages {before} -> {len(messages)} "
                f"(delta +0, total +{len(messages) - initial_count})  stop: no tool_calls"
            )
            print(
                f"summary: tool_call_lines={tool_call_steps}, "
                f"messages {initial_count} -> {len(messages)}"
            )
            print("reply:", message.get("content"))
            return message.get("content")

        messages.append(message)
        for call in calls:
            result = dispatch(call["function"]["name"], call["function"]["arguments"])
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

        tool_call_steps += 1
        delta = len(messages) - before
        names = ", ".join(call["function"]["name"] for call in calls)
        print(
            f"step {step} tool_call  {names}  "
            f"messages {before} -> {len(messages)} (+{delta})"
        )

    print(f"max_steps {MAX_STEPS} reached  messages {len(messages)}")
    return None


if __name__ == "__main__":
    run(
        "請先呼叫 http_get 抓 https://example.com；收到結果後，再另起一步呼叫 http_get 抓 https://example.org；最後各用一句話說明內容。"
    )