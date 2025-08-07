# 🌱 AGROVERA - Smart Agriculture System

AgroVera adalah sistem pertanian pintar yang mengintegrasikan teknologi IoT, machine learning, dan analisis real-time untuk monitoring dan manajemen pertanian tomat yang efisien.

## 📋 Daftar Isi

- [🔧 Prerequisites](#-prerequisites)
- [📦 Frontend Dependencies](#-frontend-dependencies)
- [🐍 Backend Dependencies](#-backend-dependencies)
- [⚙️ Installation](#️-installation)
- [🚀 Cara Menjalankan](#-cara-menjalankan)
- [🔗 API Endpoints](#-api-endpoints)
- [📱 Fitur Utama](#-fitur-utama)
- [🏗️ Struktur Project](#️-struktur-project)

## 🔧 Prerequisites

Pastikan sudah terinstall:

- **Node.js** (v18 atau lebih baru)
- **Python** (v3.8 atau lebih baru)
- **npm** atau **yarn**
- **pip** (Python package manager)
- **MySQL** (untuk database)

## 📦 Frontend Dependencies

### Dependencies Utama
```json
{
  "next": "15.4.5",              // Next.js framework
  "react": "19.1.0",             // React library
  "react-dom": "19.1.0",         // React DOM
  "typescript": "^5",            // TypeScript support
  "tailwindcss": "^4.1.11"      // CSS framework
}
```

### QR Code & Barcode Libraries
```json
{
  "html5-qrcode": "^2.3.8",     // QR code scanning
  "qrcode": "^1.5.4",           // QR code generation
  "@types/qrcode": "^1.5.5"     // TypeScript types for qrcode
}
```

### UI & Icons
```json
{
  "lucide-react": "^0.536.0"    // Icon library
}
```

### Additional Libraries
```json
{
  "react-webcam": "^7.2.0",     // Camera access
  "swr": "^2.3.4",              // Data fetching
  "postcss": "^8.5.6"           // CSS processing
}
```

### Development Dependencies
```json
{
  "@types/node": "^20",
  "@types/react": "^19",
  "@types/react-dom": "^19",
  "eslint": "^9",
  "eslint-config-next": "15.4.5",
  "@eslint/eslintrc": "^3",
  "@tailwindcss/postcss": "^4.1.11"
}
```

## 🐍 Backend Dependencies

### Web Framework & Server
```txt
fastapi                        # Modern Python web framework
uvicorn[standard]             # ASGI server
pydantic[email]              # Data validation
python-multipart             # File upload support
```

### Database
```txt
SQLAlchemy                   # ORM (Object Relational Mapping)
pymysql                      # MySQL database connector
python-dotenv                # Environment variables
```

### Authentication & Security
```txt
python-jose[cryptography]    # JWT token handling
passlib[bcrypt]             # Password hashing
```

### Machine Learning & Image Processing
```txt
tensorflow                   # Deep learning framework
numpy                       # Numerical computing
opencv-python               # Computer vision
Pillow                      # Image processing
```

### Additional Backend Libraries (if needed)
```txt
requests                    # HTTP requests
pydantic-settings          # Settings management
python-dateutil            # Date utilities
```

## ⚙️ Installation

### 1. Clone Repository
```bash
git clone https://github.com/luthfan1234/AGROVERA.git
cd AGROVERA
```

### 2. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install
# atau
yarn install

# Install specific packages jika ada yang missing
npm install html5-qrcode qrcode lucide-react react-webcam swr
npm install -D @types/qrcode
```

### 3. Backend Setup
```bash
cd backend

# Buat virtual environment (recommended)
python -m venv venv

# Aktivasi virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install additional packages jika diperlukan
pip install fastapi uvicorn sqlalchemy pymysql python-dotenv
pip install python-jose[cryptography] passlib[bcrypt]
pip install tensorflow numpy opencv-python pillow
```

### 4. Environment Setup

#### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=AgroVera
```

#### Backend (.env)
```env
DATABASE_URL=mysql+pymysql://username:password@localhost/agrovera_db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Database Setup
```sql
-- Buat database MySQL
CREATE DATABASE agrovera_db;
```

## 🚀 Cara Menjalankan

### 1. Jalankan Backend
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Jalankan Frontend
```bash
cd frontend
npm run dev
# atau
yarn dev
```

### 3. Akses Aplikasi
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔗 API Endpoints

### Authentication
```
POST /auth/login          # User login
POST /auth/register       # User registration
GET  /auth/me             # Get current user
GET  /auth/users          # Get all users
POST /auth/generate-barcode/{user_id}  # Generate QR code
POST /auth/login-barcode  # Login with barcode
```

### Plant Disease Prediction
```
POST /predict/disease     # Upload image for disease prediction
GET  /predict/history     # Get prediction history
```

### Sensor Data (if implemented)
```
GET  /sensor/data        # Get sensor readings
POST /sensor/data        # Add sensor data
```

## 📱 Fitur Utama

### 🔐 Authentication System
- Login/Register dengan email & password
- QR Code generation untuk setiap user
- Barcode login menggunakan kamera
- JWT token authentication

### 📊 Dashboard
- Real-time sensor monitoring (NPK, temperature, humidity, pH)
- Quick stats dan analytics
- Recent activities tracking
- User welcome dengan nama dinamis

### 🔍 Plant Disease Classification
- Upload gambar tanaman
- AI-powered disease detection
- Hasil prediksi dengan confidence score
- History tracking

### ⚙️ Settings Panel
- User profile management
- QR code generator
- Security settings
- System preferences

### 📱 Mobile-Responsive
- Fully responsive design
- Touch-friendly interface
- Mobile camera integration

## 🏗️ Struktur Project

```
AGROVERA/
├── frontend/                 # Next.js application
│   ├── app/
│   │   ├── components/      # Reusable components
│   │   ├── dashboard/       # Dashboard page
│   │   ├── login/           # Login page
│   │   ├── barcode-login/   # Barcode login
│   │   ├── barcode-generator/ # QR code generator
│   │   ├── settings/        # Settings page
│   │   └── globals.css      # Global styles
│   ├── public/             # Static assets
│   └── package.json        # Frontend dependencies
│
├── backend/                # FastAPI application
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configurations
│   │   ├── ml/             # Machine learning models
│   │   ├── models/         # Database models
│   │   └── main.py         # Main application
│   └── requirements.txt    # Backend dependencies
│
└── README.md              # This file
```

## 🛠️ Troubleshooting

### Common Issues

#### 1. Camera tidak bisa diakses
```bash
# Pastikan permission browser untuk camera
# Gunakan HTTPS atau localhost
# Install html5-qrcode terbaru:
npm install html5-qrcode@latest
```

#### 2. Backend connection error
```bash
# Pastikan backend running di port 8000
# Check CORS settings di backend
# Verify API URL di frontend .env
```

#### 3. Database connection error
```bash
# Pastikan MySQL running
# Check database credentials di .env
# Buat database jika belum ada
```

#### 4. TensorFlow installation issues
```bash
# Untuk CPU only:
pip install tensorflow-cpu

# Untuk GPU (jika ada CUDA):
pip install tensorflow-gpu
```

## 🤝 Contributing

1. Fork repository
2. Buat feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push ke branch (`git push origin feature/AmazingFeature`)
5. Buat Pull Request

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

## 👥 Team

- **Developer**: [Your Name]
- **Institution**: Universitas Sebelas Maret
- **Project**: AGROVERA Smart Agriculture System

---

**🌱 Happy Farming with AgroVera! 🌱**
