from fastapi import FastAPI

from api import router

app = FastAPI(
    title="Adaptive PQC Federated Learning API",
    description="Backend API for resource-aware post-quantum cryptographic selection in federated learning",
    version="1.0.0"
)

app.include_router(router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
       "backend_app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )