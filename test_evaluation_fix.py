#!/usr/bin/env python3
"""
测试评分系统修复效果
验证移除system prompt后的评分功能
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from openrouter_client import OpenRouterClient
from llm_test_suite import EvaluationSystem, TestResult
from datetime import datetime

def test_evaluation_without_system_prompt():
    """测试不包含system prompt的评分系统"""
    print("🧪 Testing Evaluation System (Fixed Version)")
    print("-" * 50)

    # 创建客户端和评分系统
    client = OpenRouterClient()
    evaluator = EvaluationSystem(client, evaluation_model="openai/gpt-4o-mini")

    # 创建一个测试结果
    test_result = TestResult(
        test_id="test_eval_001",
        input="What is 2+2?",
        output="The answer is 4.",
        validation_requirements="Should correctly answer that 2+2 equals 4",
        score=0,
        evaluation="",
        execution_time=1.0,
        timestamp=datetime.now().isoformat(),
        error=None
    )

    # 空的prompt配置（不应该影响评分）
    empty_prompt_config = {}

    print(f"📝 Test Input: {test_result.input}")
    print(f"📝 Test Output: {test_result.output}")
    print(f"📝 Requirements: {test_result.validation_requirements}")
    print("\n🔄 Evaluating...")

    # 执行评分
    evaluated_result = evaluator.evaluate_result(test_result, empty_prompt_config)

    print(f"\n✅ Evaluation Complete!")
    print(f"Score: {evaluated_result.score}/5")
    print(f"Evaluation: {evaluated_result.evaluation}")

    # 验证评分系统是否正常工作
    if evaluated_result.score > 0 and evaluated_result.evaluation:
        print("\n✅ SUCCESS: Evaluation system works without system prompt!")
        return True
    else:
        print("\n❌ FAILED: Evaluation system did not produce valid results")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  Evaluation System Fix Test")
    print("=" * 50 + "\n")

    success = test_evaluation_without_system_prompt()

    print("\n" + "=" * 50)
    if success:
        print("🎉 Fix verified successfully!")
    else:
        print("⚠️  Fix verification failed")
    print("=" * 50)