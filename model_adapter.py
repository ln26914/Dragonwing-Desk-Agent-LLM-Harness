
import json
import urllib.request


class GenieXAdapter:
    def __init__(self, model):
        self.model = model
        self.url = "http://127.0.0.1:18181/v1/chat/completions"

    def generate(self, prompt, system_prompt=""):
        messages = []
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        messages.append({
            "role": "user",
            "content": prompt
        })
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": 256,
            "temperature": 0.2
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            self.url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)

        return result["choices"][0]["message"]["content"]
