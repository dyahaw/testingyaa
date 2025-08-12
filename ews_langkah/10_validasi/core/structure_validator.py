#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VALIDASI STRUKTUR LANGKAH 1 - EWS FASE 1
Memvalidasi struktur direktori dan file yang diperlukan sesuai Rencana Implementasi

Tujuan:
1. Memastikan semua direktori yang diperlukan ada
2. Memastikan semua file konfigurasi ada dan dapat dibaca
3. Memvalidasi struktur dasar sebelum development LANGKAH 2

Author: EWS Development Team  
Version: 1.0.0 (LANGKAH 1 Validation)
"""

import os
import sys
import json
import pandas as pd
import configparser
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

class StructureValidator:
    """Validator untuk struktur direktori dan file LANGKAH 1"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.validation_results = []
        self.errors = []
        self.warnings = []
        
        print("=" * 60)
        print("STRUKTUR VALIDATOR - LANGKAH 1")
        print("   Memvalidasi hasil implementasi Fase 1")
        print("=" * 60)
    
    def validate_directory_structure(self) -> bool:
        """Validasi struktur direktori sesuai rencana implementasi"""
        print("\nValidasi Struktur Direktori...")
        
        required_directories = [
            "01_config",
            "02_data_testing",
            "02_data_testing/dm_customer", 
            "02_data_testing/acl_datalake",
            "02_data_testing/prd_acl_datalake",
            "03_scripts",
            "03_scripts/ews_modules",
            "04_logs",
            "05_output",
            "06_database_migration",
            "07_reports", 
            "08_tests",
            "09_documentation"
        ]
        
        all_good = True
        
        for dir_name in required_directories:
            dir_path = self.project_root / dir_name
            if dir_path.exists() and dir_path.is_dir():
                print(f"OK {dir_name}")
                self.validation_results.append(f"PASS: Directory {dir_name} exists")
            else:
                print(f"ERROR {dir_name} - MISSING")
                self.errors.append(f"Missing required directory: {dir_name}")
                all_good = False
        
        return all_good
    
    def validate_config_files(self) -> bool:
        """Validasi keberadaan dan basic readability file konfigurasi"""
        print("\nValidasi File Konfigurasi...")
        
        config_files = {
            "01_config/environment_config_enhanced.ini": "ini",
            "01_config/ews_job_config.csv": "csv", 
            "01_config/ews_rules_config_enhanced.csv": "csv",
            "01_config/schemas_enhanced.json": "json"
        }
        
        all_good = True
        
        for file_path, file_type in config_files.items():
            full_path = self.project_root / file_path
            
            # Check existence
            if not full_path.exists():
                print(f"ERROR {file_path} - FILE NOT FOUND")
                self.errors.append(f"Missing config file: {file_path}")
                all_good = False
                continue
            
            # Check readability
            try:
                if file_type == "csv":
                    df = pd.read_csv(full_path)
                    print(f"OK {file_path} - {len(df)} rows")
                    self.validation_results.append(f"PASS: {file_path} readable ({len(df)} rows)")
                    
                elif file_type == "json":
                    with open(full_path, 'r') as f:
                        data = json.load(f)
                    print(f"OK {file_path} - valid JSON")
                    self.validation_results.append(f"PASS: {file_path} valid JSON")
                    
                elif file_type == "ini":
                    config = configparser.ConfigParser()
                    config.read(full_path)
                    sections = list(config.sections())
                    print(f"OK {file_path} - {len(sections)} sections")
                    self.validation_results.append(f"PASS: {file_path} readable ({len(sections)} sections)")
                    
            except Exception as e:
                print(f"ERROR {file_path} - READ ERROR: {str(e)}")
                self.errors.append(f"Cannot read {file_path}: {str(e)}")
                all_good = False
        
        return all_good
    
    def validate_data_testing_structure(self) -> bool:
        """Validasi struktur data testing sesuai schema"""
        print("\nValidasi Struktur Data Testing...")
        
        # Expected data files based on schema design
        expected_data_files = [
            "02_data_testing/dm_customer/customer_icons.csv",
            "02_data_testing/dm_customer/customer_dplk.csv", 
            "02_data_testing/acl_datalake/mart_dpk.csv",
            "02_data_testing/prd_acl_datalake/mart_customer_consent_all.csv"
        ]
        
        all_good = True
        
        for file_path in expected_data_files:
            full_path = self.project_root / file_path
            
            if full_path.exists():
                try:
                    df = pd.read_csv(full_path)
                    print(f"OK {file_path} - {len(df)} rows, {len(df.columns)} columns")
                    self.validation_results.append(f"PASS: Test data {file_path} available ({len(df)} rows)")
                except Exception as e:
                    print(f"WARNING {file_path} - READ WARNING: {str(e)}")
                    self.warnings.append(f"Test data read warning {file_path}: {str(e)}")
            else:
                print(f"WARNING {file_path} - NOT FOUND (will use existing data)")
                self.warnings.append(f"Test data not found: {file_path}")
        
        return all_good
    
    def validate_module_structure(self) -> bool:
        """Validasi struktur modul untuk LANGKAH 2"""
        print("\nValidasi Struktur Modul Python...")
        
        # Check ews_modules directory
        ews_modules_dir = self.project_root / "03_scripts/ews_modules"
        
        if not ews_modules_dir.exists():
            print(f"WARNING ews_modules directory not found - will be created in LANGKAH 2")
            self.warnings.append("ews_modules directory not found - normal for LANGKAH 1")
            return True
        
        # Expected module files for LANGKAH 2
        expected_modules = [
            "__init__.py",
            "configuration_manager.py",
            "rule_loader.py", 
            "data_reader.py",
            "rule_executor.py",
            "result_logger.py"
        ]
        
        modules_exist = 0
        for module_name in expected_modules:
            module_path = ews_modules_dir / module_name
            if module_path.exists():
                print(f"OK ews_modules/{module_name}")
                modules_exist += 1
            else:
                print(f"WARNING ews_modules/{module_name} - will be created in LANGKAH 2")
        
        if modules_exist > 0:
            self.validation_results.append(f"PASS: Found {modules_exist}/{len(expected_modules)} modules")
        else:
            self.warnings.append("No modules found - normal for LANGKAH 1")
        
        return True
    
    def check_file_permissions(self) -> bool:
        """Validasi permissions file untuk development"""
        print("\nValidasi File Permissions...")
        
        critical_files = [
            "01_config/environment_config_enhanced.ini",
            "01_config/ews_rules_config_enhanced.csv"
        ]
        
        all_good = True
        
        for file_path in critical_files:
            full_path = self.project_root / file_path
            
            if full_path.exists():
                # Check read permission
                if os.access(full_path, os.R_OK):
                    print(f"OK {file_path} - readable")
                else:
                    print(f"ERROR {file_path} - NOT READABLE")
                    self.errors.append(f"Cannot read {file_path} - check permissions")
                    all_good = False
                
                # Check write permission (needed for development)
                if os.access(full_path, os.W_OK):
                    print(f"OK {file_path} - writable")
                else:
                    print(f"WARNING {file_path} - NOT WRITABLE")
                    self.warnings.append(f"Cannot write {file_path} - may affect development")
        
        return all_good
    
    def print_summary(self):
        """Cetak ringkasan hasil validasi"""
        print("\n" + "=" * 60)
        print("RINGKASAN VALIDASI STRUKTUR")
        print("=" * 60)
        
        print(f"OK Validasi Berhasil: {len(self.validation_results)}")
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
        
        # Overall status
        if not self.errors:
            print(f"\nSTRUKTUR VALID - SIAP UNTUK LANGKAH 2!")
            return True
        else:
            print(f"\nSTRUKTUR TIDAK VALID - PERBAIKI ERROR DI ATAS!")
            return False
    
    def run_validation(self) -> bool:
        """Jalankan semua validasi struktur"""
        validations = [
            ("Direktori Struktur", self.validate_directory_structure),
            ("File Konfigurasi", self.validate_config_files),
            ("Data Testing", self.validate_data_testing_structure), 
            ("Modul Python", self.validate_module_structure),
            ("File Permissions", self.check_file_permissions)
        ]
        
        overall_success = True
        
        for validation_name, validation_func in validations:
            try:
                success = validation_func()
                if not success:
                    overall_success = False
            except Exception as e:
                print(f"ERROR dalam validasi {validation_name}: {e}")
                self.errors.append(f"Validation error in {validation_name}: {e}")
                overall_success = False
        
        # Print summary
        return self.print_summary()

def main():
    """Main function untuk menjalankan validasi struktur"""
    
    # Check if we're in the right directory
    if not (Path.cwd() / "01_config").exists():
        print("ERROR: Harus dijalankan dari root directory proyek")
        print("   Pastikan Anda berada di direktori ews_enhanced_system_fixed_improved/")
        return 1
    
    # Run validation
    validator = StructureValidator()
    success = validator.run_validation()
    
    # Save validation log
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = Path("04_logs") / f"structure_validation_{timestamp}.log"
    
    # Ensure logs directory exists
    log_file.parent.mkdir(exist_ok=True)
    
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(f"EWS Structure Validation Report\n")
        f.write(f"Generated: {datetime.now().isoformat()}\n")
        f.write(f"=" * 50 + "\n\n")
        
        f.write("VALIDATION RESULTS:\n")
        for result in validator.validation_results:
            f.write(f"{result}\n")
        
        f.write(f"\nWARNINGS ({len(validator.warnings)}):\n")
        for warning in validator.warnings:
            f.write(f"{warning}\n")
            
        f.write(f"\nERRORS ({len(validator.errors)}):\n")
        for error in validator.errors:
            f.write(f"{error}\n")
    
    print(f"\nValidation log saved: {log_file}")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())