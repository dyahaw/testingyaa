#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VALIDATION REPORTER
Generate reports dalam berbagai format dari hasil validasi

TUJUAN:
- Unified reporting system untuk semua validasi
- Multiple output formats (console, JSON, HTML)
- Consistent report structure
- Save reports untuk audit trail
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

class ValidationReporter:
    """
    Reporter untuk hasil validasi
    
    FUNGSI:
    - Generate console output dengan format yang readable
    - Save JSON reports untuk automation/parsing
    - Generate HTML reports untuk sharing/documentation
    - Maintain logs untuk audit trail
    """
    
    def __init__(self):
        self.validation_dir = Path(__file__).parent.parent
        self.logs_dir = self.validation_dir / "logs"
        self.templates_dir = self.validation_dir / "templates"
        
        # Pastikan logs directory ada
        self.logs_dir.mkdir(exist_ok=True)
    
    def generate_report(self, scenario: str, results: Dict[str, Any], format: str = 'console'):
        """
        Generate report dalam format yang diminta
        
        PARAMETERS:
        - scenario: nama scenario yang dijalankan
        - results: hasil validasi dari validator
        - format: output format (console/json/html)
        """
        
        if format == 'console':
            self._print_console_report(scenario, results)
        elif format == 'json':
            self._save_json_report(scenario, results)
        elif format == 'html':
            self._save_html_report(scenario, results)
    
    def _print_console_report(self, scenario: str, results: Dict[str, Any]):
        """
        Print report ke console
        
        TUJUAN: Human-readable output untuk immediate feedback
        Format yang jelas dan mudah dibaca developer
        """
        print("\n" + "=" * 60)
        print(f"VALIDATION REPORT - {scenario.upper()}")
        print("=" * 60)
        
        summary = results.get('summary', {})
        print(f"Results: {summary.get('passed', 0)}/{summary.get('total_validations', 0)} PASSED")
        print(f"Success Rate: {summary.get('success_rate', 0):.1f}%")
        
        # Detail setiap validation
        for validation in results.get('validations', []):
            status = "OK" if validation['success'] else "ERROR"
            print(f"   {status} {validation['name']}")
            
            # Show error if any
            if 'error' in validation:
                print(f"      Error: {validation['error']}")
        
        # Overall status dan next steps
        if results.get('overall_success', False):
            print("\nOVERALL STATUS: SUCCESS")
            if scenario == 'langkah1':
                print("READY FOR LANGKAH 2: Engine Python Modular")
        else:
            print("\nOVERALL STATUS: FAILED")
            print("Fix errors before proceeding")
    
    def _save_json_report(self, scenario: str, results: Dict[str, Any]):
        """
        Save report sebagai JSON
        
        TUJUAN: Machine-readable format untuk automation
        - CI/CD pipeline bisa parse hasil
        - Integration dengan monitoring systems
        - Historical data analysis
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"validation_{scenario}_{timestamp}.json"
        filepath = self.logs_dir / filename
        
        # Add metadata
        json_report = {
            'metadata': {
                'scenario': scenario,
                'timestamp': datetime.now().isoformat(),
                'format_version': '1.0'
            },
            'results': results
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(json_report, f, indent=2)
        
        print(f"\nJSON report saved: {filepath}")
    
    def _save_html_report(self, scenario: str, results: Dict[str, Any]):
        """
        Save report sebagai HTML
        
        TUJUAN: Shareable report untuk stakeholders
        - Easy to share via email
        - Professional appearance
        - Include charts/visuals (future)
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"validation_{scenario}_{timestamp}.html"
        filepath = self.logs_dir / filename
        
        # Simple HTML template (could be enhanced)
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>EWS Validation Report - {scenario.upper()}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ background-color: #f0f0f0; padding: 20px; }}
        .success {{ color: green; }}
        .error {{ color: red; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>EWS Validation Report</h1>
        <p>Scenario: {scenario.upper()}</p>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <h2>Summary</h2>
    <table>
        <tr><th>Metric</th><th>Value</th></tr>
        <tr><td>Total Validations</td><td>{results.get('summary', {}).get('total_validations', 0)}</td></tr>
        <tr><td>Passed</td><td>{results.get('summary', {}).get('passed', 0)}</td></tr>
        <tr><td>Failed</td><td>{results.get('summary', {}).get('failed', 0)}</td></tr>
        <tr><td>Success Rate</td><td>{results.get('summary', {}).get('success_rate', 0):.1f}%</td></tr>
    </table>
    
    <h2>Detailed Results</h2>
    <table>
        <tr><th>Validation</th><th>Status</th><th>Timestamp</th></tr>
"""
        
        for validation in results.get('validations', []):
            status_class = "success" if validation['success'] else "error"
            status_text = "PASSED" if validation['success'] else "FAILED"
            html_content += f"""
        <tr>
            <td>{validation['name']}</td>
            <td class="{status_class}">{status_text}</td>
            <td>{validation.get('timestamp', 'N/A')}</td>
        </tr>
"""
        
        html_content += """
    </table>
</body>
</html>
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"\nHTML report saved: {filepath}")