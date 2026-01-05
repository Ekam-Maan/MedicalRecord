from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models import TestResult, Report
from ..schemas import TrendData, TrendResponse
import statistics
import re

def calculate_trends(db: Session, user_id: int, test_name: Optional[str] = None) -> TrendResponse:
    """Calculate trends for test results over time"""
    # Query test results
    query = db.query(TestResult).join(Report).filter(Report.user_id == user_id)
    
    if test_name:
        query = query.filter(TestResult.test_name == test_name.upper())
    
    test_results = query.order_by(Report.report_date).all()
    
    # Group by test name
    tests_dict = {}
    for result in test_results:
        if result.test_name not in tests_dict:
            tests_dict[result.test_name] = {
                'values': [],
                'dates': [],
                'units': result.unit,
                'reference_range': result.reference_range
            }
        tests_dict[result.test_name]['values'].append(result.value)
        tests_dict[result.test_name]['dates'].append(result.report.report_date)
    
    # Calculate trends
    trends = []
    summary = {
        'total_tests': len(tests_dict),
        'total_reports': len(set(r.report_id for r in test_results)),
        'date_range': {}
    }
    
    for test_name, data in tests_dict.items():
        if len(data['values']) < 2:
            continue  # Need at least 2 data points for trend
        
        values = data['values']
        dates = data['dates']
        
        # Calculate trend direction
        if len(values) >= 2:
            first_half = values[:len(values)//2]
            second_half = values[len(values)//2:]
            
            first_avg = statistics.mean(first_half)
            second_avg = statistics.mean(second_half)
            
            if second_avg > first_avg * 1.1:
                trend_direction = "increasing"
            elif second_avg < first_avg * 0.9:
                trend_direction = "decreasing"
            else:
                trend_direction = "stable"
            
            percentage_change = ((second_avg - first_avg) / first_avg * 100) if first_avg > 0 else 0
        else:
            trend_direction = None
            percentage_change = None
        
        # Update date range
        if dates:
            if 'start' not in summary['date_range'] or dates[0] < summary['date_range']['start']:
                summary['date_range']['start'] = dates[0]
            if 'end' not in summary['date_range'] or dates[-1] > summary['date_range']['end']:
                summary['date_range']['end'] = dates[-1]
        
        trends.append(TrendData(
            test_name=test_name,
            values=values,
            dates=dates,
            units=data['units'],
            reference_range=data['reference_range'],
            trend_direction=trend_direction,
            percentage_change=percentage_change
        ))
    
    return TrendResponse(trends=trends, summary=summary)

def get_graph_data(db: Session, user_id: int, test_name: str) -> Dict:
    """Get formatted data for graph visualization"""
    test_results = db.query(TestResult).join(Report).filter(
        Report.user_id == user_id,
        TestResult.test_name == test_name.upper()
    ).order_by(Report.report_date).all()
    
    if not test_results:
        return None
    
    labels = [r.report.report_date.strftime("%Y-%m-%d") for r in test_results]
    values = [r.value for r in test_results]
    
    # Parse reference range
    reference_min = None
    reference_max = None
    if test_results[0].reference_range:
        range_match = re.search(r'(\d+\.?\d*)\s*-\s*(\d+\.?\d*)', test_results[0].reference_range)
        if range_match:
            reference_min = float(range_match.group(1))
            reference_max = float(range_match.group(2))
    
    return {
        'test_name': test_name,
        'labels': labels,
        'values': values,
        'reference_min': reference_min,
        'reference_max': reference_max
    }
