from fastapi import APIRouter, UploadFile, File, HTTPException
from app.ml.predict import predict_image

router = APIRouter()

@router.post("/")
async def predict_plant(file: UploadFile = File(...)):
    # Validasi format file
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File harus berupa gambar")

    # Baca file gambar
    image_bytes = await file.read()

    try:
        result = predict_image(image_bytes)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {e}")
