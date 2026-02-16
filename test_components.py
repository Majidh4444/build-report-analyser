"""
Test Script for Smoke Test Analyzer
Demonstrates the core functionality
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from agent.tools.excel_parser_tool import parse_report, get_test_summary
from agent.tools.comparison_tool import compare_smoke_reports, identify_regressions
from agent.tools.visualization_tool import create_pass_fail_chart, create_trend_chart
from agent.tools.report_generator_tool import generate_pdf_report


def test_basic_parsing():
    """Test parsing a single report"""
    print("\n" + "="*70)
    print("TEST 1: Parsing a Smoke Test Report")
    print("="*70)
    
    # Use the actual uploaded file
    report_path = "/mnt/user-data/uploads/report1.xlsx"
    
    result = parse_report.invoke({"file_path": report_path})
    
    if result['success']:
        print("\n✅ Report parsed successfully!")
        print(f"\nSoftware: {result['overview']['software_name']}")
        print(f"Test Date: {result['overview']['test_start_date']}")
        print(f"\nStatistics:")
        print(f"  Total Tests: {result['statistics']['total_tests']}")
        print(f"  Passed: {result['statistics']['passed']} ({result['statistics']['pass_rate']}%)")
        print(f"  Failed: {result['statistics']['failed']} ({result['statistics']['fail_rate']}%)")
        print(f"  COK: {result['statistics']['conditionally_passed']}")
    else:
        print(f"\n❌ Error: {result['error']}")
    
    return result


def test_summary_generation(report_data):
    """Test generating a summary"""
    print("\n" + "="*70)
    print("TEST 2: Generating Summary")
    print("="*70)
    
    summary = get_test_summary.invoke({"report_data": report_data})
    print(summary)


def test_comparison():
    """Test comparing two reports"""
    print("\n" + "="*70)
    print("TEST 3: Comparing Two Reports")
    print("="*70)
    
    report1_path = "/mnt/user-data/uploads/report1.xlsx"
    report2_path = "/mnt/user-data/uploads/report2.xlsx"
    
    print("\nParsing Report 1...")
    report1_data = parse_report.invoke({"file_path": report1_path})
    
    print("Parsing Report 2...")
    report2_data = parse_report.invoke({"file_path": report2_path})
    
    if report1_data['success'] and report2_data['success']:
        print("\n✅ Both reports parsed successfully!")
        
        print("\nComparing reports...")
        comparison = compare_smoke_reports.invoke({
            "report1_data": report1_data,
            "report2_data": report2_data
        })
        
        if comparison['success']:
            print("\n" + comparison['summary'])
            
            print("\n📊 Deltas:")
            deltas = comparison['statistics']['deltas']
            print(f"  Passed: {deltas['passed']:+d}")
            print(f"  Failed: {deltas['failed']:+d}")
            print(f"  Pass Rate: {deltas['pass_rate']:+.2f}%")
            
            if comparison['critical_changes']:
                print("\n⚠️ Critical Changes:")
                for change in comparison['critical_changes']:
                    print(f"  - {change}")
        
        return report1_data, report2_data, comparison
    else:
        print("\n❌ Error parsing reports")
        return None, None, None


def test_regression_analysis(report1_data, report2_data):
    """Test regression identification"""
    print("\n" + "="*70)
    print("TEST 4: Identifying Regressions")
    print("="*70)
    
    if report1_data and report2_data:
        regression_report = identify_regressions.invoke({
            "report1_data": report1_data,
            "report2_data": report2_data
        })
        
        print(regression_report)


def test_visualizations(report1_data, report2_data, comparison_data):
    """Test chart generation"""
    print("\n" + "="*70)
    print("TEST 5: Generating Visualizations")
    print("="*70)
    
    if report1_data and report2_data and comparison_data:
        print("\nGenerating pass/fail comparison chart...")
        chart1 = create_pass_fail_chart.invoke({
            "report1_data": report1_data,
            "report2_data": report2_data
        })
        
        if not chart1.startswith("Error"):
            print(f"✅ Chart created: {chart1}")
        else:
            print(f"❌ {chart1}")
        
        print("\nGenerating trend chart...")
        chart2 = create_trend_chart.invoke({
            "comparison_data": comparison_data
        })
        
        if not chart2.startswith("Error"):
            print(f"✅ Chart created: {chart2}")
        else:
            print(f"❌ {chart2}")
        
        return [chart1, chart2]
    
    return []


def test_report_generation(report1_data, report2_data, comparison_data, charts):
    """Test PDF report generation"""
    print("\n" + "="*70)
    print("TEST 6: Generating PDF Report")
    print("="*70)
    
    if report1_data and report2_data and comparison_data:
        print("\nGenerating PDF report...")
        pdf_path = generate_pdf_report.invoke({
            "comparison_data": comparison_data,
            "report1_data": report1_data,
            "report2_data": report2_data,
            "chart_paths": charts
        })
        
        if not pdf_path.startswith("Error"):
            print(f"✅ PDF created: {pdf_path}")
        else:
            print(f"❌ {pdf_path}")


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("🧪 SMOKE TEST ANALYZER - COMPONENT TESTS")
    print("="*70)
    
    try:
        # Test 1: Basic parsing
        report_data = test_basic_parsing()
        
        # Test 2: Summary generation
        if report_data and report_data.get('success'):
            test_summary_generation(report_data)
        
        # Test 3: Comparison
        report1_data, report2_data, comparison_data = test_comparison()
        
        # Test 4: Regression analysis
        test_regression_analysis(report1_data, report2_data)
        
        # Test 5: Visualizations
        charts = test_visualizations(report1_data, report2_data, comparison_data)
        
        # Test 6: Report generation
        test_report_generation(report1_data, report2_data, comparison_data, charts)
        
        print("\n" + "="*70)
        print("✅ ALL TESTS COMPLETED")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
