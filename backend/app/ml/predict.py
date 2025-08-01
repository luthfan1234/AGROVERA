import cv2
import numpy as np
import os
from .model_loader import TFLiteModel

MODEL_PATH = os.path.join(os.path.dirname(__file__), "mobilenetv3_tomat.tflite")
LABEL_PATH = os.path.join(os.path.dirname(__file__), "labels.txt")

# Load model sekali saja
model = TFLiteModel(MODEL_PATH, LABEL_PATH)

def preprocess_image(image_bytes):
    # Baca gambar dari bytes
    image_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    # Resize ke 224x224
    image_resized = cv2.resize(image, (224, 224))
    image_normalized = image_resized / 255.0

    return image_normalized

def predict_image(image_bytes):
    processed_image = preprocess_image(image_bytes)
    label, confidence = model.predict(processed_image)

    return {
        "prediction": label,
        "confidence": round(confidence, 4)
    }
