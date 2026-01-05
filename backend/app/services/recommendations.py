from typing import List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models import TestResult, Report
from ..schemas import Recommendation, RecommendationsResponse
import statistics

# Test frequency recommendations (in days)
TEST_FREQUENCIES = {
    'HEMOGLOBIN': 90,  # Every 3 months
    'HEMATOCRIT': 90,
    'WBC': 90,
    'RBC': 90,
    'PLATELETS': 90,
    'GLUCOSE': 90,
    'CHOLESTEROL': 180,  # Every 6 months
    'HDL': 180,
    'LDL': 180,
    'TRIGLYCERIDES': 180,
    'CREATININE': 90,
    'UREA': 90,
    'ALT': 90,
    'AST': 90,
    'TSH': 180,
    'T3': 180,
    'T4': 180,
    'VITAMIN D': 365,  # Yearly
    'VITAMIN B12': 365,
    'IRON': 180,
    'FERRITIN': 180,
}

# Standard panel of tests
STANDARD_PANEL = [
    'HEMOGLOBIN', 'HEMATOCRIT', 'WBC', 'RBC', 'PLATELETS',
    'GLUCOSE', 'CHOLESTEROL', 'HDL', 'LDL', 'TRIGLYCERIDES',
    'CREATININE', 'UREA', 'ALT', 'AST'
]

def get_recommendations(db: Session, user_id: int) -> RecommendationsResponse:
    """Generate recommendations for next blood tests"""
    recommendations = []
    
    # Get all reports for user
    reports = db.query(Report).filter(Report.user_id == user_id).order_by(Report.report_date.desc()).all()
    
    if not reports:
        # No reports yet - recommend standard panel
        for test in STANDARD_PANEL[:6]:  # Top 6 most important
            recommendations.append(Recommendation(
                test_name=test,
                reason="Initial comprehensive blood panel recommended",
                priority="high",
                suggested_frequency="3-6 months"
            ))
        return RecommendationsResponse(recommendations=recommendations)
    
    latest_report = reports[0]
    latest_date = latest_report.report_date
    
    # Get all test results
    all_tests = db.query(TestResult).join(Report).filter(
        Report.user_id == user_id
    ).all()
    
    # Group tests by name
    tests_dict = {}
    for result in all_tests:
        if result.test_name not in tests_dict:
            tests_dict[result.test_name] = []
        tests_dict[result.test_name].append({
            'value': result.value,
            'date': result.report.report_date,
            'status': result.status
        })
    
    # Check which tests need to be repeated
    for test_name, results in tests_dict.items():
        if not results:
            continue
        
        latest_result = max(results, key=lambda x: x['date'])
        days_since_last = (datetime.now() - latest_result['date']).days
        
        # Check if test is overdue
        recommended_frequency = TEST_FREQUENCIES.get(test_name.upper(), 180)
        
        if days_since_last >= recommended_frequency:
            priority = "high" if days_since_last >= recommended_frequency * 1.5 else "medium"
            reason = f"Last tested {days_since_last} days ago. Recommended frequency: every {recommended_frequency} days"
            
            # Add additional reasons based on status
            if latest_result['status'] == 'high' or latest_result['status'] == 'low':
                reason += f". Previous result was {latest_result['status']}, monitoring recommended."
                priority = "high"
            
            recommendations.append(Recommendation(
                test_name=test_name,
                reason=reason,
                priority=priority,
                suggested_frequency=f"{recommended_frequency // 30} months"
            ))
    
    # Check for tests with abnormal trends
    for test_name, results in tests_dict.items():
        if len(results) < 2:
            continue
        
        # Sort by date
        sorted_results = sorted(results, key=lambda x: x['date'])
        values = [r['value'] for r in sorted_results]
        
        # Check for significant trend
        if len(values) >= 2:
            first_half = values[:len(values)//2]
            second_half = values[len(values)//2:]
            
            first_avg = statistics.mean(first_half)
            second_avg = statistics.mean(second_half)
            
            # If significant change (>15%), recommend retest
            if first_avg > 0:
                change_percent = abs((second_avg - first_avg) / first_avg * 100)
                if change_percent > 15:
                    # Check if already recommended
                    if not any(r.test_name == test_name for r in recommendations):
                        recommendations.append(Recommendation(
                            test_name=test_name,
                            reason=f"Significant trend detected ({change_percent:.1f}% change). Close monitoring recommended.",
                            priority="medium",
                            suggested_frequency="1-2 months"
                        ))
    
    # Recommend missing standard tests
    for test in STANDARD_PANEL:
        if test not in tests_dict:
            recommendations.append(Recommendation(
                test_name=test,
                reason="Standard test not yet performed",
                priority="medium",
                suggested_frequency="3-6 months"
            ))
    
    # Sort by priority (high first)
    priority_order = {"high": 0, "medium": 1, "low": 2}
    recommendations.sort(key=lambda x: priority_order.get(x.priority, 3))
    
    return RecommendationsResponse(recommendations=recommendations[:10])  # Top 10 recommendations
