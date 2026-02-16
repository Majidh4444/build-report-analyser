"""
Visualization Tool - FIXED VERSION
Generates charts and graphs for test report analysis
Cross-platform path support
"""
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import seaborn as sns
from typing import Dict, Any, List
from langchain.tools import tool
import os
from datetime import datetime

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)


@tool
def create_pass_fail_chart(report1_data: Dict[str, Any], report2_data: Dict[str, Any]) -> str:
    """
    Create a comparison chart showing pass/fail rates for two reports.
    
    Args:
        report1_data: First report data
        report2_data: Second report data
        
    Returns:
        Path to the generated chart image
    """
    try:
        stats1 = report1_data['statistics']
        stats2 = report2_data['statistics']
        
        # Prepare data
        categories = ['Passed', 'COK', 'Failed', 'Not Tested']
        report1_values = [
            stats1['passed'],
            stats1['conditionally_passed'],
            stats1['failed'],
            stats1['not_tested']
        ]
        report2_values = [
            stats2['passed'],
            stats2['conditionally_passed'],
            stats2['failed'],
            stats2['not_tested']
        ]
        
        # Create figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Pie chart for Report 1
        colors1 = ['#2ecc71', '#f39c12', '#e74c3c', '#95a5a6']
        ax1.pie(report1_values, labels=categories, autopct='%1.1f%%', colors=colors1, startangle=90)
        ax1.set_title(f'Report 1: {report1_data["overview"]["software_name"]}', fontsize=12, fontweight='bold')
        
        # Pie chart for Report 2
        ax2.pie(report2_values, labels=categories, autopct='%1.1f%%', colors=colors1, startangle=90)
        ax2.set_title(f'Report 2: {report2_data["overview"]["software_name"]}', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        
        # Save chart - FIXED: cross-platform path handling
        output_dir = os.path.join(os.getcwd(), 'outputs')
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(output_dir, f'pass_fail_comparison_{timestamp}.png')
        
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Chart saved: {output_path}")
        return output_path
        
    except Exception as e:
        import traceback
        error_msg = f"Error creating chart: {str(e)}"
        print(f"❌ {error_msg}")
        print(traceback.format_exc())
        return error_msg


@tool
def create_trend_chart(comparison_data: Dict[str, Any]) -> str:
    """
    Create a trend chart showing changes between reports.
    
    Args:
        comparison_data: Comparison analysis data
        
    Returns:
        Path to the generated chart image
    """
    try:
        deltas = comparison_data['statistics']['deltas']
        
        # Prepare data
        metrics = ['Passed', 'COK', 'Failed']
        changes = [
            deltas['passed'],
            deltas['conditionally_passed'],
            deltas['failed']
        ]
        
        # Create bar chart
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = ['#2ecc71' if x >= 0 else '#e74c3c' for x in changes]
        bars = ax.bar(metrics, changes, color=colors, alpha=0.7, edgecolor='black')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height):+d}',
                   ha='center', va='bottom' if height > 0 else 'top',
                   fontsize=12, fontweight='bold')
        
        ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        ax.set_ylabel('Change in Test Count', fontsize=12, fontweight='bold')
        ax.set_title('Test Results Change (Report 2 vs Report 1)', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        # Save chart - FIXED: cross-platform path handling
        output_dir = os.path.join(os.getcwd(), 'outputs')
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(output_dir, f'trend_chart_{timestamp}.png')
        
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Chart saved: {output_path}")
        return output_path
        
    except Exception as e:
        import traceback
        error_msg = f"Error creating trend chart: {str(e)}"
        print(f"❌ {error_msg}")
        print(traceback.format_exc())
        return error_msg


@tool
def create_pass_rate_gauge(report_data: Dict[str, Any]) -> str:
    """
    Create a gauge chart showing the pass rate.
    
    Args:
        report_data: Report data
        
    Returns:
        Path to the generated gauge chart
    """
    try:
        pass_rate = report_data['statistics']['pass_rate']
        
        # Create simple bar gauge instead of polar (more reliable)
        fig, ax = plt.subplots(figsize=(8, 4))
        
        # Determine color based on pass rate
        if pass_rate >= 80:
            color = '#2ecc71'  # Green
            status = 'GOOD'
        elif pass_rate >= 60:
            color = '#f39c12'  # Orange
            status = 'WARNING'
        else:
            color = '#e74c3c'  # Red
            status = 'CRITICAL'
        
        # Create horizontal bar
        ax.barh([0], [pass_rate], height=0.5, color=color, alpha=0.7)
        ax.barh([0], [100-pass_rate], left=[pass_rate], height=0.5, color='#ecf0f1', alpha=0.3)
        
        # Formatting
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.5, 0.5)
        ax.set_yticks([])
        ax.set_xlabel('Pass Rate (%)', fontsize=12, fontweight='bold')
        ax.set_title(f'Overall Pass Rate: {pass_rate:.1f}% ({status})', fontsize=14, fontweight='bold')
        
        # Add percentage text
        ax.text(pass_rate/2, 0, f'{pass_rate:.1f}%', 
               ha='center', va='center', fontsize=18, fontweight='bold', color='white')
        
        plt.tight_layout()
        
        # Save chart - FIXED: cross-platform path handling
        output_dir = os.path.join(os.getcwd(), 'outputs')
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(output_dir, f'pass_rate_gauge_{timestamp}.png')
        
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Chart saved: {output_path}")
        return output_path
        
    except Exception as e:
        import traceback
        error_msg = f"Error creating gauge chart: {str(e)}"
        print(f"❌ {error_msg}")
        print(traceback.format_exc())
        return error_msg


# Export tools
VISUALIZATION_TOOLS = [create_pass_fail_chart, create_trend_chart, create_pass_rate_gauge]
