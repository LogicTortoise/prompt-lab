#!/usr/bin/env python3
"""
OpenRouter客户端测试脚本
用于验证流式响应功能
"""
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入客户端
from openrouter_client import OpenRouterClient

def test_streaming():
    """测试流式响应"""
    print("🚀 Testing OpenRouter Streaming Response...")
    print("-" * 50)

    try:
        # 创建客户端
        client = OpenRouterClient()

        # 测试消息
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Count from 1 to 10 slowly, one number per line."}
        ]

        print("📝 Sending request to OpenRouter...")
        print("Model: openai/gpt-4o-mini")
        print("\n🔄 Streaming response:")
        print("-" * 30)

        # 获取流式响应
        stream = client.completion(
            messages=messages,
            model="openai/gpt-4o-mini",
            temperature=0.5,
            max_tokens=100,
            stream=True
        )

        # 处理流式响应
        full_text = ""
        for chunk in stream:
            if chunk.type == 'content' and chunk.content:
                print(chunk.content, end='', flush=True)
                full_text += chunk.content
            elif chunk.type == 'finish':
                print(f"\n\n✅ Stream finished: {chunk.finish_reason}")
            elif chunk.type == 'error':
                print(f"\n❌ Error: {chunk.content}")
                return False

        print("-" * 30)
        print(f"📊 Total response length: {len(full_text)} characters")
        print("\n✅ Streaming test successful!")
        return True

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False


def test_synchronous():
    """测试同步响应"""
    print("\n" + "=" * 50)
    print("🚀 Testing OpenRouter Synchronous Response...")
    print("-" * 50)

    try:
        # 创建客户端
        client = OpenRouterClient()

        # 测试消息
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "What is the capital of France? Answer in one word."}
        ]

        print("📝 Sending synchronous request...")

        # 获取同步响应
        response = client.completion(
            messages=messages,
            model="openai/gpt-4o-mini",
            temperature=0,
            max_tokens=50,
            stream=False
        )

        if 'choices' in response and len(response['choices']) > 0:
            answer = response['choices'][0]['message']['content']
            print(f"📍 Response: {answer}")
            print("\n✅ Synchronous test successful!")
            return True
        else:
            print(f"❌ Unexpected response format: {response}")
            return False

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "=" * 50)
    print("    OpenRouter Client Test Suite")
    print("=" * 50)

    # 检查API密钥
    if not os.getenv('OPENROUTER_API_KEY'):
        print("\n⚠️  Warning: OPENROUTER_API_KEY not found!")
        print("Please set it in .env file or environment variable")
        print("Example: export OPENROUTER_API_KEY=your_key_here")
        sys.exit(1)

    # 运行测试
    test_results = []

    # 测试流式响应
    test_results.append(("Streaming Response", test_streaming()))

    # 测试同步响应
    test_results.append(("Synchronous Response", test_synchronous()))

    # 打印总结
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print("-" * 50)

    all_passed = True
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if not result:
            all_passed = False

    print("=" * 50)

    if all_passed:
        print("\n🎉 All tests passed successfully!")
        sys.exit(0)
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()