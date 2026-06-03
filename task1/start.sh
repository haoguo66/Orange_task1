#!/bin/bash
echo "=== 设备巡检与异常工单系统 ==="
echo ""
echo "启动后端..."
cd backend
pip install -r requirements.txt -q
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo "后端已启动 (PID: $BACKEND_PID) - http://localhost:8000"

echo ""
echo "启动前端..."
cd ../frontend
npm install -s
npm run dev &
FRONTEND_PID=$!
echo "前端已启动 (PID: $FRONTEND_PID) - http://localhost:5173"

echo ""
echo "==========================="
echo "默认账号:"
echo "  管理员: admin / admin123"
echo "  巡检员: inspector1 / 123456"
echo "  巡检员: inspector2 / 123456"
echo "==========================="
echo ""
echo "按 Ctrl+C 停止所有服务"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
