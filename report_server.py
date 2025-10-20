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