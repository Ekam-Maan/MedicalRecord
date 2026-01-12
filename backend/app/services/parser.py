import pdfplumber
from PIL import Image
import re
from typing import List, Dict, Optional
from datetime import datetime
import io

# Optional OCR support - install pytesseract and tesseract-ocr for image processing
try:
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("Warning: pytesseract not installed. Image OCR will not work. Install with: pip install pytesseract")

# Common blood test patterns
COMMON_TESTS = {
    'hemoglobin': ['hemoglobin', 'hgb', 'hb'],
    'hematocrit': ['hematocrit', 'hct'],
    'wbc': ['white blood cell', 'wbc', 'leukocyte'],
    'rbc': ['red blood cell', 'rbc', 'erythrocyte'],
    'platelets': ['platelet', 'plt'],
    'glucose': ['glucose', 'blood sugar', 'fbs', 'rbs'],
    'cholesterol': ['cholesterol', 'total cholesterol'],
    'hdl': ['hdl', 'high density lipoprotein'],
    'ldl': ['ldl', 'low density lipoprotein'],
    'triglycerides': ['triglyceride', 'tg'],
    'creatinine': ['creatinine'],
    'urea': ['urea', 'bun', 'blood urea nitrogen'],
    'alt': ['alt', 'alanine transaminase', 'sgpt'],
    'ast': ['ast', 'aspartate transaminase', 'sgot'],
    'tsh': ['tsh', 'thyroid stimulating hormone'],
    't3': ['t3', 'triiodothyronine'],
    't4': ['t4', 'thyroxine'],
    'vitamin d': ['vitamin d', '25-oh vitamin d'],
    'vitamin b12': ['vitamin b12', 'b12', 'cobalamin'],
    'iron': ['iron', 'serum iron'],
    'ferritin': ['ferritin'],
}

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    return text

def extract_text_from_image(file_path: str) -> str:
    """Extract text from image using OCR"""
    if not OCR_AVAILABLE:
        return "OCR not available. Please install pytesseract and tesseract-ocr."
    try:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        print(f"Error extracting image: {e}")
        return ""

def parse_value_and_unit(text: str) -> tuple:
    """Extract numeric value and unit from text"""
    # Pattern to match numbers with optional units
    patterns = [
        r'(\d+\.?\d*)\s*([a-zA-Z/%]+)?',  # "12.5 mg/dL" or "12.5"
        r'(\d+\.?\d*)\s*-\s*(\d+\.?\d*)',  # Range "3.5-5.0"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            if len(match.groups()) == 2:
                if match.group(2) and not match.group(2).startswith('-'):
                    return float(match.group(1)), match.group(2)
                return float(match.group(1)), None
    return None, None

def extract_reference_range(text: str) -> Optional[str]:
    """Extract reference range from text"""
    # Look for patterns like "3.5-5.0", "(3.5-5.0)", "Normal: 3.5-5.0"
    patterns = [
        r'\(?(\d+\.?\d*\s*-\s*\d+\.?\d*)\)?',
        r'normal[:\s]+(\d+\.?\d*\s*-\s*\d+\.?\d*)',
        r'reference[:\s]+(\d+\.?\d*\s*-\s*\d+\.?\d*)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1) if match.groups() else match.group(0)
    return None

def determine_status(value: float, reference_range: Optional[str]) -> Optional[str]:
    """Determine if value is normal, high, or low based on reference range"""
    if not reference_range:
        return None
    
    # Parse range like "3.5-5.0"
    range_match = re.search(r'(\d+\.?\d*)\s*-\s*(\d+\.?\d*)', reference_range)
    if range_match:
        min_val = float(range_match.group(1))
        max_val = float(range_match.group(2))
        
        if value < min_val:
            return "low"
        elif value > max_val:
            return "high"
        else:
            return "normal"
    return None

def extract_date_from_text(text: str) -> Optional[datetime]:
    """Extract date from text"""
    date_patterns = [
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
        r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2},?\s+\d{4}',
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                # Try to parse the date
                date_str = match.group(1)
                for fmt in ['%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%d', '%m-%d-%Y', '%B %d, %Y', '%b %d, %Y']:
                    try:
                        return datetime.strptime(date_str, fmt)
                    except:
                        continue
            except:
                continue
    return None

def parse_blood_report(file_path: str, file_type: str) -> Dict:
    """Main function to parse blood report and extract test results"""
    # Extract text based on file type
    if file_type == "application/pdf":
        text = extract_text_from_pdf(file_path)
    elif file_type.startswith("image/"):
        text = extract_text_from_image(file_path)
    else:
        text = ""
    
    if not text:
        return {"error": "Could not extract text from file"}
    
    # Extract report date
    report_date = extract_date_from_text(text)
    if not report_date:
        report_date = datetime.now()  # Default to current date
    
    # Parse test results
    test_results = []
    lines = text.split('\n')

    print('printing text: ' + text + '/n')
    print('-------------------------------------------------------')
    print(lines)

    
    for i, line in enumerate(lines):
        line_lower = line.lower()
        
        # Check if line contains a known test
        for test_name, keywords in COMMON_TESTS.items():
            if any(keyword in line_lower for keyword in keywords):
                # Look for value in current line or next few lines
                search_text = ' '.join(lines[max(0, i):min(len(lines), i+3)])
                
                value, unit = parse_value_and_unit(search_text)
                if value is not None:
                    reference_range = extract_reference_range(search_text)
                    status = determine_status(value, reference_range) if reference_range else None
                    
                    test_results.append({
                        'test_name': test_name.upper(),
                        'value': value,
                        'unit': unit,
                        'reference_range': reference_range,
                        'status': status
                    })
                    break  # Found test, move to next line
    
    return {
        'report_date': report_date,
        'test_results': test_results,
        'raw_text': text[:500]  # First 500 chars for debugging
    }
