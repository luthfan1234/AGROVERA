from fastapi import APIRouter
from app.core.mqtt_client import get_latest_sensor_data, get_sensor_history

router = APIRouter()

@router.get("/sensor/latest")
def read_latest_sensor():
    """
    Ambil data sensor terbaru (dummy jika belum terhubung alat)
    """
    return {
        "status": "success",
        "data": get_latest_sensor_data()
    }

@router.get("/sensor/history")
def read_sensor_history():
    """
    Ambil riwayat data sensor (dummy jika belum terhubung alat)
    """
    return {
        "status": "success",
        "data": get_sensor_history()
    }
