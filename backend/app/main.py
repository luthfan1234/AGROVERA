from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from app.core.database import Base, engine
from app.api import auth, predict, sensor
from app.api import chatbot  # import router
from app.api import panen
from app.api import barcode

# 🔹 Import model agar tabel dibuat otomatis
from app.models.chatbot import ChatHistory  # <-- Tambahan untuk create table

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global MQTT client reference
mqtt_client_instance = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global mqtt_client_instance
    
    # Startup
    logger.info("🚀 Starting Agrovera API...")
    
    # 🔹 Initialize database (create tables if not exists)
    try:
        Base.metadata.create_all(bind=engine)  # <-- Tambahan create table
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    # Initialize MQTT client
    logger.info("🔌 Initializing MQTT client...")
    try:
        from app.core.mqtt_client import start_mqtt_client
        mqtt_client_instance = start_mqtt_client()
        
        if mqtt_client_instance:
            logger.info("✅ MQTT client initialized successfully")
        else:
            logger.warning("⚠️ MQTT client initialization failed")
            
    except Exception as e:
        logger.error(f"❌ MQTT client initialization failed: {e}")
        logger.info("🔄 API will continue without MQTT functionality")
    
    logger.info("✅ Application startup completed")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Agrovera API...")
    
    try:
        from app.core.mqtt_client import stop_mqtt_client
        stop_mqtt_client()
        logger.info("✅ MQTT client stopped")
    except Exception as e:
        logger.error(f"❌ Error stopping MQTT client: {e}")
    
    logger.info("✅ Application shutdown completed")

# Create FastAPI app
app = FastAPI(
    title="Agrovera Plant Classification & IoT API",
    description="API for plant disease classification and IoT sensor monitoring",
    version="2.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ⚠️ Ganti dengan domain frontend di production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(predict.router, prefix="/predict", tags=["Plant Disease Prediction"])
app.include_router(sensor.router, prefix="/api", tags=["IoT Sensor Data"])
app.include_router(chatbot.router, prefix="/api", tags=["Chatbot"])
app.include_router(panen.router, tags=["Prediksi Panen"])
app.include_router(barcode.router, prefix="/auth", tags=["Barcode Authentication"])


@app.get("/")
async def root():
    """Root endpoint for API information"""
    return {
        "message": "Agrovera API is running",
        "version": "2.0.0",
        "features": [
            "Plant Disease Classification",
            "Real-time IoT Sensor Monitoring", 
            "MQTT Integration",
            "User Authentication"
        ],
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    from app.core.mqtt_client import get_connection_status
    
    mqtt_status = get_connection_status()
    
    return {
        "status": "healthy",
        "api": "online",
        "database": "connected",
        "mqtt": {
            "connected": mqtt_status.get("connected", False),
            "broker": mqtt_status.get("broker", "unknown")
        }
    }

