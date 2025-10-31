#!/usr/bin/env python3
"""
简单的HTTP服务器，用于提供报告文件服务
支持CORS以允许本地HTML文件访问
"""

import http.server
import socketserver
import json
import os
from pathlib import Path

PORT = 8888
REPORTS_DIR = "reports"
PROMPTS_DIR = "prompts"
TESTSETS_DIR = "testsets"

def extract_base_name(name):
    """
    提取文件的基础名称，移除后缀标识
    例如:
        task_breakdown_master.json -> task_breakdown
        task_breakdown_testset.json -> task_breakdown
        helpful_assistant.json -> helpful_assistant
    """
    # 移除 .json 后缀
    if name.endswith('.json'):
        name = name[:-5]

    # 移除常见的后缀标识
    suffixes = ['_prompt', '_master', '_assistant', '_testset', '_test']
    for suffix in suffixes:
        if name.endswith(suffix):
            return name[:-len(suffix)]

    return name

class CORSRequestHandler(http.server.SimpleHTTPRequestHandler):
    """支持CORS的HTTP请求处理器"""

    def __init__(self, *args, **kwargs):
        # 设置服务目录
        super().__init__(*args, directory=".", **kwargs)

    def end_headers(self):
        """添加CORS头"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def do_OPTIONS(self):
        """处理OPTIONS预检请求"""
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        """处理GET请求"""
        # 提供特殊的API端点
        if self.path == '/api/reports':
            self.send_reports_list()
        elif self.path.startswith('/api/report/'):
            self.send_report_content(self.path[12:])  # 去掉 /api/report/ 前缀
        elif self.path == '/api/prompts':
            self.send_prompts_list()
        elif self.path.startswith('/api/prompt/'):
            self.send_prompt_content(self.path[12:])  # 去掉 /api/prompt/ 前缀
        elif self.path == '/api/testsets':
            self.send_testsets_list()
        elif self.path.startswith('/api/testset/'):
            self.send_testset_content(self.path[13:])  # 去掉 /api/testset/ 前缀
        elif self.path.startswith('/api/reports/by-prompt/'):
            prompt_name = self.path[23:]  # 去掉 /api/reports/by-prompt/ 前缀
            self.send_reports_by_prompt(prompt_name)
        else:
            # 默认文件服务
            super().do_GET()

    def send_reports_list(self):
        """发送报告列表"""
        index_path = Path(REPORTS_DIR) / "index.json"

        if index_path.exists():
            with open(index_path, 'r', encoding='utf-8') as f:
                data = f.read()

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(data.encode('utf-8'))
        else:
            # 如果没有索引文件，扫描目录
            reports = []
            reports_dir = Path(REPORTS_DIR)

            if reports_dir.exists():
                for json_file in sorted(reports_dir.glob("test_report_*.json"), reverse=True)[:10]:
                    reports.append({
                        "filename": json_file.name,
                        "created_at": json_file.stat().st_mtime
                    })

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"reports": reports}).encode('utf-8'))

    def send_report_content(self, filename):
        """发送报告内容"""
        report_path = Path(REPORTS_DIR) / filename

        if report_path.exists() and report_path.suffix == '.json':
            with open(report_path, 'r', encoding='utf-8') as f:
                data = f.read()

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(data.encode('utf-8'))
        else:
            self.send_error(404, f"Report not found: {filename}")

    def send_prompts_list(self):
        """发送prompt列表"""
        prompts = []
        prompts_dir = Path(PROMPTS_DIR)

        if prompts_dir.exists():
            for json_file in sorted(prompts_dir.glob("*.json")):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        prompts.append({
                            "filename": json_file.name,
                            "name": data.get("name", json_file.stem),
                            "description": data.get("description", ""),
                            "model": data.get("model", "")
                        })
                except Exception as e:
                    print(f"Error reading {json_file}: {e}")

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"prompts": prompts}, ensure_ascii=False).encode('utf-8'))

    def send_prompt_content(self, filename):
        """发送prompt内容"""
        prompt_path = Path(PROMPTS_DIR) / filename

        if prompt_path.exists() and prompt_path.suffix == '.json':
            with open(prompt_path, 'r', encoding='utf-8') as f:
                data = f.read()

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(data.encode('utf-8'))
        else:
            self.send_error(404, f"Prompt not found: {filename}")

    def send_testsets_list(self):
        """发送testset列表"""
        testsets = []
        testsets_dir = Path(TESTSETS_DIR)

        if testsets_dir.exists():
            for json_file in sorted(testsets_dir.glob("*.json")):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        testsets.append({
                            "filename": json_file.name,
                            "name": data.get("testset_name", data.get("name", json_file.stem)),
                            "description": data.get("description", ""),
                            "test_count": len(data.get("tests", []))
                        })
                except Exception as e:
                    print(f"Error reading {json_file}: {e}")

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"testsets": testsets}, ensure_ascii=False).encode('utf-8'))

    def send_testset_content(self, filename):
        """发送testset内容"""
        testset_path = Path(TESTSETS_DIR) / filename

        if testset_path.exists() and testset_path.suffix == '.json':
            with open(testset_path, 'r', encoding='utf-8') as f:
                data = f.read()

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(data.encode('utf-8'))
        else:
            self.send_error(404, f"Testset not found: {filename}")

    def send_reports_by_prompt(self, prompt_name):
        """发送与指定prompt相关的报告"""
        index_path = Path(REPORTS_DIR) / "index.json"

        if not index_path.exists():
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"reports": []}).encode('utf-8'))
            return

        with open(index_path, 'r', encoding='utf-8') as f:
            index = json.load(f)

        # 提取prompt的基础名称
        prompt_base_name = extract_base_name(prompt_name)

        # 过滤出匹配的报告（基于基础名称匹配）
        filtered_reports = []
        for report_info in index.get("reports", []):
            # 尝试从报告文件中读取完整信息
            report_path = Path(REPORTS_DIR) / report_info["filename"]
            if report_path.exists():
                try:
                    with open(report_path, 'r', encoding='utf-8') as rf:
                        report_data = json.load(rf)
                        metadata = report_data.get("metadata", {})

                        # 方法1: 通过prompt_file匹配
                        prompt_file = metadata.get("prompt_file", "")
                        if prompt_file:
                            prompt_file_base = extract_base_name(prompt_file)
                            if prompt_file_base == prompt_base_name:
                                filtered_reports.append(report_info)
                                continue

                        # 方法2: 通过testset_file匹配
                        testset_file = metadata.get("testset_file", "")
                        if testset_file:
                            testset_base = extract_base_name(testset_file)
                            if testset_base == prompt_base_name:
                                filtered_reports.append(report_info)
                                continue

                        # 方法3: 通过报告文件名匹配 (test_report_{base_name}_*.json)
                        report_filename = report_info["filename"]
                        if report_filename.startswith("test_report_"):
                            # 提取报告中的基础名称部分
                            # test_report_task_breakdown_testset_20251020_002647.json
                            # -> task_breakdown_testset -> task_breakdown
                            parts = report_filename[12:].split('_')  # 去掉 "test_report_"
                            if len(parts) >= 2:
                                # 尝试从文件名中提取基础名称
                                for i in range(len(parts), 0, -1):
                                    name_part = '_'.join(parts[:i])
                                    name_base = extract_base_name(name_part)
                                    if name_base == prompt_base_name:
                                        filtered_reports.append(report_info)
                                        break

                except Exception as e:
                    print(f"Error reading report {report_info['filename']}: {e}")

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"reports": filtered_reports}, ensure_ascii=False).encode('utf-8'))

    def do_POST(self):
        """处理POST请求"""
        if self.path.startswith('/api/prompt/'):
            self.save_prompt(self.path[12:])
        elif self.path.startswith('/api/testset/'):
            self.save_testset(self.path[13:])
        else:
            self.send_error(404, f"Endpoint not found: {self.path}")

    def save_prompt(self, filename):
        """保存prompt配置"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))

            # 验证必需字段
            required_fields = ["name", "description", "system_prompt", "model"]
            for field in required_fields:
                if field not in data:
                    self.send_error(400, f"Missing required field: {field}")
                    return

            # 保存文件
            prompt_path = Path(PROMPTS_DIR) / filename
            prompt_path.parent.mkdir(parents=True, exist_ok=True)

            with open(prompt_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"success": True, "message": "Prompt saved successfully"}).encode('utf-8'))

        except json.JSONDecodeError as e:
            self.send_error(400, f"Invalid JSON: {str(e)}")
        except Exception as e:
            self.send_error(500, f"Error saving prompt: {str(e)}")

    def save_testset(self, filename):
        """保存testset配置"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))

            # 验证必需字段
            if "tests" not in data:
                self.send_error(400, "Missing required field: tests")
                return

            # 保存文件
            testset_path = Path(TESTSETS_DIR) / filename
            testset_path.parent.mkdir(parents=True, exist_ok=True)

            with open(testset_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"success": True, "message": "Testset saved successfully"}).encode('utf-8'))

        except json.JSONDecodeError as e:
            self.send_error(400, f"Invalid JSON: {str(e)}")
        except Exception as e:
            self.send_error(500, f"Error saving testset: {str(e)}")

def run_server():
    """运行服务器"""
    with socketserver.TCPServer(("", PORT), CORSRequestHandler) as httpd:
        print(f"🚀 Report Server running at http://localhost:{PORT}")
        print(f"📊 Serving reports from: {os.path.abspath(REPORTS_DIR)}")
        print(f"🌐 Open http://localhost:{PORT}/report_viewer.html to view reports")
        print("\nPress Ctrl-C to stop the server")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n👋 Server stopped")

if __name__ == "__main__":
    run_server()