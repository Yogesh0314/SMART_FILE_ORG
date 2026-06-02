import datetime
from config import REPORT_FILE

def generate_report(stats):
    """Generates a summary report of the organization."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report_content = f"""===== ORGANIZATION REPORT =====
Date: {timestamp}
Files Scanned: {stats.get('scanned', 0)}
Files Moved: {stats.get('moved', 0)}
Duplicates Found: {stats.get('duplicates', 0)}
Categories Created: {stats.get('categories_count', 0)}
Execution Status: {stats.get('status', 'N/A')}
===============================
"""
    try:
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write(report_content)
        return report_content
    except Exception as e:
        return f"Error generating report: {str(e)}"
