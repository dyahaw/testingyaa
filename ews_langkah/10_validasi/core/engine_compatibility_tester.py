#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BASIC ENGINE TEST LANGKAH 1 - EWS FASE 1
Test dasar untuk memastikan konfigurasi bisa dibaca oleh engine

Tujuan:
1. Test pembacaan file konfigurasi oleh komponen engine
2. Validasi bahwa struktur konfigurasi compatible dengan engine design
3. Simulasi basic workflow tanpa processing data
4. Persiapan untuk LANGKAH 2 development

Note: Ini adalah placeholder test. Engine sebenarnya akan dibangun di LANGKAH 2

Author: EWS Development Team
Version: 1.0.0 (LANGKAH 1 Basic Test)
"""

import os
import sys
import json
import pandas as pd
import configparser
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

class BasicEngineTest:
    """Basic test untuk komponen engine yang akan dibangun di LANGKAH 2"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.test_results = []
        self.errors = []
        self.warnings = []
        
        print("=" * 60)
        print("BASIC ENGINE TEST - LANGKAH 1")
        print("   Test konfigurasi untuk engine development")
        print("=" * 60)
    
    def test_configuration_loading(self) -> bool:
        """Test pembacaan konfigurasi seperti yang akan dilakukan engine"""
        print("\nTest Configuration Loading...")
        
        try:
            # Test environment config loading
            env_config_path = self.project_root / "01_config/environment_config_enhanced.ini"
            config = configparser.ConfigParser()
            config.read(env_config_path)
            
            # Simulate engine configuration manager
            testing_config = config['testing']
            data_source_mode = testing_config.get('data_source_mode')
            data_path = testing_config.get('data_path', '02_data_testing/')
            
            print(f"OK Data source mode: {data_source_mode}")
            print(f"OK Data path: {data_path}")
            
            if data_source_mode != 'local_csv':
                self.warnings.append("Expected data_source_mode to be 'local_csv' for testing")
            
            self.test_results.append("PASS: Environment configuration loading")
            return True
            
        except Exception as e:
            print(f"ERROR Configuration loading error: {e}")
            self.errors.append(f"Configuration loading error: {e}")
            return False
    
    def test_rules_loading(self) -> bool:
        """Test pembacaan rules configuration"""
        print("\nTest Rules Loading...")
        
        try:
            # Load rules like engine would do
            rules_path = self.project_root / "01_config/ews_rules_config_enhanced.csv"
            rules_df = pd.read_csv(rules_path)
            
            print(f"OK Loaded {len(rules_df)} rules")
            
            # Test filtering like engine would do
            active_rules = rules_df[rules_df['is_active'].astype(str).str.upper() == 'TRUE']
            print(f"OK Found {len(active_rules)} active rules")
            
            # Test pipeline filtering
            consent_rules = active_rules[active_rules['pipeline_name'] == 'CONSENT_ALL']
            print(f"OK Found {len(consent_rules)} CONSENT_ALL rules")
            
            # Test stage filtering
            prereq_rules = consent_rules[consent_rules['check_stage'] == 'PREREQ']
            mart_rules = consent_rules[consent_rules['check_stage'] == 'MART']
            
            print(f"OK PREREQ rules: {len(prereq_rules)}")
            print(f"OK MART rules: {len(mart_rules)}")
            
            self.test_results.append(f"PASS: Rules loading and filtering ({len(active_rules)} active rules)")
            return True
            
        except Exception as e:
            print(f"ERROR Rules loading error: {e}")
            self.errors.append(f"Rules loading error: {e}")
            return False
    
    def test_parameters_parsing(self) -> bool:
        """Test parsing parameters_json seperti yang akan dilakukan engine"""
        print("\nTest Parameters JSON Parsing...")
        
        try:
            rules_path = self.project_root / "01_config/ews_rules_config_enhanced.csv"
            rules_df = pd.read_csv(rules_path)
            
            parsed_count = 0
            error_count = 0
            
            for idx, rule in rules_df.iterrows():
                rule_name = rule.get('rule_name', f'Rule {idx}')
                params_str = rule.get('parameters_json', '')
                
                if pd.notna(params_str) and params_str.strip():
                    try:
                        params = json.loads(params_str)
                        parsed_count += 1
                        
                        # Test specific parameter types
                        check_type = rule.get('check_type', '').upper()
                        
                        if check_type == 'DELTA':
                            if 'threshold_percent' in params and 'date_column' in params:
                                print(f"OK {rule_name}: DELTA params valid")
                            else:
                                self.warnings.append(f"{rule_name}: DELTA missing required parameters")
                        
                        elif check_type == 'NULL_CHECK':
                            if 'column_name' in params and 'max_null_count' in params:
                                print(f"OK {rule_name}: NULL_CHECK params valid")
                            else:
                                self.warnings.append(f"{rule_name}: NULL_CHECK missing required parameters")
                        
                        elif check_type == 'DUPLICATE_CHECK':
                            if 'key_columns' in params and 'max_duplicate_groups' in params:
                                print(f"OK {rule_name}: DUPLICATE_CHECK params valid")
                            else:
                                self.warnings.append(f"{rule_name}: DUPLICATE_CHECK missing required parameters")
                        
                        elif check_type == 'STATIC_VALUE':
                            if 'metric_expression' in params and 'expected_value' in params:
                                print(f"OK {rule_name}: STATIC_VALUE params valid")
                            else:
                                self.warnings.append(f"{rule_name}: STATIC_VALUE missing required parameters")
                        
                    except json.JSONDecodeError as e:
                        print(f"ERROR {rule_name}: JSON parse error")
                        error_count += 1
                        self.errors.append(f"JSON parse error in {rule_name}: {e}")
            
            print(f"OK Parsed {parsed_count} parameter sets successfully")
            
            if error_count == 0:
                self.test_results.append(f"PASS: Parameters parsing ({parsed_count} rules)")
                return True
            else:
                self.errors.append(f"Parameters parsing failed for {error_count} rules")
                return False
                
        except Exception as e:
            print(f"ERROR Parameters parsing error: {e}")
            self.errors.append(f"Parameters parsing error: {e}")
            return False
    
    def test_schema_integration(self) -> bool:
        """Test integrasi dengan schema definitions"""
        print("\nTest Schema Integration...")
        
        try:
            # Load schemas
            schemas_path = self.project_root / "01_config/schemas_enhanced.json"
            with open(schemas_path, 'r') as f:
                schemas_data = json.load(f)
            
            schemas = schemas_data.get('schemas', {})
            print(f"OK Loaded {len(schemas)} schema definitions")
            
            # Test schema lookup like engine would do
            rules_path = self.project_root / "01_config/ews_rules_config_enhanced.csv"
            rules_df = pd.read_csv(rules_path)
            
            schema_references = 0
            valid_references = 0
            
            for idx, rule in rules_df.iterrows():
                schema_name = rule.get('schema_name')
                table_name = rule.get('table_to_check')
                
                if pd.notna(schema_name) and pd.notna(table_name):
                    schema_references += 1
                    
                    # Test schema lookup
                    if schema_name in schemas:
                        schema_def = schemas[schema_name]
                        if 'tables' in schema_def and table_name in schema_def['tables']:
                            valid_references += 1
                            table_def = schema_def['tables'][table_name]
                            columns = table_def.get('columns', [])
                            print(f"OK {schema_name}.{table_name}: {len(columns)} columns")
            
            print(f"OK Schema references: {valid_references}/{schema_references} valid")
            
            if schema_references > 0:
                self.test_results.append(f"PASS: Schema integration ({valid_references}/{schema_references} valid)")
                return True
            else:
                self.warnings.append("No schema references found to test")
                return True
                
        except Exception as e:
            print(f"ERROR Schema integration error: {e}")
            self.errors.append(f"Schema integration error: {e}")
            return False
    
    def test_data_path_resolution(self) -> bool:
        """Test resolusi path data seperti yang akan dilakukan engine"""
        print("\nTest Data Path Resolution...")
        
        try:
            # Test data path construction like engine would do
            rules_path = self.project_root / "01_config/ews_rules_config_enhanced.csv"
            rules_df = pd.read_csv(rules_path)
            
            base_path = "02_data_testing"
            accessible_files = 0
            missing_files = 0
            
            for idx, rule in rules_df.iterrows():
                schema_name = rule.get('schema_name')
                table_name = rule.get('table_to_check')
                rule_name = rule.get('rule_name')
                
                if pd.notna(schema_name) and pd.notna(table_name):
                    # Construct file path like engine would do
                    file_path = self.project_root / base_path / schema_name / f"{table_name}.csv"
                    
                    if file_path.exists():
                        try:
                            # Test if file is readable
                            test_df = pd.read_csv(file_path)
                            accessible_files += 1
                            print(f"OK {schema_name}/{table_name}.csv: {len(test_df)} rows")
                        except Exception as e:
                            self.warnings.append(f"File readable but parse error: {file_path}")
                    else:
                        missing_files += 1
                        print(f"WARNING Missing: {schema_name}/{table_name}.csv")
                        self.warnings.append(f"Missing test data file: {schema_name}/{table_name}.csv")
            
            total_files = accessible_files + missing_files
            print(f"OK Data files: {accessible_files}/{total_files} accessible")
            
            if accessible_files > 0:
                self.test_results.append(f"PASS: Data path resolution ({accessible_files} files accessible)")
            else:
                self.warnings.append("No data files accessible - will use existing test data")
            
            return True
            
        except Exception as e:
            print(f"ERROR Data path resolution error: {e}")
            self.errors.append(f"Data path resolution error: {e}")
            return False
    
    def test_output_directory_setup(self) -> bool:
        """Test setup direktori output untuk engine"""
        print("\nTest Output Directory Setup...")
        
        try:
            # Test direktori yang akan digunakan engine
            required_dirs = [
                "04_logs",
                "05_output"
            ]
            
            for dir_name in required_dirs:
                dir_path = self.project_root / dir_name
                
                # Test directory exists
                if not dir_path.exists():
                    dir_path.mkdir(exist_ok=True)
                    print(f"OK Created directory: {dir_name}")
                else:
                    print(f"OK Directory exists: {dir_name}")
                
                # Test write permission
                test_file = dir_path / f"test_write_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tmp"
                try:
                    with open(test_file, 'w') as f:
                        f.write("test")
                    test_file.unlink()  # Delete test file
                    print(f"OK {dir_name}: writable")
                except Exception as e:
                    self.warnings.append(f"Directory {dir_name} not writable: {e}")
            
            self.test_results.append("PASS: Output directory setup")
            return True
            
        except Exception as e:
            print(f"ERROR Output directory setup error: {e}")
            self.errors.append(f"Output directory setup error: {e}")
            return False
    
    def simulate_engine_workflow(self) -> bool:
        """Simulasi basic workflow engine"""
        print("\nSimulate Basic Engine Workflow...")
        
        try:
            print("   Step 1: Load configuration... OK")
            print("   Step 2: Load rules for CONSENT_ALL PREREQ... OK")
            print("   Step 3: Parse parameters... OK")
            print("   Step 4: Resolve data paths... OK")
            print("   Step 5: [PLACEHOLDER] Execute rules... PENDING")
            print("   Step 6: [PLACEHOLDER] Log results... PENDING")
            print("   Step 7: [PLACEHOLDER] Send notifications... PENDING")
            
            print("\nOK Basic workflow simulation complete")
            print("PENDING Steps 5-7 will be implemented in LANGKAH 2")
            
            self.test_results.append("PASS: Basic engine workflow simulation")
            return True
            
        except Exception as e:
            print(f"ERROR Workflow simulation error: {e}")
            self.errors.append(f"Workflow simulation error: {e}")
            return False
    
    def print_summary(self):
        """Cetak ringkasan hasil test"""
        print("\n" + "=" * 60)
        print("RINGKASAN BASIC ENGINE TEST")
        print("=" * 60)
        
        print(f"OK Test Berhasil: {len(self.test_results)}")
        print(f"WARNING Peringatan: {len(self.warnings)}")
        print(f"ERROR Error: {len(self.errors)}")
        
        if self.errors:
            print(f"\nERROR YANG HARUS DIPERBAIKI:")
            for i, error in enumerate(self.errors, 1):
                print(f"   {i}. {error}")
        
        if self.warnings:
            print(f"\nWARNING:")
            for i, warning in enumerate(self.warnings, 1):
                print(f"   {i}. {warning}")
        
        # Engine readiness score
        total_tests = len(self.test_results) + len(self.errors)
        readiness_score = len(self.test_results) / total_tests * 100 if total_tests > 0 else 0
        
        print(f"\nEngine Readiness Score: {readiness_score:.1f}%")
        
        # Overall status
        if not self.errors:
            print(f"\nKONFIGURASI SIAP UNTUK ENGINE DEVELOPMENT!")
            print(f"Ready to proceed to LANGKAH 2: Engine Python Modular")
            return True
        else:
            print(f"\nKONFIGURASI BELUM SIAP - PERBAIKI ERROR DI ATAS!")
            return False
    
    def run_tests(self) -> bool:
        """Jalankan semua basic engine tests"""
        tests = [
            ("Configuration Loading", self.test_configuration_loading),
            ("Rules Loading", self.test_rules_loading),
            ("Parameters Parsing", self.test_parameters_parsing),
            ("Schema Integration", self.test_schema_integration),
            ("Data Path Resolution", self.test_data_path_resolution),
            ("Output Directory Setup", self.test_output_directory_setup),
            ("Engine Workflow Simulation", self.simulate_engine_workflow)
        ]
        
        overall_success = True
        
        for test_name, test_func in tests:
            try:
                success = test_func()
                if not success:
                    overall_success = False
            except Exception as e:
                print(f"ERROR dalam test {test_name}: {e}")
                self.errors.append(f"Test error in {test_name}: {e}")
                overall_success = False
        
        # Print summary
        return self.print_summary()

def main():
    """Main function untuk menjalankan basic engine test"""
    
    # Check if we're in the right directory
    if not (Path.cwd() / "01_config").exists():
        print("ERROR: Harus dijalankan dari root directory proyek")
        print("   Pastikan Anda berada di direktori ews_enhanced_system_fixed_improved/")
        return 1
    
    # Run tests
    tester = BasicEngineTest()
    success = tester.run_tests()
    
    # Save test log
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = Path("04_logs") / f"basic_engine_test_{timestamp}.log"
    
    # Ensure logs directory exists
    log_file.parent.mkdir(exist_ok=True)
    
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(f"EWS Basic Engine Test Report\n")
        f.write(f"Generated: {datetime.now().isoformat()}\n")
        f.write(f"=" * 50 + "\n\n")
        
        f.write("TEST RESULTS:\n")
        for result in tester.test_results:
            f.write(f"{result}\n")
        
        f.write(f"\nWARNINGS ({len(tester.warnings)}):\n")
        for warning in tester.warnings:
            f.write(f"{warning}\n")
            
        f.write(f"\nERRORS ({len(tester.errors)}):\n")
        for error in tester.errors:
            f.write(f"{error}\n")
        
        f.write(f"\n{'='*50}\n")
        f.write("NEXT STEPS:\n")
        if success:
            f.write("OK Configuration ready for LANGKAH 2 development\n")
            f.write("Ready to build ews_modules/ with modular architecture\n")
        else:
            f.write("ERROR Fix configuration errors before proceeding\n")
            f.write("Review and fix all ERROR items above\n")
    
    print(f"\nBasic engine test log saved: {log_file}")
    
    if success:
        print(f"\nNEXT STEPS:")
        print(f"   1. LANGKAH 1 complete - configuration validated")
        print(f"   2. Ready for LANGKAH 2: Engine Python Modular")
        print(f"   3. Start building 03_scripts/ews_modules/")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())