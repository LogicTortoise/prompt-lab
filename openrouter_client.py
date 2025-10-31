"""
OpenRouter流式响应客户端
支持SSE (Server-Sent Events) 流式响应
"""
import os
import json
import requests
from typing import Dict, List, Optional, Generator, Any
from dataclasses import dataclass
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Message:
    """消息对象"""
    role: str
    content: str


@dataclass
class StreamChunk:
    """流式响应块"""
    type: str
    content: Optional[str] = None
    delta: Optional[Dict] = None
    finish_reason: Optional[str] = None


class OpenRouterClient:
    """OpenRouter API客户端，支持流式响应"""

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化OpenRouter客户端

        Args:
            api_key: OpenRouter API密钥，如果不提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv('OPENROUTER_API_KEY')
        if not self.api_key:
            raise ValueError("OpenRouter API key is required. Set OPENROUTER_API_KEY environment variable.")

        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": os.getenv('SITE_URL', 'http://localhost:9000'),
            "X-Title": os.getenv('SITE_NAME', 'LLM Test Suite')
        }

    def _parse_sse_line(self, line: str) -> Optional[Dict]:
        """
        解析SSE响应行

        Args:
            line: SSE响应的一行

        Returns:
            解析后的JSON对象，如果无法解析则返回None
        """
        if not line.strip():
            return None

        if line.startswith('data: '):
            data = line[6:]
            if data == '[DONE]':
                return {'type': 'done'}

            try:
                return json.loads(data)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse SSE line: {line}, error: {e}")
                return None

        return None

    def stream_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "openai/gpt-4o",
        temperature: float = 1.0,
        max_tokens: int = 4096,
        **kwargs
    ) -> Generator[StreamChunk, None, None]:
        """
        流式获取聊天完成响应

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大token数
            **kwargs: 其他参数

        Yields:
            StreamChunk: 流式响应块
        """
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            **kwargs
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                stream=True,
                timeout=60
            )
            response.raise_for_status()

            # 确保响应编码为UTF-8
            response.encoding = 'utf-8'

            buffer = ""
            # 使用 iter_lines 而不是 iter_content，它能正确处理 UTF-8 编码
            for line in response.iter_lines(decode_unicode=True):
                if line:
                    line += '\n'  # iter_lines会移除换行符，需要加回来
                    buffer += line

                    # 处理缓冲区中的完整行
                    while '\n' in buffer:
                        line_end = buffer.find('\n')
                        line = buffer[:line_end].strip()
                        buffer = buffer[line_end + 1:]

                        parsed = self._parse_sse_line(line)
                        if parsed:
                            if parsed.get('type') == 'done':
                                yield StreamChunk(type='done')
                                return

                            # 处理OpenAI格式的响应
                            if 'choices' in parsed and len(parsed['choices']) > 0:
                                choice = parsed['choices'][0]
                                delta = choice.get('delta', {})

                                if delta.get('content'):
                                    yield StreamChunk(
                                        type='content',
                                        content=delta['content']
                                    )

                                if choice.get('finish_reason'):
                                    yield StreamChunk(
                                        type='finish',
                                        finish_reason=choice['finish_reason']
                                    )

        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            yield StreamChunk(type='error', content=str(e))

    def completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "openai/gpt-4o",
        temperature: float = 1.0,
        max_tokens: int = 4096,
        stream: bool = False,
        **kwargs
    ) -> Any:
        """
        获取聊天完成响应（同步或流式）

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大token数
            stream: 是否使用流式响应
            **kwargs: 其他参数

        Returns:
            如果stream=True，返回生成器；否则返回完整响应
        """
        if stream:
            return self.stream_completion(messages, model, temperature, max_tokens, **kwargs)

        # 同步响应
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
            **kwargs
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            return {"error": str(e)}

    def stream_to_text(self, stream: Generator[StreamChunk, None, None]) -> str:
        """
        将流式响应转换为完整文本

        Args:
            stream: 流式响应生成器

        Returns:
            完整的响应文本（包括错误信息）

        Raises:
            RuntimeError: 当流中出现错误时
        """
        full_text = ""
        error_encountered = False

        for chunk in stream:
            if chunk.type == 'content' and chunk.content:
                full_text += chunk.content
                print(chunk.content, end='', flush=True)  # 实时打印
            elif chunk.type == 'error':
                error_msg = f"\n[ERROR]: {chunk.content}"
                logger.error(f"Stream error: {chunk.content}")
                print(error_msg, flush=True)  # 输出错误到控制台
                full_text += error_msg  # 将错误信息添加到返回文本中
                error_encountered = True
                break
            elif chunk.type == 'finish':
                logger.debug(f"Stream finished: {chunk.finish_reason}")

        print()  # 换行

        # 如果遇到错误，可以选择抛出异常
        if error_encountered and full_text.startswith("\n[ERROR]:"):
            # 如果只有错误信息没有正常内容，抛出异常
            raise RuntimeError(f"Stream processing failed: {chunk.content}")

        return full_text


def test_client():
    """测试客户端功能"""
    client = OpenRouterClient()

    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Write a haiku about Python programming."}
    ]

    print("\n=== Testing Streaming Response ===")
    stream = client.completion(
        messages=messages,
        model="openai/gpt-4o-mini",
        temperature=0.7,
        max_tokens=100,
        stream=True
    )

    full_response = client.stream_to_text(stream)
    print(f"\nFull response: {full_response}")

    print("\n=== Testing Synchronous Response ===")
    response = client.completion(
        messages=messages,
        model="openai/gpt-4o-mini",
        temperature=0.7,
        max_tokens=100,
        stream=False
    )

    if 'choices' in response:
        print(f"Response: {response['choices'][0]['message']['content']}")
    else:
        print(f"Error: {response}")


if __name__ == "__main__":
    # 运行测试
    test_client()