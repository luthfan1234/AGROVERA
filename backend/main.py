from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import traceback

# Import routers
from app.api.auth import router as auth_router
from app.api.sensor import router as sensor_router
from app.api.panen import router as harvest_router

app = FastAPI(
    title="AgroVera API",
    description="Smart Agriculture Platform with AI & IoT",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"Global exception: {exc}")
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"Internal server error: {str(exc)}",
            "path": str(request.url.path)
        }
    )

# Include routers
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(sensor_router, prefix="/api", tags=["Sensors"])
app.include_router(harvest_router, tags=["Harvest Prediction"])

@app.get("/")
async def root():
    return {"message": "AgroVera API is running! 🌱"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "AgroVera API is running",
        "services": {
            "auth": "available",
            "sensors": "available", 
            "harvest_prediction": "available"
        }
    }

@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
