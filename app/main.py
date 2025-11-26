from fastapi import FastAPI
from app.config import settings
from app.websocket import router as ws_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json"
)

# Include WebSocket router
# References:
# - APIRouter: https://fastapi.tiangolo.com/tutorial/bigger-applications/#apirouter
# - include_router: https://fastapi.tiangolo.com/tutorial/bigger-applications/#include-an-apirouter
app.include_router(ws_router, tags=["websocket"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
