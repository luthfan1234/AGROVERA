from fastapi import APIRouter, HTTPException, Depends
import re
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.chatbot import ChatHistory

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

# Sistem respons lokal untuk chatbot
def generate_local_response(message: str) -> str:
    """Generate respons lokal berdasarkan kata kunci"""
    message_lower = message.lower()
    
    # Respons untuk pertanyaan tentang penyakit tanaman
    if any(word in message_lower for word in ['layu', 'kuning', 'bercak', 'jamur', 'busuk']):
        return ("Berdasarkan gejala yang Anda sebutkan, kemungkinan tanaman mengalami masalah penyakit. "
                "Silakan periksa kondisi drainase, kelembapan, dan pastikan sirkulasi udara baik. "
                "Untuk penanganan lebih lanjut, konsultasikan dengan ahli pertanian setempat.")
    
    # Respons untuk sensor dan monitoring
    elif any(word in message_lower for word in ['sensor', 'suhu', 'kelembapan', 'ph', 'monitoring']):
        return ("Sistem monitoring sensor membantu memantau kondisi lingkungan tanaman. "
                "Pastikan nilai suhu, kelembapan, dan pH sesuai dengan kebutuhan tanaman Anda. "
                "Data sensor dapat diakses melalui dashboard untuk analisis lebih detail.")
    
    # Respons untuk prediksi panen
    elif any(word in message_lower for word in ['panen', 'harvest', 'prediksi']):
        return ("Prediksi waktu panen dapat membantu perencanaan yang lebih baik. "
                "Sistem akan menganalisis data pertumbuhan dan kondisi lingkungan untuk memberikan estimasi. "
                "Silakan gunakan fitur prediksi panen di dashboard.")
    
    # Respons untuk pupuk dan nutrisi
    elif any(word in message_lower for word in ['pupuk', 'nutrisi', 'vitamin', 'makanan']):
        return ("Pemberian nutrisi yang tepat sangat penting untuk pertumbuhan tanaman. "
                "Sesuaikan jenis dan dosis pupuk dengan tahap pertumbuhan tanaman. "
                "Konsultasikan kebutuhan nutrisi spesifik tanaman Anda dengan ahli.")
    
    # Respons untuk irigasi dan air
    elif any(word in message_lower for word in ['air', 'irigasi', 'siram', 'kekeringan']):
        return ("Manajemen air yang baik crucial untuk kesehatan tanaman. "
                "Pastikan tanaman mendapat air cukup namun tidak berlebihan. "
                "Gunakan sensor kelembapan tanah untuk monitoring yang optimal.")
    
    # Respons umum
    else:
        return ("Terima kasih atas pertanyaan Anda. Sebagai AgroBot, saya siap membantu dengan: "
                "monitoring sensor, prediksi panen, diagnosis penyakit tanaman, dan tips pertanian. "
                "Silakan ajukan pertanyaan spesifik untuk mendapat bantuan yang lebih tepat.")

@router.post("/chat")
def chat_with_llama(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        # Simpan pesan user
        user_chat = ChatHistory(role="user", message=request.message)
        db.add(user_chat)
        db.commit()
        db.refresh(user_chat)

        # Generate respons lokal
        bot_message = generate_local_response(request.message)

        # Simpan respon bot
        bot_chat = ChatHistory(role="bot", message=bot_message)
        db.add(bot_chat)
        db.commit()
        db.refresh(bot_chat)

        return {"response": bot_message}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/history")
def get_chat_history(db: Session = Depends(get_db)):
    """Ambil 20 chat terakhir"""
    chats = db.query(ChatHistory).order_by(ChatHistory.timestamp.desc()).limit(20).all()
    return [
        {
            "id": chat.id,
            "role": chat.role,
            "message": chat.message,
            "timestamp": chat.timestamp
        }
        for chat in reversed(chats)
    ]

@router.delete("/chat/clear")
def clear_chat_history(db: Session = Depends(get_db)):
    """Hapus semua riwayat chat"""
    try:
        db.query(ChatHistory).delete()
        db.commit()
        return {"status": "success", "message": "Riwayat chat berhasil dihapus"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
