# LLM Test Suite - OpenRouter流式响应测试框架

一个强大的LLM测试框架，支持OpenRouter API的流式响应，可以自动执行测试、评分并生成详细的测试报告。

## 特性

- ✨ **OpenRouter流式响应支持** - 实时获取模型响应，支持SSE (Server-Sent Events)
- 📝 **灵活的Prompt管理** - 通过JSON配置文件管理系统提示词
- 🧪 **自动化测试执行** - 批量运行测试用例，支持并行执行
- 📊 **智能评分系统** - 使用LLM对测试结果进行自动评分（1-5分）
- 📈 **详细的测试报告** - 生成JSON和Markdown格式的测试报告
- 🔄 **可扩展架构** - 模块化设计，易于扩展和定制

## 安装

### 1. 克隆仓库
```bash
git clone https://github.com/yourusername/prompt-lab.git
cd prompt-lab
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，添加你的 OpenRouter API 密钥
```

## 快速开始

### 1. 准备Prompt配置文件

创建一个prompt配置文件 `prompts/my_prompt.json`:

```json
{
  "name": "my_assistant",
  "system_prompt": "You are a helpful AI assistant...",
  "model": "openai/gpt-4o-mini",
  "temperature": 0.7,
  "max_tokens": 2048
}
```

### 2. 创建测试集

创建测试集文件 `testsets/my_testset.json`:

```json
{
  "name": "my_test_suite",
  "tests": [
    {
      "id": "test_001",
      "input": "What is 2+2?",
      "validation_requirements": "Should correctly answer 4",
      "expected_output": "4"
    }
  ]
}
```

### 3. 运行测试

```bash
# 基本运行
python3 llm_test_suite.py --prompt prompts/example_prompt.json --testset testsets/example_testset.json

# 并行执行（更快）
python3 llm_test_suite.py --prompt prompts/example_prompt.json --testset testsets/example_testset.json --parallel --workers 5

# 使用环境变量中的API密钥
export OPENROUTER_API_KEY=your_key_here
python3 llm_test_suite.py --prompt prompts/example_prompt.json --testset testsets/example_testset.json

# 或直接传递API密钥
python3 llm_test_suite.py --prompt prompts/example_prompt.json --testset testsets/example_testset.json --api-key your_key_here
```

## 文件结构

```
prompt-lab/
├── openrouter_client.py    # OpenRouter客户端（支持流式响应）
├── llm_test_suite.py        # 主测试框架
├── report_server.py         # HTTP服务器（提供API和静态文件服务）
├── prompt_manager.html      # Prompt & Testset 管理界面
├── report_viewer.html       # 测试报告查看器
├── restart.sh               # 服务重启脚本
├── prompts/                 # Prompt配置文件目录
│   ├── example_prompt.json  # 示例prompt配置
│   └── task_breakdown_master.json  # 任务拆解prompt
├── testsets/                # 测试集目录
│   ├── example_testset.json # 示例测试集
│   └── task_breakdown_testset.json # 任务拆解测试集
├── schema/                  # JSON Schema定义
│   ├── prompt_schema.json   # Prompt配置文件的Schema
│   └── testset_schema.json  # Testset文件的Schema
├── reports/                 # 测试报告输出目录（自动创建）
│   ├── index.json          # 报告索引（最近10个报告）
│   ├── test_report_*.json  # JSON格式报告
│   └── test_report_*.md    # Markdown格式报告
├── requirements.txt         # Python依赖
├── .env.example            # 环境变量示例
├── README.md               # 本文档
└── VIEWER_USAGE.md         # 报告查看器使用指南
```

## 核心模块说明

### OpenRouterClient
- 支持流式响应（SSE）
- 自动处理API错误和重试
- 支持同步和异步调用模式

### PromptManager
- 加载和管理prompt配置
- 支持多版本prompt管理

### TestExecutor
- 执行单个或批量测试用例
- 支持并行执行提高效率
- 实时显示执行进度

### EvaluationSystem
- 使用LLM进行智能评分
- 1-5分评分标准
- 提供详细的评分理由

### ReportGenerator
- 生成JSON格式的详细报告
- 生成Markdown格式的可读报告
- 包含统计信息和分数分布

## 测试报告

测试完成后，将在 `reports/` 目录生成两种格式的报告：

### JSON报告示例
```json
{
  "metadata": {
    "testset_name": "example_testset",
    "timestamp": "20241019_143022",
    "model": "openai/gpt-4o-mini",
    "temperature": 0.7
  },
  "summary": {
    "total_tests": 10,
    "successful_tests": 10,
    "failed_tests": 0,
    "average_score": 4.3,
    "score_distribution": {
      "1": 0,
      "2": 0,
      "3": 1,
      "4": 4,
      "5": 5
    }
  },
  "test_results": [...]
}
```

### Markdown报告
自动生成易读的Markdown报告，包含：
- 测试元数据
- 统计摘要
- 分数分布
- 详细的测试结果

## Web管理界面

本项目提供了两个Web界面，帮助您更好地管理和查看测试内容。

### 启动服务

```bash
# 启动服务器
python3 report_server.py

# 或使用重启脚本（推荐）
./restart.sh
```

服务器将在 `http://localhost:8888` 启动。

### 1. Prompt & Testset 管理器

打开浏览器访问：
```
http://localhost:8888/prompt_manager.html
```

功能特性：
- 📝 **Prompt 管理**
  - 查看所有 Prompt 配置
  - 新建和编辑 Prompt
  - 实时查看 Prompt 详情
- 🧪 **Testset 管理**
  - 查看与 Prompt 相关的 Testset
  - 新建和编辑 Testset
  - JSON 格式编辑器
- 📊 **关联报告**
  - 查看每个 Prompt 的测试报告
  - 一键跳转到详细报告
- 🎨 **直观界面**
  - 左右分栏布局
  - 实时保存和更新
  - 美观的卡片式展示

### 2. 测试报告查看器

打开浏览器访问：
```
http://localhost:8888/report_viewer.html
```

报告查看器功能：
- 📋 左侧边栏显示最近10个测试报告
- 📊 统计卡片展示总览信息
- 📈 分数分布图表可视化
- 📝 详细测试结果表格
- 🔄 支持手动上传JSON报告文件

详细使用说明请参考：[VIEWER_USAGE.md](VIEWER_USAGE.md)

## JSON Schema定义

项目使用JSON Schema定义配置文件格式，确保文件结构正确性。

### Prompt配置文件Schema

位置：`schema/prompt_schema.json`

必需字段：
- `name`: 字符串，prompt的唯一标识
- `description`: 字符串，prompt的描述
- `system_prompt`: 字符串，系统提示词内容
- `model`: 字符串，使用的模型（OpenRouter格式）

可选字段：
- `temperature`: 数字（0-2），生成温度，默认0.7
- `max_tokens`: 整数，最大token数，默认4096

### Testset文件Schema

位置：`schema/testset_schema.json`

必需字段：
- `tests`: 数组，包含测试用例

每个测试用例包含：
- `id`: 字符串，测试用例ID（格式：test_XXX）
- `input`: 字符串，输入内容
- `validation_requirements`: 字符串，验证要求

可选字段：
- `expected_output`: 字符串，期望输出
- `tags`: 字符串数组，标签

您可以使用这些Schema文件来验证配置文件的正确性，或在IDE中获得智能提示。

## 高级功能

### 1. 自定义评分模型
```python
evaluator = EvaluationSystem(client, evaluation_model="openai/gpt-4o")
```

### 2. 流式响应处理
```python
client = OpenRouterClient()
stream = client.stream_completion(messages, model="openai/gpt-4o")
for chunk in stream:
    if chunk.type == 'content':
        print(chunk.content, end='', flush=True)
```

### 3. 批量测试管理
```python
suite = LLMTestSuite()
# 运行多个测试集
for testset in testset_files:
    suite.run_tests(prompt_file, testset)
```

## 支持的模型

通过OpenRouter，支持访问多种模型：
- OpenAI: gpt-4o, gpt-4o-mini, gpt-3.5-turbo
- Anthropic: claude-3-opus, claude-3-sonnet
- Google: gemini-pro
- 以及更多...

## 最佳实践

1. **Prompt设计**
   - 保持system prompt清晰明确
   - 适当调整temperature以平衡创造性和一致性

2. **测试用例设计**
   - 每个测试用例应有明确的验证要求
   - 包含不同类型的测试（事实性、创造性、推理等）

3. **评分标准**
   - validation_requirements要具体明确
   - 可以提供expected_output作为参考

4. **性能优化**
   - 使用并行执行提高测试速度
   - 合理设置max_workers避免API限流

## 故障排除

### API密钥错误
确保在 `.env` 文件或环境变量中正确设置了 `OPENROUTER_API_KEY`

### 流式响应中断
检查网络连接，可能需要配置代理：
```bash
export HTTPS_PROXY=http://your-proxy:port
```

### JSON解析错误
确保prompt和testset文件格式正确，使用JSON验证工具检查

## 贡献

欢迎提交Issue和Pull Request！

## 许可

MIT License

## 联系方式

如有问题或建议，请创建Issue或联系维护者。