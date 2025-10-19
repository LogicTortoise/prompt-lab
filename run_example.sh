#!/bin/bash

# 简单的示例运行脚本

echo "🚀 LLM Test Suite - Example Runner"
echo "=================================="

# 检查是否设置了API密钥
if [ -z "$OPENROUTER_API_KEY" ]; then
    echo "⚠️  Warning: OPENROUTER_API_KEY not set in environment"
    echo "   Please set it using: export OPENROUTER_API_KEY=your_key_here"
    echo "   Or create a .env file from .env.example"
    exit 1
fi

# 创建必要的目录
mkdir -p reports

echo ""
echo "📝 Running example test suite..."
echo "   Prompt: prompts/example_prompt.json"
echo "   Testset: testsets/example_testset.json"
echo ""

# 运行测试
python3 llm_test_suite.py \
    --prompt prompts/example_prompt.json \
    --testset testsets/example_testset.json \
    --parallel \
    --workers 3

echo ""
echo "✅ Test complete! Check the reports/ directory for results."
echo ""