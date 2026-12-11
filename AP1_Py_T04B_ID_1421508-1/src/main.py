"""Точка входа приложения: ``python3 main.py``."""

import os
from app import create_app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() in {"1", "true", "yes"}
    print(f"API запущен: http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=debug)
