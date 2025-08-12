#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EWS VALIDATION ENTRY POINT
Unified entry point untuk semua scenario validasi

TUJUAN:
- Single entry point untuk semua jenis validasi
- Route ke validator yang sesuai berdasarkan scenario
- Handle command line arguments
- Generate reports dalam berbagai format

USAGE:
    python 10_validasi/run_all_validations.py --scenario=langkah1
    python 10_validasi/run_all_validations.py --scenario=langkah2  
    python 10_validasi/run_all_validations.py --scenario=pre_deployment
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime

# Add validation modules to path
sys.path.append(str(Path(__file__).parent))

from scenarios.langkah1_validation import Langkah1Validator
from core.validation_reporter import ValidationReporter

def main():
    """
    Main entry point
    
    FLOW:
    1. Parse command line arguments
    2. Route ke validator yang sesuai
    3. Run validation
    4. Generate report
    5. Return appropriate exit code
    """
    parser = argparse.ArgumentParser(description="EWS Validation Suite")
    parser.add_argument("--scenario", required=True, 
                       choices=['langkah1', 'langkah2', 'pre_deployment', 'health_check'],
                       help="Validation scenario to run")
    parser.add_argument("--mode", default='testing',
                       choices=['testing', 'production'],  
                       help="Environment mode")
    parser.add_argument("--output-format", default='console',
                       choices=['console', 'json', 'html'],
                       help="Output format")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print(f"EWS VALIDATION SUITE - {args.scenario.upper()}")
    print(f"Mode: {args.mode}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Route ke validator yang sesuai berdasarkan scenario
    if args.scenario == 'langkah1':
        validator = Langkah1Validator(mode=args.mode)
        success = validator.run_validation()
    elif args.scenario == 'langkah2':
        print("ERROR: Scenario 'langkah2' belum diimplementasikan")
        print("Will be implemented in LANGKAH 2 development phase")
        return 1
    elif args.scenario == 'pre_deployment':
        print("ERROR: Scenario 'pre_deployment' belum diimplementasikan")
        print("Will be implemented for production deployment")
        return 1
    elif args.scenario == 'health_check':
        print("ERROR: Scenario 'health_check' belum diimplementasikan") 
        print("Will be implemented for production monitoring")
        return 1
    else:
        print(f"ERROR: Unknown scenario '{args.scenario}'")
        return 1
    
    # Generate report menggunakan ValidationReporter
    reporter = ValidationReporter()
    reporter.generate_report(
        scenario=args.scenario,
        results=validator.get_results(),
        format=args.output_format
    )
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())