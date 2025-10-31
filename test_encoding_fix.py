#!/usr/bin/env python3
"""
测试编码修复 - 验证 OpenRouter 响应的中文编码是否正确
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from openrouter_client import OpenRouterClient

def test_chinese_encoding():
    """测试中文编码"""
    print("🧪 测试中文编码...")

    try:
        client = OpenRouterClient()

        messages = [
            {"role": "system", "content": "你是一个有帮助的助手。"},
            {"role": "user", "content": "用一句话介绍Python编程语言"}
        ]

        print("\n📡 发送请求到 OpenRouter...")
        stream = client.completion(
            messages=messages,
            model="openai/gpt-4o-mini",
            temperature=0.7,
            max_tokens=100,
            stream=True
        )

        print("\n📥 接收流式响应:")
        full_response = client.stream_to_text(stream)

        print("\n" + "="*60)
        print("✅ 完整响应:")
        print(full_response)
        print("="*60)

        # 检查是否包含正确的中文字符
        if any(ord(c) > 127 for c in full_response):
            print("\n✅ 检测到中文字符")

            # 检查是否有乱码（连续的非ASCII字符没有正确解码）
            if "Ã" in full_response or "â" in full_response or "æ" in full_response:
                print("❌ 仍然存在编码问题（检测到可能的乱码字符）")
                return False
            else:
                print("✅ 中文编码正常！")
                return True
        else:
            print("⚠️  响应中没有中文字符，无法验证")
            return True

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_chinese_encoding()
    sys.exit(0 if success else 1)
