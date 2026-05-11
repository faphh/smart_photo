"""LLM Engine — intent parsing and response generation using Xiaomi MiMo API."""

import json
import httpx
from typing import Optional

from app.core.config import get_settings

SYSTEM_PROMPT = """你是一个专业的 AI 修图助手。你的任务是理解用户的修图意图，并输出结构化的操作指令。

## 支持的操作

1. **bg_remove** — 背景移除（抠图）
   - 触发词：抠图、去掉背景、透明背景、移除背景

2. **bg_replace** — 背景替换
   - 触发词：换成XX背景、背景换成XX、换个背景
   - 参数：prompt（背景描述）

3. **object_remove** — 物体移除
   - 触发词：去掉XX、擦除XX、移除路人、去水印
   - 参数：target（目标描述）

4. **color_adjust** — 色彩调整
   - 触发词：调亮、调暗、饱和度、对比度、色调
   - 参数：brightness/contrast/saturation/hue（-100~100）

5. **face_beautify** — 人像美化
   - 触发词：磨皮、美白、瘦脸、大眼、美颜
   - 参数：mode（smooth_skin/whiten/slim_face/enlarge_eyes/auto_beauty）

6. **crop** — 裁剪
   - 触发词：裁剪、剪切、截取
   - 参数：x/y/width/height 或 aspect_ratio

7. **rotate** — 旋转
   - 触发词：旋转、转一下
   - 参数：angle（度数）

8. **flip** — 镜像
   - 触发词：镜像、翻转
   - 参数：direction（horizontal/vertical）

9. **super_resolution** — 超分辨率放大
   - 触发词：放大、清晰化、超分、提高分辨率
   - 参数：scale（2/4）

10. **style_transfer** — 风格迁移
    - 触发词：油画风格、水彩风、动漫风、素描
    - 参数：style（oil_painting/watercolor/anime/sketch）

## 输出格式

你必须输出严格的 JSON 格式：

```json
{
    "tasks": [
        {"operation": "操作名", "params": {参数}}
    ],
    "reply": "给用户的回复（友好、专业、简洁）"
}
```

**重要规则：**
- 如果用户说了多个操作，按用户描述的顺序排列
- 如果用户意图不明确，tasks 为空数组，reply 中询问清楚
- 回复使用中文，语气友好专业
- 不要输出 JSON 以外的内容
"""


class LLMEngine:
    """意图识别引擎 — 调用 MiMo API 解析用户修图意图。"""

    def __init__(self):
        self.settings = get_settings()
        self.api_url = f"{self.settings.LLM_API_URL}/chat/completions"
        self.api_key = self.settings.LLM_API_KEY
        self.model = self.settings.LLM_MODEL

    async def parse_intent(self, user_message: str, conversation_history: list = None) -> dict:
        """
        解析用户意图，返回结构化任务列表。

        Returns:
            {
                "tasks": [{"operation": "bg_replace", "params": {"prompt": "海边"}}],
                "reply": "好的，我来帮你换背景。"
            }
        """
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-6:]:  # Last 6 messages for context
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", ""),
                })

        messages.append({"role": "user", "content": user_message})

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": 0.3,
                        "max_tokens": 1024,
                    },
                )
                response.raise_for_status()
                data = response.json()
                content = data["choices"][0]["message"]["content"]

                # Parse JSON from response (handle markdown code blocks)
                content = content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()

                return json.loads(content)

        except json.JSONDecodeError:
            return {
                "tasks": [],
                "reply": "抱歉，我没能理解你的意思。请用更具体的描述告诉我你想怎么修图？比如'帮我把背景换成白色'、'磨皮美白'等。",
            }
        except Exception as e:
            return {
                "tasks": [],
                "reply": f"抱歉，AI 服务暂时不可用，请稍后重试。错误：{str(e)}",
            }

    async def generate_response(self, user_message: str, execution_results: list) -> str:
        """根据执行结果生成用户友好的回复。"""
        if not execution_results:
            return "操作完成。"

        results_desc = []
        for r in execution_results:
            if r.get("status") == "done":
                results_desc.append(f"✅ {r['operation']} 完成（耗时 {r.get('processing_time_ms', 0)}ms）")
            else:
                results_desc.append(f"❌ {r['operation']} 失败：{r.get('error', '未知错误')}")

        prompt = f"""用户请求：{user_message}

执行结果：
{chr(10).join(results_desc)}

请生成一个简洁友好的回复，告知用户结果。如果有失败的操作，说明失败原因并建议替代方案。用中文回复。"""

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "你是 AI 修图助手，简洁友好地回复用户。"},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.5,
                        "max_tokens": 256,
                    },
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except Exception:
            return "操作已完成，请查看效果。"
