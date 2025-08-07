from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from typing import Optional, List
import random

router = APIRouter()

class HarvestPredictionRequest(BaseModel):
    tanggal_tanam: str = Field(..., description="Tanggal tanam dalam format YYYY-MM-DD")
    jumlah_tanaman: int = Field(..., gt=0, le=10000, description="Jumlah tanaman")
    jenis_varietas: str = Field(..., description="Jenis varietas tomat")
    kualitas_tanah: str = Field(..., description="Kualitas tanah")
    sistem_irigasi: str = Field(..., description="Sistem irigasi")
    jenis_pupuk: str = Field(..., description="Jenis pupuk")

class HarvestBreakdown(BaseModel):
    hasil_dasar: float
    faktor_tanah: float
    faktor_irigasi: float
    faktor_pupuk: float
    faktor_cuaca: float

class HarvestPredictionResponse(BaseModel):
    total_hasil_panen: float
    tanggal_panen_prediksi: str
    hari_hingga_panen: int
    hasil_per_tanaman: float
    estimasi_pendapatan: Optional[float] = None
    rekomendasi: List[str]
    breakdown: HarvestBreakdown

# Data referensi varietas
VARIETY_DATA = {
    "determinate": {"yield_per_plant": 3.5, "days_to_harvest": 75, "price_per_kg": 8000},
    "indeterminate": {"yield_per_plant": 5.2, "days_to_harvest": 90, "price_per_kg": 9000},
    "cherry": {"yield_per_plant": 2.8, "days_to_harvest": 65, "price_per_kg": 12000},
    "beefsteak": {"yield_per_plant": 4.0, "days_to_harvest": 85, "price_per_kg": 15000}
}

# Faktor modifikasi
SOIL_FACTORS = {
    "poor": 0.7,
    "fair": 0.85,
    "good": 1.0,
    "excellent": 1.2
}

IRRIGATION_FACTORS = {
    "manual": 0.8,
    "sprinkler": 0.9,
    "drip": 1.0,
    "greenhouse": 1.15
}

FERTILIZER_FACTORS = {
    "organic": 1.1,
    "chemical": 0.95,
    "mixed": 1.05
}

def simulate_weather_factor(planting_date: datetime, harvest_date: datetime) -> float:
    """
    Simulasi faktor cuaca berdasarkan musim dan periode tanam
    Dalam implementasi nyata, ini akan menggunakan API cuaca real-time
    """
    # Simulasi berdasarkan bulan tanam
    planting_month = planting_date.month
    
    # Musim hujan (Nov-Mar) = faktor rendah
    # Musim kemarau (Apr-Oct) = faktor tinggi
    if planting_month in [11, 12, 1, 2, 3]:
        base_weather = 0.85  # Musim hujan
    else:
        base_weather = 1.1   # Musim kemarau
    
    # Tambah variabilitas random untuk simulasi kondisi cuaca
    weather_variation = random.uniform(-0.1, 0.1)
    return round(base_weather + weather_variation, 2)

def generate_recommendations(
    variety: str, 
    soil_quality: str, 
    irrigation: str, 
    fertilizer: str,
    weather_factor: float
) -> List[str]:
    """Generate AI-based recommendations"""
    recommendations = []
    
    # Rekomendasi berdasarkan tanah
    if soil_quality == "poor":
        recommendations.append("Tambahkan kompos 2-3 kg per tanaman untuk memperbaiki struktur tanah")
        recommendations.append("Lakukan pengapuran tanah 2 minggu sebelum tanam")
    
    # Rekomendasi berdasarkan irigasi
    if irrigation == "manual":
        recommendations.append("Pertimbangkan upgrade ke sistem drip irrigation untuk efisiensi 25% lebih baik")
    
    # Rekomendasi berdasarkan cuaca
    if weather_factor < 0.9:
        recommendations.append("Pasang atap plastik untuk melindungi dari hujan berlebih")
        recommendations.append("Tingkatkan drainase untuk mencegah genangan air")
    elif weather_factor > 1.1:
        recommendations.append("Tambah mulsa untuk mempertahankan kelembapan tanah")
        recommendations.append("Tingkatkan frekuensi penyiraman di musim kemarau")
    
    # Rekomendasi umum berdasarkan varietas
    if variety == "indeterminate":
        recommendations.append("Pasang ajir setinggi 2 meter untuk menopang pertumbuhan")
    elif variety == "cherry":
        recommendations.append("Panen dilakukan 2-3 hari sekali untuk kualitas optimal")
    
    # Rekomendasi pupuk
    if fertilizer == "chemical":
        recommendations.append("Kombinasikan dengan pupuk organik untuk kesehatan tanah jangka panjang")
    
    return recommendations

@router.post("/prediksi-panen", response_model=HarvestPredictionResponse)
async def predict_harvest(request: HarvestPredictionRequest):
    """
    Prediksi hasil panen tomat menggunakan machine learning simulation
    """
    try:
        # Parse tanggal tanam
        planting_date = datetime.strptime(request.tanggal_tanam, "%Y-%m-%d")
        
        # Validasi tanggal tidak di masa lalu
        if planting_date < datetime.now():
            raise HTTPException(
                status_code=422, 
                detail="Tanggal tanam tidak boleh di masa lalu"
            )
        
        # Ambil data varietas
        if request.jenis_varietas not in VARIETY_DATA:
            raise HTTPException(
                status_code=422,
                detail=f"Jenis varietas '{request.jenis_varietas}' tidak dikenal"
            )
        
        variety_info = VARIETY_DATA[request.jenis_varietas]
        
        # Hitung tanggal panen
        harvest_date = planting_date + timedelta(days=variety_info["days_to_harvest"])
        
        # Simulasi faktor cuaca AI
        weather_factor = simulate_weather_factor(planting_date, harvest_date)
        
        # Hitung hasil dasar
        base_yield = variety_info["yield_per_plant"] * request.jumlah_tanaman
        
        # Ambil faktor modifikasi
        soil_factor = SOIL_FACTORS.get(request.kualitas_tanah, 1.0)
        irrigation_factor = IRRIGATION_FACTORS.get(request.sistem_irigasi, 1.0)
        fertilizer_factor = FERTILIZER_FACTORS.get(request.jenis_pupuk, 1.0)
        
        # Hitung total hasil dengan semua faktor
        total_yield = base_yield * soil_factor * irrigation_factor * fertilizer_factor * weather_factor
        
        # Hitung estimasi pendapatan
        estimated_revenue = total_yield * variety_info["price_per_kg"]
        
        # Generate rekomendasi AI
        recommendations = generate_recommendations(
            request.jenis_varietas,
            request.kualitas_tanah,
            request.sistem_irigasi,
            request.jenis_pupuk,
            weather_factor
        )
        
        # Buat response
        response = HarvestPredictionResponse(
            total_hasil_panen=round(total_yield, 2),
            tanggal_panen_prediksi=harvest_date.strftime("%d/%m/%Y"),
            hari_hingga_panen=variety_info["days_to_harvest"],
            hasil_per_tanaman=round(total_yield / request.jumlah_tanaman, 2),
            estimasi_pendapatan=round(estimated_revenue),
            rekomendasi=recommendations,
            breakdown=HarvestBreakdown(
                hasil_dasar=round(base_yield, 2),
                faktor_tanah=soil_factor,
                faktor_irigasi=irrigation_factor,
                faktor_pupuk=fertilizer_factor,
                faktor_cuaca=weather_factor
            )
        )
        
        return response
        
    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail=f"Format tanggal tidak valid. Gunakan format YYYY-MM-DD. Error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Terjadi kesalahan dalam prediksi: {str(e)}"
        )
