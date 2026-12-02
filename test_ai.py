
import json
import urllib.request

url = "http://127.0.0.1:18181/v1/chat/completions"

message = {
    "model": "qualcomm/Qwen3-VL-4B-Instruct:W4A16",
    "messages": [
        {
            "role": "user",
            "content": "Hello! What is your purpose?"
        }
    ],
    "max_tokens": 100,
    "temperature": 0.2
}

data = json.dumps(message).encode("utf-8")

request = urllib.request.Request(
    url,
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)

with urllib.request.urlopen(request, timeout=120) as response:
    result = json.load(response)

answer = result["choices"][0]["message"]["content"]

print(answer)
