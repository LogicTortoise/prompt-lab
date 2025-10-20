"""
LLM测试套件主程序
支持加载prompt、执行测试、评分和生成报告
"""
import json
import os
import sys
import argparse
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from openrouter_client import OpenRouterClient, Message

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class TestCase:
    """测试用例"""
    id: str
    input: str
    validation_requirements: str
    expected_output: Optional[str] = None
    tags: Optional[List[str]] = None


@dataclass
class TestResult:
    """测试结果"""
    test_id: str
    input: str
    output: str
    validation_requirements: str
    score: int
    evaluation: str
    execution_time: float
    timestamp: str
    error: Optional[str] = None


class PromptManager:
    """Prompt管理器"""

    def __init__(self, prompt_dir: str = "prompts"):
        """
        初始化Prompt管理器

        Args:
            prompt_dir: prompt文件所在目录
        """
        self.prompt_dir = Path(prompt_dir)
        self.prompt_dir.mkdir(exist_ok=True)

    def load_prompt(self, filename: str) -> Dict[str, Any]:
        """
        加载prompt文件

        Args:
            filename: prompt文件名

        Returns:
            prompt配置字典
        """
        filepath = self.prompt_dir / filename
        if not filepath.exists():
            # 尝试直接作为路径加载
            filepath = Path(filename)
            if not filepath.exists():
                raise FileNotFoundError(f"Prompt file not found: {filename}")

        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_prompt(self, filename: str, prompt_data: Dict[str, Any]):
        """
        保存prompt文件

        Args:
            filename: prompt文件名
            prompt_data: prompt数据
        """
        filepath = self.prompt_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(prompt_data, f, indent=2, ensure_ascii=False)


class TestExecutor:
    """测试执行器"""

    def __init__(self, client: OpenRouterClient, prompt_config: Dict[str, Any]):
        """
        初始化测试执行器

        Args:
            client: OpenRouter客户端
            prompt_config: prompt配置
        """
        self.client = client
        self.prompt_config = prompt_config
        self.system_prompt = prompt_config.get('system_prompt', '')
        self.model = prompt_config.get('model', 'openai/gpt-4o')
        self.temperature = prompt_config.get('temperature', 1.0)
        self.max_tokens = prompt_config.get('max_tokens', 4096)

    def execute_test(self, test_case: TestCase) -> TestResult:
        """
        执行单个测试用例

        Args:
            test_case: 测试用例

        Returns:
            测试结果
        """
        start_time = time.time()

        try:
            # 构建消息
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": test_case.input}
            ]

            # 调用LLM
            logger.info(f"Executing test {test_case.id}...")

            # 使用流式响应
            stream = self.client.completion(
                messages=messages,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )

            # 收集完整响应
            response_text = self.client.stream_to_text(stream)

            execution_time = time.time() - start_time

            # 返回测试结果（评分将在后续步骤进行）
            return TestResult(
                test_id=test_case.id,
                input=test_case.input,
                output=response_text,
                validation_requirements=test_case.validation_requirements,
                score=0,  # 将由评分系统填充
                evaluation="",  # 将由评分系统填充
                execution_time=execution_time,
                timestamp=datetime.now().isoformat(),
                error=None
            )

        except Exception as e:
            logger.error(f"Error executing test {test_case.id}: {e}")
            return TestResult(
                test_id=test_case.id,
                input=test_case.input,
                output="",
                validation_requirements=test_case.validation_requirements,
                score=0,
                evaluation=f"Execution error: {str(e)}",
                execution_time=time.time() - start_time,
                timestamp=datetime.now().isoformat(),
                error=str(e)
            )


class EvaluationSystem:
    """评分系统"""

    def __init__(self, client: OpenRouterClient, evaluation_model: str = "openai/gpt-4o"):
        """
        初始化评分系统

        Args:
            client: OpenRouter客户端
            evaluation_model: 用于评分的模型
        """
        self.client = client
        self.evaluation_model = evaluation_model

    def evaluate_result(self, test_result: TestResult, test_prompt: Dict) -> TestResult:
        """
        对测试结果进行评分

        Args:
            test_result: 测试结果
            test_prompt: 测试使用的prompt配置

        Returns:
            更新后的测试结果（包含评分）
        """
        # 构建评分prompt
        evaluation_prompt = f"""
You are an AI evaluation system. Your task is to evaluate the quality of an AI response based on specific requirements.

Original Input:
{test_result.input}

AI Response:
{test_result.output}

Validation Requirements:
{test_result.validation_requirements}

Please evaluate the response and provide:
1. A score from 1 to 5 where:
   - 1: Completely fails to meet requirements
   - 2: Partially meets requirements with major issues
   - 3: Meets basic requirements with some issues
   - 4: Meets requirements well with minor issues
   - 5: Perfectly meets all requirements

2. A brief explanation of your evaluation (2-3 sentences)

Please respond in the following JSON format:
{{
    "score": <number 1-5>,
    "evaluation": "<your evaluation explanation>"
}}
"""

        try:
            messages = [
                {"role": "system", "content": "You are a precise evaluation system that provides scores in JSON format."},
                {"role": "user", "content": evaluation_prompt}
            ]

            # 使用同步调用进行评分
            response = self.client.completion(
                messages=messages,
                model=self.evaluation_model,
                temperature=0.3,  # 低温度以获得更一致的评分
                max_tokens=500,
                stream=False
            )

            if 'choices' in response and len(response['choices']) > 0:
                evaluation_text = response['choices'][0]['message']['content']

                # 尝试解析JSON响应
                try:
                    # 提取JSON部分（处理可能的额外文本）
                    import re
                    json_match = re.search(r'\{[^}]+\}', evaluation_text, re.DOTALL)
                    if json_match:
                        evaluation_data = json.loads(json_match.group())
                        test_result.score = int(evaluation_data.get('score', 0))
                        test_result.evaluation = evaluation_data.get('evaluation', 'No evaluation provided')
                    else:
                        test_result.score = 0
                        test_result.evaluation = "Failed to parse evaluation response"
                except (json.JSONDecodeError, ValueError) as e:
                    logger.warning(f"Failed to parse evaluation JSON: {e}")
                    test_result.score = 0
                    test_result.evaluation = f"JSON parse error: {evaluation_text[:200]}"
            else:
                test_result.score = 0
                test_result.evaluation = "No response from evaluation model"

        except Exception as e:
            logger.error(f"Error evaluating test {test_result.test_id}: {e}")
            test_result.score = 0
            test_result.evaluation = f"Evaluation error: {str(e)}"

        return test_result


class ReportGenerator:
    """报告生成器"""

    def __init__(self, output_dir: str = "reports"):
        """
        初始化报告生成器

        Args:
            output_dir: 报告输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def generate_report(
        self,
        test_results: List[TestResult],
        prompt_config: Dict[str, Any],
        testset_name: str
    ) -> str:
        """
        生成测试报告

        Args:
            test_results: 测试结果列表
            prompt_config: 使用的prompt配置
            testset_name: 测试集名称

        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"test_report_{testset_name}_{timestamp}.json"
        report_path = self.output_dir / report_filename

        # 计算统计信息
        total_tests = len(test_results)
        successful_tests = len([r for r in test_results if r.error is None])
        failed_tests = total_tests - successful_tests
        average_score = sum(r.score for r in test_results) / total_tests if total_tests > 0 else 0
        total_execution_time = sum(r.execution_time for r in test_results)

        # 分数分布
        score_distribution = {i: 0 for i in range(1, 6)}
        for result in test_results:
            if result.score > 0:
                score_distribution[result.score] += 1

        report = {
            "metadata": {
                "testset_name": testset_name,
                "timestamp": timestamp,
                "prompt_file": prompt_config.get('name', 'unknown'),
                "model": prompt_config.get('model', 'unknown'),
                "temperature": prompt_config.get('temperature', 1.0)
            },
            "summary": {
                "total_tests": total_tests,
                "successful_tests": successful_tests,
                "failed_tests": failed_tests,
                "average_score": round(average_score, 2),
                "total_execution_time": round(total_execution_time, 2),
                "score_distribution": score_distribution
            },
            "test_results": [asdict(result) for result in test_results]
        }

        # 保存JSON报告
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        # 生成Markdown报告
        markdown_path = report_path.with_suffix('.md')
        self._generate_markdown_report(report, markdown_path)

        # 更新报告索引
        self._update_report_index(report_filename, report)

        logger.info(f"Report saved to {report_path}")
        logger.info(f"Markdown report saved to {markdown_path}")

        return str(report_path)

    def _update_report_index(self, filename: str, report: Dict):
        """
        更新报告索引文件

        Args:
            filename: 报告文件名
            report: 报告内容
        """
        index_path = self.output_dir / "index.json"

        # 读取现有索引
        if index_path.exists():
            with open(index_path, 'r', encoding='utf-8') as f:
                index = json.load(f)
        else:
            index = {"reports": []}

        # 添加新报告信息
        report_info = {
            "filename": filename,
            "testset_name": report['metadata']['testset_name'],
            "timestamp": report['metadata']['timestamp'],
            "model": report['metadata']['model'],
            "total_tests": report['summary']['total_tests'],
            "successful_tests": report['summary']['successful_tests'],
            "average_score": report['summary']['average_score'],
            "created_at": datetime.now().isoformat()
        }

        # 添加到列表开头
        index["reports"].insert(0, report_info)

        # 只保留最近10个报告
        index["reports"] = index["reports"][:10]

        # 保存索引文件
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2, ensure_ascii=False)

        logger.info(f"Updated report index with {len(index['reports'])} reports")

    def _generate_markdown_report(self, report: Dict, output_path: Path):
        """生成Markdown格式的报告"""
        md_content = f"""# Test Report

## Metadata
- **Testset**: {report['metadata']['testset_name']}
- **Timestamp**: {report['metadata']['timestamp']}
- **Prompt File**: {report['metadata']['prompt_file']}
- **Model**: {report['metadata']['model']}
- **Temperature**: {report['metadata']['temperature']}

## Summary
- **Total Tests**: {report['summary']['total_tests']}
- **Successful Tests**: {report['summary']['successful_tests']}
- **Failed Tests**: {report['summary']['failed_tests']}
- **Average Score**: {report['summary']['average_score']}/5
- **Total Execution Time**: {report['summary']['total_execution_time']:.2f} seconds

## Score Distribution
"""
        for score, count in report['summary']['score_distribution'].items():
            md_content += f"- Score {score}: {count} tests\n"

        md_content += "\n## Test Results\n\n"

        for result in report['test_results']:
            md_content += f"""### Test ID: {result['test_id']}
- **Score**: {result['score']}/5
- **Execution Time**: {result['execution_time']:.2f}s
- **Evaluation**: {result['evaluation']}
- **Error**: {result['error'] if result['error'] else 'None'}

---

"""

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)


class LLMTestSuite:
    """LLM测试套件主类"""

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化测试套件

        Args:
            api_key: OpenRouter API密钥
        """
        self.client = OpenRouterClient(api_key)
        self.prompt_manager = PromptManager()
        self.report_generator = ReportGenerator()

    def load_testset(self, testset_path: str) -> List[TestCase]:
        """
        加载测试集

        Args:
            testset_path: 测试集文件路径

        Returns:
            测试用例列表
        """
        with open(testset_path, 'r', encoding='utf-8') as f:
            testset_data = json.load(f)

        test_cases = []
        for test_data in testset_data.get('tests', []):
            test_case = TestCase(
                id=test_data['id'],
                input=test_data['input'],
                validation_requirements=test_data['validation_requirements'],
                expected_output=test_data.get('expected_output'),
                tags=test_data.get('tags', [])
            )
            test_cases.append(test_case)

        logger.info(f"Loaded {len(test_cases)} test cases from {testset_path}")
        return test_cases

    def run_tests(
        self,
        prompt_file: str,
        testset_file: str,
        parallel: bool = False,
        max_workers: int = 5
    ) -> str:
        """
        运行测试

        Args:
            prompt_file: prompt配置文件路径
            testset_file: 测试集文件路径
            parallel: 是否并行执行测试
            max_workers: 并行执行的最大工作线程数

        Returns:
            报告文件路径
        """
        # 加载prompt配置
        prompt_config = self.prompt_manager.load_prompt(prompt_file)
        logger.info(f"Loaded prompt configuration from {prompt_file}")

        # 加载测试集
        test_cases = self.load_testset(testset_file)

        # 创建执行器和评分系统
        executor = TestExecutor(self.client, prompt_config)
        evaluator = EvaluationSystem(self.client)

        # 执行测试
        test_results = []

        if parallel:
            logger.info(f"Running tests in parallel with {max_workers} workers...")
            with ThreadPoolExecutor(max_workers=max_workers) as executor_pool:
                # 提交所有测试任务
                future_to_test = {
                    executor_pool.submit(executor.execute_test, test_case): test_case
                    for test_case in test_cases
                }

                # 收集结果
                for future in as_completed(future_to_test):
                    test_case = future_to_test[future]
                    try:
                        result = future.result()
                        # 评分
                        result = evaluator.evaluate_result(result, prompt_config)
                        test_results.append(result)
                        logger.info(f"Completed test {result.test_id} with score {result.score}/5")
                    except Exception as e:
                        logger.error(f"Test {test_case.id} failed: {e}")
        else:
            logger.info("Running tests sequentially...")
            for test_case in test_cases:
                result = executor.execute_test(test_case)
                # 评分
                result = evaluator.evaluate_result(result, prompt_config)
                test_results.append(result)
                logger.info(f"Completed test {result.test_id} with score {result.score}/5")

        # 生成报告
        testset_name = Path(testset_file).stem
        report_path = self.report_generator.generate_report(
            test_results,
            prompt_config,
            testset_name
        )

        # 打印摘要
        total_tests = len(test_results)
        average_score = sum(r.score for r in test_results) / total_tests if total_tests > 0 else 0
        print(f"\n{'='*50}")
        print(f"Test Suite Completed!")
        print(f"Total Tests: {total_tests}")
        print(f"Average Score: {average_score:.2f}/5")
        print(f"Report saved to: {report_path}")
        print(f"{'='*50}\n")

        return report_path


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='LLM Test Suite')
    parser.add_argument('--prompt', required=True, help='Path to prompt JSON file')
    parser.add_argument('--testset', required=True, help='Path to testset JSON file')
    parser.add_argument('--api-key', help='OpenRouter API key (or set OPENROUTER_API_KEY env var)')
    parser.add_argument('--parallel', action='store_true', help='Run tests in parallel')
    parser.add_argument('--workers', type=int, default=5, help='Number of parallel workers')

    args = parser.parse_args()

    # 设置API密钥
    if args.api_key:
        os.environ['OPENROUTER_API_KEY'] = args.api_key

    # 创建测试套件并运行测试
    suite = LLMTestSuite()
    suite.run_tests(
        prompt_file=args.prompt,
        testset_file=args.testset,
        parallel=args.parallel,
        max_workers=args.workers
    )


if __name__ == "__main__":
    main()
