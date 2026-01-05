# Quick Start Guide

## Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

## Quick Setup (5 minutes)

### 1. Backend Setup

```bash
# Navigate to backend
cd backend

# Create and activate virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run server (in one terminal)
uvicorn app.main:app --reload
```

Backend will run on `http://localhost:8000`

### 2. Frontend Setup

```bash
# Open a new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will run on `http://localhost:3000`

### 3. Access the Application

1. Open browser to `http://localhost:3000`
2. Register a new account
3. Login
4. Upload your first blood report (PDF or image)
5. View trends and analytics!

## First Steps

1. **Register/Login**: Create an account or login
2. **Upload Report**: Go to Reports page and upload a blood test report
3. **View Analytics**: Check the Analytics page for trends
4. **Get Recommendations**: See Recommendations page for suggested next tests

## Features to Try

- ✅ Upload multiple reports over time
- ✅ View trend graphs for different tests
- ✅ See recommendations based on your test history
- ✅ Track test values and their status (normal/high/low)

## Troubleshooting

### Backend Issues

- **Import errors**: Make sure virtual environment is activated
- **Database errors**: Delete `medical_records.db` and restart server
- **Port already in use**: Change port in `uvicorn` command: `--port 8001`

### Frontend Issues

- **Cannot connect to API**: Make sure backend is running on port 8000
- **Build errors**: Delete `node_modules` and run `npm install` again

### OCR (Image Processing)

If you want to upload images of reports:
- Install Tesseract OCR (see backend/SETUP.md)
- Install pytesseract: `pip install pytesseract`

PDF uploads work without OCR!

## Next Steps

- Customize test patterns in `backend/app/services/parser.py`
- Add more test types to the COMMON_TESTS dictionary
- Adjust recommendation frequencies in `backend/app/services/recommendations.py`
- Customize UI colors in `frontend/tailwind.config.js`

## Support

For detailed setup instructions, see:
- `backend/SETUP.md` - Backend details
- `frontend/SETUP.md` - Frontend details
- `README.md` - Full documentation
