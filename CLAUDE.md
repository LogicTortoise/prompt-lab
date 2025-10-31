# Prompt Lab 项目规范

## 文件命名约定 (File Naming Convention)

### 核心设计原则

**一组相关的文件应该共享一个基础名称（base_name），这个名称是 prompt、testset 和 test report 文件名的共同部分。**

### 命名规则

#### 1. Prompt 文件
- 路径: `prompts/{base_name}_{suffix}.json`
- 后缀可选值: `_prompt`, `_master`, `_assistant`
- 示例:
  - `prompts/task_breakdown_master.json`
  - `prompts/helpful_assistant.json`
  - `prompts/code_reviewer_prompt.json`

#### 2. Testset 文件
- 路径: `testsets/{base_name}_{suffix}.json`
- 后缀可选值: `_testset`, `_test`
- 示例:
  - `testsets/task_breakdown_testset.json`
  - `testsets/helpful_test.json`

#### 3. Test Report 文件
- 路径: `reports/test_report_{base_name}_{timestamp}.json`
- 格式: `test_report_{base_name}_{testset_suffix}_{YYYYMMDD}_{HHMMSS}.json`
- 示例:
  - `reports/test_report_task_breakdown_testset_20251020_002647.json`
  - `reports/test_report_helpful_test_20251020_143022.json`

### 基础名称提取算法 (Base Name Extraction)

从文件名中提取基础名称的步骤:

```python
def extract_base_name(name):
    """
    提取文件的基础名称，移除后缀标识
    例如:
        task_breakdown_master.json -> task_breakdown
        task_breakdown_testset.json -> task_breakdown
        helpful_assistant.json -> helpful_assistant
    """
    # 1. 移除 .json 后缀
    if name.endswith('.json'):
        name = name[:-5]

    # 2. 移除常见的后缀标识
    suffixes = ['_prompt', '_master', '_assistant', '_testset', '_test']
    for suffix in suffixes:
        if name.endswith(suffix):
            return name[:-len(suffix)]

    return name
```

### 文件关联匹配逻辑

#### Testset 匹配 Prompt
在 `prompt_manager.html` 的 `loadTestsetsForPrompt()` 函数中:

```javascript
function extractBaseName(name) {
    return name
        .replace(/_(prompt|master|assistant)$/i, '')
        .replace(/\.json$/i, '');
}

const promptBaseName = extractBaseName(promptName);  // "task_breakdown"
const matchingTestsets = allTestsets.filter(ts => {
    const testsetBaseName = extractBaseName(ts.name);
    return testsetBaseName === promptBaseName ||
           ts.filename.startsWith(promptBaseName + '_');
});
```

#### Report 匹配 Prompt
在 `report_server.py` 的 `send_reports_by_prompt()` 函数中:

```python
prompt_base_name = extract_base_name(prompt_name)

# 方法1: 通过 metadata.prompt_file 匹配
prompt_file_base = extract_base_name(metadata.get("prompt_file", ""))
if prompt_file_base == prompt_base_name:
    match = True

# 方法2: 通过 metadata.testset_file 匹配
testset_base = extract_base_name(metadata.get("testset_file", ""))
if testset_base == prompt_base_name:
    match = True

# 方法3: 通过报告文件名匹配
# test_report_{base_name}_*.json
```

### 实际示例

#### 示例组 1: Task Breakdown
- Base Name: `task_breakdown`
- Prompt: `task_breakdown_master.json`
- Testset: `task_breakdown_testset.json`
- Report: `test_report_task_breakdown_testset_20251020_002647.json`
- 匹配结果: ✅ 全部关联

#### 示例组 2: Helpful Assistant
- Base Name: `helpful_assistant`
- Prompt: `helpful_assistant.json`
- Testset: `helpful_test.json` (base: `helpful`)
- Report: `test_report_helpful_test_20251020_143022.json`
- 匹配结果: ⚠️ 不匹配 (base name 不同)

**正确的命名应该是:**
- Testset: `helpful_assistant_testset.json` 或 `helpful_assistant_test.json`
- Report: `test_report_helpful_assistant_testset_*.json`

### 最佳实践

1. **保持一致的 base_name**: 同一组文件必须使用相同的基础名称
2. **使用标准后缀**: 使用约定的后缀（`_master`, `_prompt`, `_testset` 等）
3. **避免歧义**: base_name 本身不应包含标准后缀中的关键词
4. **文件名使用下划线**: 使用 `snake_case` 格式，单词之间用下划线分隔

### 反例 (Bad Examples)

❌ **不一致的 base name**
```
prompt:  task_master.json        (base: task)
testset: task_breakdown_test.json (base: task_breakdown)
```

❌ **使用了冲突的关键词**
```
prompt: master_prompt_master.json  (base: master_prompt，包含 "prompt" 关键词)
```

❌ **缺少标准后缀**
```
prompt: mytask.json              (没有 _master/_prompt/_assistant 后缀)
testset: mytask_data.json        (没有 _testset/_test 后缀)
```

## 代码实现位置

- **JavaScript 实现**: `prompt_manager.html` 中的 `extractBaseName()` 和 `loadTestsetsForPrompt()`
- **Python 实现**: `report_server.py` 中的 `extract_base_name()` 和 `send_reports_by_prompt()`
- **测试验证**: `tests/test_prompt_manager.py` 中的 Playwright 测试套件
