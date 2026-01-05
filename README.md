# Medical Record Platform

A comprehensive platform for managing and analyzing blood test reports with trend analysis, visualizations, and intelligent recommendations.

## Features

- 📤 **Upload Blood Reports**: Support for PDF and image uploads
- 📊 **Trend Analysis**: Track changes in test values over time
- 📈 **Visualizations**: Interactive graphs showing patterns and trends
- 💡 **Smart Recommendations**: AI-powered suggestions for next blood tests
- 🔐 **User Management**: Support for individual users and labs
- 📱 **Modern UI**: Beautiful, responsive interface

## Tech Stack

### Backend
- FastAPI (Python) - Modern, fast web framework
- SQLAlchemy - ORM for database management
- SQLite - Database (can be upgraded to PostgreSQL)
- pdfplumber - PDF parsing
- PIL/Pillow - Image processing
- pytesseract (optional) - OCR for image text extraction
- pandas - Data analysis
- numpy - Numerical computations

### Frontend
- React with TypeScript
- Chart.js (react-chartjs-2) - Data visualization
- Axios - API communication
- Tailwind CSS - Styling
- React Router - Navigation
- Vite - Build tool

## Project Structure

```
MedicalRecord/
├── backend/
│   ├── app/
│   │   ├── models.py          # Database models
│   │   ├── schemas.py         # Pydantic schemas
│   │   ├── main.py            # FastAPI application
│   │   ├── database.py        # Database configuration
│   │   ├── services/
│   │   │   ├── upload.py      # File upload handling
│   │   │   ├── parser.py      # Report parsing
│   │   │   ├── analytics.py   # Trend analysis
│   │   │   └── recommendations.py  # Test recommendations
│   │   └── routes/
│   │       ├── auth.py        # Authentication
│   │       ├── reports.py     # Report endpoints
│   │       └── analytics.py   # Analytics endpoints
│   ├── uploads/               # Uploaded files storage
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   └── App.tsx
│   └── package.json
└── README.md

```

## Setup Instructions

### Backend Setup

See [backend/SETUP.md](backend/SETUP.md) for detailed instructions.

Quick start:
```bash
cd backend
python -m venv venv
# On Windows: venv\Scripts\activate
# On macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Note**: For image OCR support, install Tesseract OCR:
- Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
- macOS: `brew install tesseract`
- Linux: `sudo apt-get install tesseract-ocr`

Then: `pip install pytesseract`

### Frontend Setup

See [frontend/SETUP.md](frontend/SETUP.md) for detailed instructions.

Quick start:
```bash
cd frontend
npm install
npm run dev
```

The frontend will run on `http://localhost:3000` and the backend on `http://localhost:8000`

## API Endpoints

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `POST /api/reports/upload` - Upload blood report
- `GET /api/reports` - Get all reports for user
- `GET /api/reports/{id}` - Get specific report
- `GET /api/analytics/trends` - Get trend analysis
- `GET /api/analytics/graphs` - Get graph data
- `GET /api/recommendations` - Get test recommendations

## License

MIT
