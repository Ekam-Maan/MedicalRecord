from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List
from ..database import get_db
from ..models import User, Report, TestResult
from ..schemas import ReportResponse, ReportCreate
from .auth import get_current_user
from ..services.upload import save_uploaded_file
from ..services.parser import parse_blood_report

router = APIRouter(prefix="/api/reports", tags=["reports"])

@router.post("/upload", response_model=ReportResponse)
async def upload_report(
    file: UploadFile = File(...),
    report_date: str = Form(...),
    notes: str = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a blood report file"""
    try:
        # Parse report date
        try:
            parsed_date = datetime.fromisoformat(report_date.replace('Z', '+00:00'))
        except:
            parsed_date = datetime.strptime(report_date, "%Y-%m-%d")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {e}")
    
    # Save file
    try:
        file_path, filename = save_uploaded_file(file, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # Parse report
    parsed_data = parse_blood_report(file_path, file.content_type)
    
    if "error" in parsed_data:
        raise HTTPException(status_code=400, detail=parsed_data["error"])
    
    # Create report record
    db_report = Report(
        user_id=current_user.id,
        file_path=file_path,
        file_name=filename,
        report_date=parsed_data.get("report_date", parsed_date),
        notes=notes
    )
    db.add(db_report)
    db.flush()  # Get the report ID
    
    # Create test result records
    for test_data in parsed_data.get("test_results", []):
        db_test = TestResult(
            report_id=db_report.id,
            test_name=test_data["test_name"],
            value=test_data["value"],
            unit=test_data.get("unit"),
            reference_range=test_data.get("reference_range"),
            status=test_data.get("status")
        )
        db.add(db_test)
    
    db.commit()
    db.refresh(db_report)
    
    return db_report

@router.get("", response_model=List[ReportResponse])
def get_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all reports for current user"""
    reports = db.query(Report).filter(Report.user_id == current_user.id).order_by(Report.report_date.desc()).all()
    return reports

@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific report"""
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return report

@router.delete("/{report_id}")
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a report"""
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Delete file
    from ..services.upload import delete_file
    delete_file(report.file_path)
    
    db.delete(report)
    db.commit()
    
    return {"message": "Report deleted successfully"}
