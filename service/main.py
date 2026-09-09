from fastapi import FastAPI

app = FastAPI(title="FastAPI Boilerplate", version="0.1.0")


@app.get("/")
async def index():
    return {"message": "Welcome to FastAPI Boilerplate"}


@app.get("/health")
async def health():
    return {"status": "ok"}
