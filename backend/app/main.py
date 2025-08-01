from fastapi import FastAPI
from app.core.database import Base, engine
from app.api import auth, predict
from app.core.mqtt_client import start_mqtt, latest_npk_data
from fastapi.middleware.cors import CORSMiddleware

# Buat tabel database
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Plant Classification API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # atau ganti http://localhost:3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Jalankan MQTT saat startup
@app.on_event("startup")
async def startup_event():
    start_mqtt()

# Router yang ada
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(predict.router, prefix="/predict", tags=["Prediction"])

# Endpoint root
@app.get("/")
def root():
    return {"message": "API is running"}

# Endpoint ambil data NPK terbaru
@app.get("/npk")
def get_npk_data():
    if latest_npk_data:
        return {"status": "success", "data": latest_npk_data}
    return {"status": "error", "message": "No NPK data received yet"}
