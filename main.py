# main.py

import uvicorn
from api.server import app

if __name__ == "__main__":
    print("🚀 Digital Twin Agent starting...")
    print("📡 API: http://localhost:8000")
    print("📖 Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)