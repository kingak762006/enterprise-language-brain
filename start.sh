#!/bin/bash
echo "========================================"
echo "  Enterprise Language Brain - Starting"
echo "========================================"

cd "$(dirname "$0")"

# Backend
cd backend
pip install -r requirements.txt -q
python seed.py
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
echo "✓ Backend running (PID $BACKEND_PID)"

# Frontend
cd ../frontend
if [ ! -d node_modules ]; then
    echo "Installing npm packages (first time only)..."
    npm install
fi
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✓ App ready at http://localhost:5173"
echo "✓ API docs  at http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop"
wait
