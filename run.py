import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn
import socket
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_local_ip():
    """Получить локальный IP адрес для доступа из сети"""
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        return local_ip
    except:
        return "127.0.0.1"


if __name__ == "__main__":
    debug = os.getenv("DEBUG", "True").lower() == "true"
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))

    print("=" * 60)
    print(f"🚀 Запуск {os.getenv('APP_NAME', 'App Daily Loop')}")
    print("=" * 60)
    print(f"📍 Локальный доступ:    http://127.0.0.1:{port}")
    print(f"📍 Доступ из сети:      http://{get_local_ip()}:{port}")
    print(f"📚 API документация:   http://127.0.0.1:{port}/api/docs")
    print(f"🐍 Режим отладки:      {'Включен' if debug else 'Выключен'}")
    print("=" * 60)
    print("Нажмите CTRL+C для остановки")
    print("=" * 60)

    uvicorn.run(
        "backend.main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="debug" if debug else "info"
    )