import uvicorn
import os
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv()
    port = int(os.getenv("API_PORT", 8000))
    host = os.getenv("API_HOST", "127.0.0.1")

    uvicorn.run(
        "src.api:app",
        host=host,
        port=port,
        reload=True  # Автоматическая перезагрузка при изменении кода
    )