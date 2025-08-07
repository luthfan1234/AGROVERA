from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from typing import Optional, List
import random
import joblib
import pandas as pd
import numpy as np
from pathlib import Path

router = APIRouter()

# Load model panen dari file .pkl
MODEL_PATH = Path(__file__).resolve().parent.parent / "ml" / "model_panen_tomat_simple.pkl"

try:
    model_panen = joblib.load(MODEL_PATH)
    print(f"✅ Model berhasil dimuat dari: {MODEL_PATH}")
except Exception as e:
    print(f"⚠️ Gagal memuat model: {e}")
    model_panen = None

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
    prediksi_ai: float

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

def predict_with_ai_model(tanggal_tanam: datetime) -> float:
    """
    Prediksi menggunakan model AI berdasarkan tanggal tanam
    """
    if model_panen is None:
        print("⚠️ Model tidak tersedia, menggunakan prediksi fallback")
        return 1.0  # Default multiplier
    
    try:
        # Convert tanggal ke ordinal untuk model
        date_ordinal = pd.Timestamp(tanggal_tanam).toordinal()
        
        # Prediksi dengan model AI
        ai_prediction = model_panen.predict([[date_ordinal]])[0]
        
        # Normalisasi prediksi ke range yang masuk akal (0.5 - 1.5)
        # Asumsi model mengembalikan nilai yield relatif
        normalized_prediction = max(0.5, min(1.5, ai_prediction / 100.0))
        
        print(f"🤖 AI Model - Input ordinal: {date_ordinal}, Raw prediction: {ai_prediction}, Normalized: {normalized_prediction}")
        
        return normalized_prediction
        
    except Exception as e:
        print(f"❌ Error dalam prediksi AI: {e}")
        return 1.0  # Fallback ke prediksi normal

def simulate_weather_factor(planting_date: datetime, harvest_date: datetime) -> float:
    """
    Simulasi faktor cuaca berdasarkan musim dan periode tanam
    """
    try:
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
    except Exception as e:
        print(f"Error in weather simulation: {e}")
        return 1.0  # Default weather factor

def generate_ai_recommendations(
    variety: str, 
    soil_quality: str, 
    irrigation: str, 
    fertilizer: str,
    weather_factor: float,
    ai_prediction: float
) -> List[str]:
    """Generate AI-based recommendations enhanced with model insights"""
    recommendations = []
    
    try:
        # Rekomendasi berdasarkan prediksi AI
        if ai_prediction > 1.2:
            recommendations.append(f"🤖 AI merekomendasikan: Kondisi tanggal tanam sangat optimal! Prediksi hasil {((ai_prediction-1)*100):.1f}% di atas normal")
        elif ai_prediction < 0.8:
            recommendations.append(f"🤖 AI memperingatkan: Tanggal tanam kurang optimal. Prediksi hasil {((1-ai_prediction)*100):.1f}% di bawah normal")
        else:
            recommendations.append(f"🤖 AI menilai: Tanggal tanam dalam kondisi normal dengan prediksi stabil")
        
        # Rekomendasi berdasarkan tanah
        if soil_quality == "poor":
            recommendations.append("🌱 Tambahkan kompos 2-3 kg per tanaman untuk memperbaiki struktur tanah")
            recommendations.append("🧪 Lakukan pengapuran tanah 2 minggu sebelum tanam")
        elif soil_quality == "excellent":
            recommendations.append("✅ Pertahankan kualitas tanah premium dengan pemupukan organik rutin")
        
        # Rekomendasi berdasarkan irigasi
        if irrigation == "manual":
            recommendations.append("💧 Upgrade ke sistem drip irrigation untuk meningkatkan efisiensi 25%")
        elif irrigation == "greenhouse":
            recommendations.append("🏠 Manfaatkan kontrol lingkungan greenhouse untuk hasil maksimal")
        
        # Rekomendasi berdasarkan cuaca
        if weather_factor < 0.9:
            recommendations.append("☔ Pasang atap plastik untuk melindungi dari hujan berlebih")
            recommendations.append("🚰 Tingkatkan drainase untuk mencegah genangan air")
        elif weather_factor > 1.1:
            recommendations.append("☀️ Tambah mulsa untuk mempertahankan kelembapan tanah")
            recommendations.append("💧 Tingkatkan frekuensi penyiraman di musim kemarau")
        
        # Rekomendasi spesifik varietas
        if variety == "indeterminate":
            recommendations.append("🎋 Pasang ajir setinggi 2 meter untuk menopang pertumbuhan indeterminate")
        elif variety == "cherry":
            recommendations.append("🍅 Panen tomat cherry setiap 2-3 hari untuk kualitas optimal")
        elif variety == "beefsteak":
            recommendations.append("💪 Berikan nutrisi ekstra untuk mendukung ukuran buah beefsteak yang besar")
        
        # Rekomendasi pupuk
        if fertilizer == "chemical":
            recommendations.append("🌿 Kombinasikan dengan pupuk organik untuk kesehatan tanah jangka panjang")
        elif fertilizer == "organic":
            recommendations.append("🌱 Pupuk organik: pilihan terbaik untuk tanah sehat berkelanjutan")
        
        # AI-enhanced recommendations berdasarkan prediksi
        if ai_prediction > 1.1 and weather_factor > 1.0:
            recommendations.append("🚀 Kondisi optimal terdeteksi! Pertimbangkan untuk menanam lebih banyak tanaman")
        elif ai_prediction < 0.9 and weather_factor < 0.9:
            recommendations.append("⚠️ Kondisi challenging terdeteksi. Fokus pada perawatan intensif dan monitoring")
        
        # Pastikan minimal ada 4 rekomendasi
        if len(recommendations) < 4:
            recommendations.extend([
                "📊 Monitor tanaman secara rutin untuk deteksi dini masalah",
                "🔄 Lakukan rotasi tanaman untuk mencegah penumpukan penyakit",
                "📝 Dokumentasikan hasil untuk pembelajaran budidaya selanjutnya",
                "🌡️ Gunakan sensor monitoring untuk optimasi kondisi lingkungan"
            ])
        
        return recommendations[:7]  # Maksimal 7 rekomendasi
        
    except Exception as e:
        print(f"Error generating recommendations: {e}")
        return [
            "🤖 AI siap membantu: Monitor tanaman secara rutin",
            "💧 Pastikan penyiraman yang cukup dan teratur",
            "🌱 Berikan nutrisi sesuai kebutuhan tanaman",
            "📊 Gunakan teknologi untuk monitoring optimal"
        ]

@router.post("/prediksi-panen", response_model=HarvestPredictionResponse)
async def predict_harvest(request: HarvestPredictionRequest):
    """
    Prediksi hasil panen tomat menggunakan AI model machine learning
    """
    try:
        # Parse tanggal tanam
        planting_date = datetime.strptime(request.tanggal_tanam, "%Y-%m-%d")
        
        # Validasi tanggal tidak terlalu jauh di masa lalu (maksimal 2 tahun lalu)
        two_years_ago = datetime.now() - timedelta(days=730)
        if planting_date < two_years_ago:
            raise HTTPException(
                status_code=422, 
                detail="Tanggal tanam terlalu lama. Silakan pilih tanggal dalam 2 tahun terakhir."
            )
        
        # Validasi tanggal tidak terlalu jauh di masa depan (maksimal 1 tahun)
        one_year_future = datetime.now() + timedelta(days=365)
        if planting_date > one_year_future:
            raise HTTPException(
                status_code=422,
                detail="Tanggal tanam terlalu jauh di masa depan. Maksimal 1 tahun ke depan."
            )
        
        # Ambil data varietas
        if request.jenis_varietas not in VARIETY_DATA:
            raise HTTPException(
                status_code=422,
                detail=f"Jenis varietas '{request.jenis_varietas}' tidak dikenal. Pilihan: {list(VARIETY_DATA.keys())}"
            )
        
        variety_info = VARIETY_DATA[request.jenis_varietas]
        
        # Hitung tanggal panen
        harvest_date = planting_date + timedelta(days=variety_info["days_to_harvest"])
        
        # 🤖 PREDIKSI AI MODEL
        ai_prediction_factor = predict_with_ai_model(planting_date)
        
        # Simulasi faktor cuaca
        weather_factor = simulate_weather_factor(planting_date, harvest_date)
        
        # Hitung hasil dasar
        base_yield = variety_info["yield_per_plant"] * request.jumlah_tanaman
        
        # Ambil faktor modifikasi
        soil_factor = SOIL_FACTORS.get(request.kualitas_tanah, 1.0)
        irrigation_factor = IRRIGATION_FACTORS.get(request.sistem_irigasi, 1.0)
        fertilizer_factor = FERTILIZER_FACTORS.get(request.jenis_pupuk, 1.0)
        
        # 🤖 HITUNG TOTAL HASIL DENGAN AI PREDICTION
        total_yield = (base_yield * 
                      soil_factor * 
                      irrigation_factor * 
                      fertilizer_factor * 
                      weather_factor * 
                      ai_prediction_factor)  # Factor AI di sini
        
        # Hitung estimasi pendapatan
        estimated_revenue = total_yield * variety_info["price_per_kg"]
        
        # Generate rekomendasi AI yang ditingkatkan
        recommendations = generate_ai_recommendations(
            request.jenis_varietas,
            request.kualitas_tanah,
            request.sistem_irigasi,
            request.jenis_pupuk,
            weather_factor,
            ai_prediction_factor
        )
        
        # Buat response dengan data AI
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
                faktor_cuaca=weather_factor,
                prediksi_ai=round(ai_prediction_factor, 3)  # Tambah prediksi AI
            )
        )
        
        print(f"🎯 Prediksi selesai - Total: {total_yield:.2f} kg, AI Factor: {ai_prediction_factor:.3f}")
        
        return response
        
    except ValueError as e:
        print(f"ValueError in predict_harvest: {e}")
        raise HTTPException(
            status_code=422,
            detail=f"Format tanggal tidak valid. Gunakan format YYYY-MM-DD. Error: {str(e)}"
        )
    except HTTPException:
        # Re-raise HTTPException as is
        raise
    except Exception as e:
        print(f"Unexpected error in predict_harvest: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Terjadi kesalahan dalam prediksi AI: {str(e)}"
        )

# Health check endpoint dengan info model
@router.get("/prediksi-panen/health")
async def health_check():
    """Health check for harvest prediction service with AI model status"""
    model_status = "loaded" if model_panen is not None else "not_loaded"
    model_info = f"Model: {'✅ Aktif' if model_panen else '❌ Tidak Tersedia'}"
    
    return {
        "status": "healthy",
        "service": "harvest_prediction_ai",
        "model_status": model_status,
        "model_info": model_info,
        "model_path": str(MODEL_PATH),
        "available_varieties": list(VARIETY_DATA.keys()),
        "ai_features": ["date_based_prediction", "enhanced_recommendations", "weather_simulation"],
        "timestamp": datetime.now().isoformat()
    }

# Endpoint untuk test model secara langsung
@router.post("/test-ai-model")
async def test_ai_model(tanggal: str = "2024-01-15"):
    """
    Test endpoint untuk AI model prediksi panen
    """
    if model_panen is None:
        raise HTTPException(status_code=503, detail="Model AI tidak tersedia")
    
    try:
        test_date = datetime.strptime(tanggal, "%Y-%m-%d")
        ai_prediction = predict_with_ai_model(test_date)
        
        return {
            "tanggal_test": tanggal,
            "ai_prediction_factor": ai_prediction,
            "interpretation": "Lebih tinggi dari 1.0 = kondisi baik, di bawah 1.0 = perlu perhatian",
            "model_status": "working",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error testing AI model: {str(e)}"
        )
