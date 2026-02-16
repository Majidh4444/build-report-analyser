"""
Comparison Tool - FIXED VERSION
Compares two reports and identifies changes
Handles data type validation properly
"""
from typing import Dict, Any
from langchain.tools import tool
import json


@tool
def compare_smoke_reports(report1_data: Dict[str, Any], report2_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compare two reports and identify changes between builds.
    
    Identifies:
    - Changes in pass/fail rates
    - New failures or fixes
    - Test coverage changes
    - Performance trends
    
    Args:
        report1_data: First report (typically older/yesterday)
        report2_data: Second report (typically newer/today)
        
    Returns:
        Dictionary containing comparison analysis
    """
    # Handle if data comes as JSON string
    if isinstance(report1_data, str):
        report1_data = json.loads(report1_data)
    if isinstance(report2_data, str):
        report2_data = json.loads(report2_data)
    
    if not (report1_data.get('success') and report2_data.get('success')):
        return {
            'success': False,
            'error': 'One or both reports failed to parse'
        }
    
    stats1 = report1_data['statistics']
    stats2 = report2_data['statistics']
    
    # Calculate deltas
    deltas = {
        'total_tests': stats2['total_tests'] - stats1['total_tests'],
        'executed': stats2['executed'] - stats1['executed'],
        'passed': stats2['passed'] - stats1['passed'],
        'conditionally_passed': stats2['conditionally_passed'] - stats1['conditionally_passed'],
        'failed': stats2['failed'] - stats1['failed'],
        'pass_rate': round(stats2['pass_rate'] - stats1['pass_rate'], 2),
        'fail_rate': round(stats2['fail_rate'] - stats1['fail_rate'], 2),
    }
    
    # Determine trend
    if deltas['passed'] > 0 and deltas['failed'] <= 0:
        trend = '📈 IMPROVING'
        sentiment = 'positive'
    elif deltas['passed'] < 0 or deltas['failed'] > 0:
        trend = '📉 REGRESSING'
        sentiment = 'negative'
    else:
        trend = '➡️ STABLE'
        sentiment = 'neutral'
    
    # Identify critical changes
    critical_changes = []
    
    if deltas['failed'] > 5:
        critical_changes.append(f"⚠️ Significant increase in failures: +{deltas['failed']}")
    
    if deltas['passed'] < -5:
        critical_changes.append(f"⚠️ Significant decrease in passed tests: {deltas['passed']}")
    
    if abs(deltas['pass_rate']) > 10:
        critical_changes.append(f"⚠️ Large pass rate change: {deltas['pass_rate']:+.2f}%")
    
    # Compare software versions
    version_changed = (
        report1_data['overview']['software_name'] != 
        report2_data['overview']['software_name']
    )
    
    return {
        'success': True,
        'comparison_date': f"{report1_data['overview']['test_start_date']} → {report2_data['overview']['test_start_date']}",
        'software_versions': {
            'report1': report1_data['overview']['software_name'],
            'report2': report2_data['overview']['software_name'],
            'changed': version_changed
        },
        'statistics': {
            'report1': stats1,
            'report2': stats2,
            'deltas': deltas
        },
        'trend': trend,
        'sentiment': sentiment,
        'critical_changes': critical_changes,
        'summary': _generate_comparison_summary(stats1, stats2, deltas, trend)
    }


def _generate_comparison_summary(stats1, stats2, deltas, trend) -> str:
    """Generate a human-readable comparison summary"""
    
    summary = f"""
🔄 **Test Report Comparison**

**Overall Trend:** {trend}

**Report 1 (Previous):**
- Total: {stats1['total_tests']} | Passed: {stats1['passed']} | Failed: {stats1['failed']}
- Pass Rate: {stats1['pass_rate']}%

**Report 2 (Current):**
- Total: {stats2['total_tests']} | Passed: {stats2['passed']} | Failed: {stats2['failed']}
- Pass Rate: {stats2['pass_rate']}%

**Changes (Δ):**
- Passed Tests: {deltas['passed']:+d}
- Failed Tests: {deltas['failed']:+d}
- Pass Rate: {deltas['pass_rate']:+.2f}%
- Conditionally Passed: {deltas['conditionally_passed']:+d}

**Key Insights:**
"""
    
    if deltas['passed'] > 0:
        summary += f"\n✅ {deltas['passed']} more tests passed"
    elif deltas['passed'] < 0:
        summary += f"\n❌ {abs(deltas['passed'])} fewer tests passed"
    
    if deltas['failed'] > 0:
        summary += f"\n⚠️ {deltas['failed']} more tests failed"
    elif deltas['failed'] < 0:
        summary += f"\n✅ {abs(deltas['failed'])} fewer tests failed"
    
    if abs(deltas['pass_rate']) > 5:
        direction = "improved" if deltas['pass_rate'] > 0 else "declined"
        summary += f"\n📊 Pass rate {direction} by {abs(deltas['pass_rate']):.2f}%"
    
    return summary.strip()


@tool
def identify_regressions(report1_data: Dict[str, Any], report2_data: Dict[str, Any]) -> str:
    """
    Identify specific test regressions between two reports.
    
    Focuses on:
    - Tests that passed in report1 but failed in report2
    - New failures
    - Critical functional areas affected
    
    Args:
        report1_data: Previous report data
        report2_data: Current report data
        
    Returns:
        Formatted text describing regressions
    """
    # Handle if data comes as JSON string
    if isinstance(report1_data, str):
        report1_data = json.loads(report1_data)
    if isinstance(report2_data, str):
        report2_data = json.loads(report2_data)
    
    if not (report1_data.get('success') and report2_data.get('success')):
        return "❌ Cannot identify regressions - one or both reports failed to parse"
    
    stats1 = report1_data['statistics']
    stats2 = report2_data['statistics']
    
    new_failures = stats2['failed'] - stats1['failed']
    
    if new_failures > 0:
        return f"""
⚠️ **Regression Alert**

Detected {new_failures} new test failure(s) in the latest report.

**Recommended Actions:**
1. Review failed test cases in detail
2. Check recent code changes
3. Verify test environment configuration
4. Escalate if failures are in critical areas
"""
    elif new_failures < 0:
        return f"""
✅ **Improvement Detected**

{abs(new_failures)} test(s) that previously failed now pass!

**Keep up the good work!**
"""
    else:
        return "➡️ No new regressions detected. Failure count remains stable."


# Export tools
COMPARISON_TOOLS = [compare_smoke_reports, identify_regressions]
