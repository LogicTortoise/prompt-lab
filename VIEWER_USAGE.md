# 报告查看器使用指南

## 📊 功能特性

改进后的报告查看器实现了数据与展示分离，具有以下特性：

- **自动加载最近10个报告** - 左侧边栏显示最近的测试报告列表
- **点击切换报告** - 点击不同报告即可查看其详细内容
- **实时更新** - 每次运行测试都会自动更新报告索引
- **支持手动上传** - 可以上传任意JSON格式的测试报告
- **美观的数据可视化** - 包括统计卡片、分数分布图和详细测试结果表格

## 🚀 快速开始

### 1. 运行测试生成报告

```bash
# 激活虚拟环境
source venv/bin/activate

# 设置API密钥
export OPENROUTER_API_KEY=your_api_key

# 运行测试
python3 llm_test_suite.py --prompt prompts/example_prompt.json --testset testsets/example_testset.json
```

每次运行测试都会：
- 生成JSON报告（`reports/test_report_*.json`）
- 生成Markdown报告（`reports/test_report_*.md`）
- 更新报告索引（`reports/index.json`）

### 2. 启动HTTP服务器

```bash
# 启动服务器（在项目根目录）
python3 report_server.py
```

服务器将在 `http://localhost:8888` 启动，并提供：
- `/api/reports` - 获取报告列表
- `/api/report/{filename}` - 获取特定报告内容
- `/report_viewer.html` - 报告查看器页面

### 3. 查看报告

打开浏览器访问：
```
http://localhost:8888/report_viewer.html
```

或者直接使用命令：
```bash
open http://localhost:8888/report_viewer.html
```

## 💡 使用技巧

### 左侧边栏
- **报告列表** - 显示最近10个报告的摘要信息
- **点击报告** - 切换显示不同报告的详细内容
- **高亮显示** - 当前选中的报告会有紫色边框
- **上传文件** - 可以上传历史报告JSON文件查看

### 右侧内容区
- **统计卡片** - 总测试数、成功率、平均分、总耗时
- **分数分布图** - 可视化展示1-5分的测试数量分布
- **详细结果表格** - 显示每个测试的输入、输出、评分和评价
- **悬停查看** - 鼠标悬停在截断的文本上可查看完整内容

## 🔧 高级用法

### 自定义端口

编辑 `report_server.py`，修改 `PORT` 变量：
```python
PORT = 8888  # 改成你想要的端口
```

### 报告索引管理

报告索引文件 `reports/index.json` 自动维护：
- 每次运行测试自动更新
- 只保留最近10个报告
- 包含报告摘要信息（文件名、测试集名称、时间戳、模型、测试数、分数等）

### 离线使用

如果不想启动服务器，可以：
1. 直接双击打开 `report_viewer.html`
2. 使用"上传报告"功能手动加载JSON文件
3. 数据会保存在浏览器的 localStorage 中

## 📝 文件说明

- `report_viewer.html` - 报告查看器前端页面（单文件应用）
- `report_server.py` - 简单的HTTP服务器，提供API和文件服务
- `reports/index.json` - 报告索引文件（自动生成和维护）
- `reports/test_report_*.json` - 测试报告数据文件
- `reports/test_report_*.md` - Markdown格式报告

## 🎯 架构优势

### 数据与展示分离
- **JSON数据** - 结构化数据，可被多种工具处理
- **通用查看器** - 一个HTML文件查看所有报告
- **无冗余** - 不再为每个测试生成重复的HTML代码

### 灵活性
- 可以轻松添加新的数据可视化功能
- JSON数据可被其他工具（如Python脚本、数据分析工具）使用
- 查看器可以独立于测试系统部署

### 可扩展性
- 支持添加更多图表和可视化
- 可以集成到CI/CD流程中
- 可以连接数据库存储历史报告

## 🐛 故障排除

### 服务器无法启动
- 检查端口8888是否被占用
- 尝试使用其他端口

### 报告列表为空
- 确保已运行过测试生成报告
- 检查 `reports/index.json` 是否存在
- 尝试手动上传JSON报告文件

### 无法加载报告内容
- 确保HTTP服务器正在运行
- 检查浏览器控制台的错误信息
- 验证JSON文件格式是否正确

## 📚 参考资料

- 测试套件主程序：`llm_test_suite.py`
- OpenRouter客户端：`openrouter_client.py`
- 示例配置：`prompts/example_prompt.json`
- 示例测试集：`testsets/example_testset.json`
