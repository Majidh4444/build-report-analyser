"""
Excel Parser Tool - ENHANCED VERSION
Extracts detailed test results including failure information
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from langchain.tools import tool


@tool
def parse_report(file_path: str) -> Dict[str, Any]:
    """
    Parse a structured Excel report with detailed failure extraction.
    
    Extracts:
    - Overall test statistics
    - Detailed test results by functional area
    - Specific failed test information
    - Test metadata
    
    Args:
        file_path: Path to the Excel (.xlsx) file
        
    Returns:
        Dictionary containing structured test data with failure details
    """
    try:
        print(f"\n🔍 Parsing: {file_path}\n")
        
        # Read overview sheet
        df_overview = pd.read_excel(
            file_path, 
            sheet_name='Test Report overview', 
            header=None,
            engine='openpyxl'
        )
        
        # Helper function
        def safe_get(df, row, col, default='N/A'):
            try:
                val = df.iloc[row, col]
                if pd.isna(val):
                    return default
                return str(val).strip()
            except Exception:
                return default
        
        # Extract metadata
        overview_data = {
            'project_name': safe_get(df_overview, 2, 3),
            'roster_number': safe_get(df_overview, 3, 3),
            'software_name': safe_get(df_overview, 4, 3),
            'variant_market': safe_get(df_overview, 5, 3),
            'hw_part_number': safe_get(df_overview, 6, 3),
            'hw_version': safe_get(df_overview, 7, 3),
            'test_start_date': safe_get(df_overview, 8, 3),
            'test_duration': safe_get(df_overview, 9, 3),
            'test_scope': safe_get(df_overview, 10, 3),
        }
        
        # Extract statistics
        def safe_int(df, row, col, default=0):
            try:
                val = df.iloc[row, col]
                if pd.isna(val):
                    return default
                if isinstance(val, (int, np.integer)):
                    return int(val)
                elif isinstance(val, (float, np.floating)):
                    if val < 1:
                        return default
                    return int(val)
                return int(float(str(val)))
            except Exception:
                return default
        
        total_tests = safe_int(df_overview, 15, 4, 0)
        not_tested = safe_int(df_overview, 16, 4, 0)
        passed = safe_int(df_overview, 17, 4, 0)
        cok = safe_int(df_overview, 18, 4, 0)
        failed = safe_int(df_overview, 19, 4, 0)
        
        if total_tests == 0:
            total_tests = safe_int(df_overview, 15, 3, 98)
        
        executed = passed + cok + failed
        
        if executed == 0 and total_tests > 0:
            try:
                pass_pct = df_overview.iloc[17, 3]
                if not pd.isna(pass_pct) and pass_pct < 1:
                    passed = int(pass_pct * total_tests)
                
                cok_pct = df_overview.iloc[18, 3]
                if not pd.isna(cok_pct) and cok_pct < 1:
                    cok = int(cok_pct * total_tests)
                
                failed_pct = df_overview.iloc[19, 3]
                if not pd.isna(failed_pct) and failed_pct < 1:
                    failed = int(failed_pct * total_tests)
                
                executed = passed + cok + failed
                not_tested = total_tests - executed
            except Exception:
                pass
        
        statistics = {
            'total_tests': total_tests,
            'executed': executed,
            'not_tested': not_tested,
            'passed': passed,
            'conditionally_passed': cok,
            'failed': failed,
            'pass_rate': round((passed / total_tests * 100), 2) if total_tests > 0 else 0,
            'fail_rate': round((failed / total_tests * 100), 2) if total_tests > 0 else 0,
        }
        
        # Read detailed test results - ENHANCED
        try:
            df_details = pd.read_excel(
                file_path, 
                sheet_name='Report Details', 
                header=5,
                engine='openpyxl'
            )
            
            # Extract failed tests with details
            failed_tests = []
            cok_tests = []
            functional_areas = {}
            
            if 'SW Functionality' in df_details.columns and 'Test Result' in df_details.columns:
                
                # Group by functional area
                for area in df_details['SW Functionality'].dropna().unique():
                    area_str = str(area)
                    area_tests = df_details[df_details['SW Functionality'] == area]
                    
                    # Count results in this area
                    area_passed = len(area_tests[area_tests['Test Result'] == 'OK'])
                    area_cok = len(area_tests[area_tests['Test Result'] == 'COK'])
                    area_failed = len(area_tests[area_tests['Test Result'] == 'NOK'])
                    area_nt = len(area_tests[area_tests['Test Result'] == 'NT'])
                    
                    functional_areas[area_str] = {
                        'total_tests': len(area_tests),
                        'passed': area_passed,
                        'cok': area_cok,
                        'failed': area_failed,
                        'not_tested': area_nt
                    }
                
                # Extract failed test details
                failed_df = df_details[df_details['Test Result'] == 'NOK']
                for _, row in failed_df.iterrows():
                    test_info = {
                        'functional_area': str(row.get('SW Functionality', 'Unknown')),
                        'test_id': str(row.get('Id', 'N/A')),
                        'description': str(row.get('Test Idea description / details', 'No description'))[:100],
                        'observations': str(row.get('Specific observations (optional to fill in)', 'No observations'))[:150],
                        'bug_id': str(row.get('Bug ID', 'N/A')),
                        'occurrence': str(row.get('Occurrence', 'N/A'))
                    }
                    failed_tests.append(test_info)
                
                # Extract COK test details
                cok_df = df_details[df_details['Test Result'] == 'COK']
                for _, row in cok_df.iterrows():
                    test_info = {
                        'functional_area': str(row.get('SW Functionality', 'Unknown')),
                        'test_id': str(row.get('Id', 'N/A')),
                        'description': str(row.get('Test Idea description / details', 'No description'))[:100],
                        'observations': str(row.get('Specific observations (optional to fill in)', 'No observations'))[:150]
                    }
                    cok_tests.append(test_info)
            
            print(f"✅ Extracted {len(failed_tests)} failed tests")
            print(f"✅ Extracted {len(cok_tests)} COK tests")
            print(f"✅ Found {len(functional_areas)} functional areas")
            
        except Exception as e:
            print(f"⚠️ Could not parse detailed results: {str(e)}")
            functional_areas = {}
            failed_tests = []
            cok_tests = []
        
        result = {
            'success': True,
            'file_path': file_path,
            'overview': overview_data,
            'statistics': statistics,
            'functional_areas': functional_areas,
            'failed_tests': failed_tests,
            'cok_tests': cok_tests,
            'raw_test_count': len(df_details) if 'df_details' in locals() else 0
        }
        
        print(f"✅ Successfully parsed report!")
        print(f"   Software: {overview_data['software_name']}")
        print(f"   Pass: {statistics['passed']} | Fail: {statistics['failed']} | COK: {statistics['conditionally_passed']}\n")
        
        return result
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        print(f"\n❌ Error parsing report: {error_msg}")
        print(traceback.format_exc())
        
        return {
            'success': False,
            'error': error_msg,
            'file_path': file_path
        }


@tool
def get_test_summary(report_data: Dict[str, Any]) -> str:
    """Generate a human-readable summary with failure details"""
    if not report_data.get('success'):
        return f"❌ Error parsing report: {report_data.get('error', 'Unknown error')}"
    
    overview = report_data['overview']
    stats = report_data['statistics']
    failed_tests = report_data.get('failed_tests', [])
    
    summary = f"""
📊 **Smoke Test Report Summary**

**Software Details:**
- Software: {overview['software_name']}
- Variant: {overview['variant_market']}
- Test Date: {overview['test_start_date']}

**Test Results:**
- Total: {stats['total_tests']} | Executed: {stats['executed']} | Not Tested: {stats['not_tested']}
- ✅ Passed: {stats['passed']} ({stats['pass_rate']}%)
- ⚠️ COK: {stats['conditionally_passed']}
- ❌ Failed: {stats['failed']} ({stats['fail_rate']}%)

**Functional Areas:** {len(report_data.get('functional_areas', {}))}
"""
    
    if failed_tests:
        summary += f"\n\n**Failed Tests ({len(failed_tests)}):**\n"
        for i, test in enumerate(failed_tests[:5], 1):
            summary += f"\n{i}. [{test['functional_area']}] {test['description'][:60]}..."
        
        if len(failed_tests) > 5:
            summary += f"\n... and {len(failed_tests) - 5} more failures"
    
    return summary.strip()


# Export tools
EXCEL_TOOLS = [parse_report, get_test_summary]
