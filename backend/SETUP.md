# Backend Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation Steps

1. **Create a virtual environment** (recommended):
```bash
python -m venv venv
```

2. **Activate the virtual environment**:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Optional: Install Tesseract OCR for image processing**:
   - **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki) and add to PATH
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`
   
   Then install Python wrapper:
   ```bash
   pip install pytesseract
   ```

5. **Initialize the database**:
   The database will be created automatically when you first run the application.

6. **Run the server**:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Environment Variables

Create a `.env` file in the backend directory (optional):
```
DATABASE_URL=sqlite:///./medical_records.db
SECRET_KEY=your-secret-key-here
```

## Notes

- The default database is SQLite (stored as `medical_records.db` in the backend directory)
- Uploaded files are stored in the `uploads/` directory
- For production, consider using PostgreSQL and setting up proper file storage (S3, etc.)
