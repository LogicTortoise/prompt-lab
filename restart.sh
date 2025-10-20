#!/bin/bash

# Report Server 重启脚本

echo "🔄 正在重启 Report Server..."

# 查找并停止运行中的 report_server.py 进程
PID=$(ps aux | grep '[p]ython3 report_server.py' | awk '{print $2}')

if [ -n "$PID" ]; then
    echo "📛 发现运行中的服务 (PID: $PID)，正在停止..."
    kill $PID
    sleep 1

    # 检查进程是否仍在运行
    if ps -p $PID > /dev/null 2>&1; then
        echo "⚠️  进程未响应，强制停止..."
        kill -9 $PID
        sleep 1
    fi
    echo "✅ 服务已停止"
else
    echo "ℹ️  没有发现运行中的服务"
fi

# 启动新的服务
echo "🚀 正在启动新的服务..."
nohup python3 report_server.py > server.log 2>&1 &
NEW_PID=$!

sleep 1

# 检查服务是否成功启动
if ps -p $NEW_PID > /dev/null 2>&1; then
    echo "✅ Report Server 已成功启动 (PID: $NEW_PID)"
    echo "🌐 访问地址: http://localhost:8888/report_viewer.html"
    echo "📝 日志文件: server.log"
else
    echo "❌ 服务启动失败，请检查 server.log 查看错误信息"
    exit 1
fi
