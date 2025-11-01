#!/usr/bin/env python3
"""
Скрипт для быстрого запуска BizScore Pro ML сервиса
"""

import uvicorn
import sys
import os
import argparse
from pathlib import Path

# Добавляем src в путь
sys.path.append(str(Path(__file__).parent.parent / 'src'))

def main():
    parser = argparse.ArgumentParser(description='BizScore Pro ML Service')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind')
    parser.add_argument('--port', type=int, default=8000, help='Port to bind')
    parser.add_argument('--reload', action='store_true', help='Enable auto-reload')
    parser.add_argument('--workers', type=int, default=1, help='Number of workers')
    
    args = parser.parse_args()
    
    print("🚀 Starting BizScore Pro ML Service...")
    print(f"📡 Host: {args.host}")
    print(f"🔌 Port: {args.port}")
    print(f"🔄 Reload: {args.reload}")
    print(f"👥 Workers: {args.workers}")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("-" * 50)
    
    uvicorn.run(
        "src.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers if not args.reload else 1,
        log_level="info"
    )

if __name__ == "__main__":
    main()