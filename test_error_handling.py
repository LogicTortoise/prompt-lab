#!/usr/bin/env python3
"""
测试OpenRouter客户端错误处理
验证stream_to_text方法能正确输出错误信息
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from openrouter_client import OpenRouterClient, StreamChunk

def test_error_handling_with_invalid_api_key():
    """测试使用无效API密钥时的错误处理"""
    print("🧪 Test 1: Invalid API Key")
    print("-" * 50)

    # 使用无效的API密钥
    try:
        client = OpenRouterClient(api_key="invalid_key_12345")

        messages = [
            {"role": "user", "content": "Hello"}
        ]

        print("📝 Attempting request with invalid API key...")
        stream = client.completion(
            messages=messages,
            model="openai/gpt-4o-mini",
            stream=True
        )

        # 这应该会捕获并输出错误
        result = client.stream_to_text(stream)
        print(f"Result: {result}")

    except RuntimeError as e:
        print(f"✅ Caught expected error: {e}")
        return True
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def test_error_handling_with_invalid_model():
    """测试使用无效模型名时的错误处理"""
    print("\n🧪 Test 2: Invalid Model Name")
    print("-" * 50)

    try:
        client = OpenRouterClient()

        messages = [
            {"role": "user", "content": "Hello"}
        ]

        print("📝 Attempting request with invalid model...")
        stream = client.completion(
            messages=messages,
            model="invalid/model-that-does-not-exist",
            stream=True
        )

        result = client.stream_to_text(stream)
        print(f"Result: {result}")

        # 检查是否包含错误信息
        if "[ERROR]" in result:
            print("✅ Error message was included in output")
            return True
        else:
            print("❌ Error message was not included")
            return False

    except RuntimeError as e:
        # 这是预期的行为 - 当只有错误时会抛出异常
        print(f"✅ Correctly raised exception for error-only stream: {e}")
        return True
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def test_mock_error_stream():
    """测试模拟的错误流处理"""
    print("\n🧪 Test 3: Mock Error Stream")
    print("-" * 50)

    client = OpenRouterClient()

    # 创建一个模拟的错误流生成器
    def mock_error_stream():
        yield StreamChunk(type='content', content='Starting response...')
        yield StreamChunk(type='error', content='Connection timeout: API request failed')

    print("📝 Processing mock error stream...")

    try:
        result = client.stream_to_text(mock_error_stream())
        print(f"Result: {result}")

        # 部分内容后跟错误应该返回两者
        if "Starting response" in result and "[ERROR]" in result:
            print("✅ Both content and error were captured")
            return True

    except Exception as e:
        print(f"Exception: {e}")
        return False


def test_only_error_stream():
    """测试只有错误的流处理"""
    print("\n🧪 Test 4: Error-Only Stream")
    print("-" * 50)

    client = OpenRouterClient()

    # 创建一个只有错误的流生成器
    def error_only_stream():
        yield StreamChunk(type='error', content='Authentication failed')

    print("📝 Processing error-only stream...")

    try:
        result = client.stream_to_text(error_only_stream())
        print(f"❌ Should have raised exception but got: {result}")
        return False

    except RuntimeError as e:
        print(f"✅ Correctly raised exception: {e}")
        return True


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("  OpenRouter Error Handling Tests")
    print("=" * 60)

    tests = [
        ("Invalid API Key", test_error_handling_with_invalid_api_key),
        ("Invalid Model", test_error_handling_with_invalid_model),
        ("Mock Error Stream", test_mock_error_stream),
        ("Error-Only Stream", test_only_error_stream)
    ]

    results = []

    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))

    # 打印总结
    print("\n" + "=" * 60)
    print("📊 Test Summary:")
    print("-" * 60)

    all_passed = True
    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if not success:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n🎉 All error handling tests passed!")
    else:
        print("\n⚠️  Some tests failed. Error handling needs improvement.")


if __name__ == "__main__":
    main()