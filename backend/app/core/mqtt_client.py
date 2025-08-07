import random
import time

# Dummy data storage
latest_sensor_data = {
    "temperature": 25.0,
    "humidity": 60.0,
    "soil_moisture": 40.0
}

sensor_history = []

# Fungsi untuk update dummy data setiap dipanggil
def update_dummy_data():
    global latest_sensor_data, sensor_history
    
    latest_sensor_data["temperature"] = round(random.uniform(24, 30), 2)
    latest_sensor_data["humidity"] = round(random.uniform(55, 70), 2)
    latest_sensor_data["soil_moisture"] = round(random.uniform(35, 50), 2)
    
    sensor_history.append({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data": latest_sensor_data.copy()
    })
    
    if len(sensor_history) > 50:
        sensor_history.pop(0)

def get_latest_sensor_data():
    update_dummy_data()
    return latest_sensor_data

def get_sensor_history():
    return sensor_history
