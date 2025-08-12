#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VALIDASI KONFIGURASI ENHANCED LANGKAH 1 - EWS FASE 1
Memvalidasi detail konfigurasi sesuai Rencana Implementasi

Tujuan:
1. Memvalidasi format dan content file konfigurasi
2. Memvalidasi parameters_json dalam rules config  
3. Memvalidasi konsistensi schema dengan data testing
4. Memvalidasi environment configuration

Author: EWS Development Team
Version: 1.0.0 (LANGKAH 1 Config Validation)
"""

import os
import sys
import json
import pandas as pd
import configparser
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import re

class ConfigValidator:
    """Validator untuk konfigurasi enhanced LANGKAH 1"""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.validation_results = []
        self.errors = []
        self.warnings = []
        
        # Definisi check_type yang didukung sesuai rencana implementasi
        self.supported_check_types = [
            'DELTA', 'NULL_CHECK', 'DUPLICATE_CHECK', 'STATIC_VALUE'
        ]
        
        # Parameter schema untuk setiap check_type
        self.parameter_schemas = {
            'DELTA': {
                'required': ['threshold_percent', 'date_column'],
                'optional': ['metric_expression', 'comparison_days', 'where_clause']
            },
            'NULL_CHECK': {
                'required': ['column_name', 'max_null_count'], 
                'optional': ['where_clause']
            },
            'DUPLICATE_CHECK': {
                'required': ['key_columns', 'max_duplicate_groups'],
                'optional': ['where_clause']
            },
            'STATIC_VALUE': {
                'required': ['metric_expression', 'expected_value'],
                'optional': ['tolerance_percent', 'where_clause']
            }
        }
        
        print("=" * 60)
        print("CONFIG VALIDATOR - LANGKAH 1")  
        print("   Validasi detail konfigurasi enhanced")
        print("=" * 60)
    
    def validate_environment_config(self) -> bool:
        """Validasi environment_config_enhanced.ini"""
        print("\nValidasi Environment Configuration...")
        
        config_file = self.project_root / "01_config/environment_config_enhanced.ini"
        
        if not config_file.exists():
            self.errors.append("environment_config_enhanced.ini not found")
            return False
        
        try:
            config = configparser.ConfigParser()
            config.read(config_file)
            
            # Required sections sesuai rencana implementasi
            required_sections = ['DEFAULT', 'testing', 'production', 'notification']
            
            for section in required_sections:
                if section not in config:
                    print(f"ERROR Missing section: {section}")
                    self.errors.append(f"Missing required section: {section}")
                    return False
                else:
                    print(f"OK Section: {section}")
            
            # Validate testing section
            testing_section = config['testing']
            if testing_section.get('data_source_mode') != 'local_csv':
                self.warnings.append("testing.data_source_mode should be 'local_csv'")
            
            # Validate production section  
            production_section = config['production']
            if production_section.get('data_source_mode') != 'production_db':
                self.warnings.append("production.data_source_mode should be 'production_db'")
            
            # Validate notification section
            notification_section = config['notification']
            required_notification_keys = ['enabled', 'smtp_server', 'sender_email']
            
            for key in required_notification_keys:
                if key not in notification_section:
                    self.warnings.append(f"notification.{key} not configured")
            
            print("OK Environment configuration valid")
            self.validation_results.append("PASS: Environment configuration structure valid")
            return True
            
        except Exception as e:
            print(f"ERROR Environment config error: {e}")
            self.errors.append(f"Environment config error: {e}")
            return False
    
    def validate_job_config(self) -> bool:
        """Validasi ews_job_config.csv"""
        print("\nValidasi Job Configuration...")
        
        config_file = self.project_root / "01_config/ews_job_config.csv"
        
        if not config_file.exists():
            self.errors.append("ews_job_config.csv not found")
            return False
        
        try:
            df = pd.read_csv(config_file)
            print(f"Found {len(df)} job configurations")
            
            # Required columns sesuai rencana implementasi
            required_columns = [
                'job_id', 'job_name', 'pipeline_name', 'department',
                'target_start_time', 'sla_time', 'description', 
                'is_active', 'owner_team'
            ]
            
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"ERROR Missing columns: {missing_columns}")
                self.errors.append(f"Missing columns in job config: {missing_columns}")
                return False
            
            # Validate data types and values
            for idx, row in df.iterrows():
                job_name = row.get('job_name', f'Row {idx}')
                
                # Check job_id is numeric
                if pd.isna(row['job_id']) or not isinstance(row['job_id'], (int, float)):
                    self.warnings.append(f"Job {job_name}: job_id should be numeric")
                
                # Check required fields are not null
                if pd.isna(row['job_name']) or pd.isna(row['pipeline_name']):
                    self.errors.append(f"Job {job_name}: job_name and pipeline_name are required")
                
                # Check boolean fields
                if pd.notna(row['is_active']) and row['is_active'] not in [True, False, 'TRUE', 'FALSE', 'true', 'false']:
                    self.warnings.append(f"Job {job_name}: is_active should be boolean")
            
            print("OK Job configuration valid")
            self.validation_results.append(f"PASS: Job configuration valid ({len(df)} jobs)")
            return True
            
        except Exception as e:
            print(f"ERROR Job config error: {e}")
            self.errors.append(f"Job config error: {e}")
            return False
    
    def validate_rules_config(self) -> bool:
        """Validasi ews_rules_config_enhanced.csv - core validation"""
        print("\nValidasi Rules Configuration...")
        
        config_file = self.project_root / "01_config/ews_rules_config_enhanced.csv"
        
        if not config_file.exists():
            self.errors.append("ews_rules_config_enhanced.csv not found")
            return False
        
        try:
            df = pd.read_csv(config_file)
            print(f"Found {len(df)} rules")
            
            # Required columns sesuai rencana implementasi
            required_columns = [
                'rule_id', 'rule_name', 'pipeline_name', 'check_stage',
                'schema_name', 'table_to_check', 'check_type', 
                'parameters_json', 'is_active'
            ]
            
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"ERROR Missing columns: {missing_columns}")
                self.errors.append(f"Missing columns in rules config: {missing_columns}")
                return False
            
            # Validate each rule
            all_rules_valid = True
            
            for idx, row in df.iterrows():
                rule_name = row.get('rule_name', f'Rule {idx}')
                
                # 1. Validate check_type
                check_type = row.get('check_type', '').upper()
                if check_type not in self.supported_check_types:
                    print(f"ERROR {rule_name}: Unsupported check_type '{check_type}'")
                    self.errors.append(f"Rule {rule_name}: Unsupported check_type '{check_type}'")
                    all_rules_valid = False
                    continue
                
                # 2. Validate check_stage
                check_stage = row.get('check_stage', '').upper()
                if check_stage not in ['PREREQ', 'MART']:
                    print(f"ERROR {rule_name}: Invalid check_stage '{check_stage}' (should be PREREQ or MART)")
                    self.errors.append(f"Rule {rule_name}: Invalid check_stage")
                    all_rules_valid = False
                
                # 3. Validate schema_name and table_to_check
                schema_name = row.get('schema_name')
                table_name = row.get('table_to_check')
                
                if pd.isna(schema_name) or pd.isna(table_name):
                    print(f"ERROR {rule_name}: schema_name and table_to_check are required")
                    self.errors.append(f"Rule {rule_name}: Missing schema_name or table_to_check")
                    all_rules_valid = False
                
                # 4. Validate parameters_json
                params_valid = self._validate_parameters_json(
                    rule_name, row.get('parameters_json', ''), check_type
                )
                if not params_valid:
                    all_rules_valid = False
                
                # 5. Validate is_active
                is_active = row.get('is_active')
                if pd.notna(is_active) and str(is_active).upper() not in ['TRUE', 'FALSE']:
                    self.warnings.append(f"Rule {rule_name}: is_active should be TRUE/FALSE")
                
                if all_rules_valid:
                    print(f"OK {rule_name} ({check_type})")
            
            if all_rules_valid:
                print("OK All rules configuration valid")
                self.validation_results.append(f"PASS: All {len(df)} rules valid")
                return True
            else:
                print("ERROR Some rules have configuration errors")
                return False
                
        except Exception as e:
            print(f"ERROR Rules config error: {e}")
            self.errors.append(f"Rules config error: {e}")
            return False
    
    def _validate_parameters_json(self, rule_name: str, params_str: str, check_type: str) -> bool:
        """Validasi parameters_json sesuai check_type"""
        
        if pd.isna(params_str) or params_str.strip() == '':
            self.errors.append(f"Rule {rule_name}: parameters_json is required")
            return False
        
        try:
            # Parse JSON
            params = json.loads(params_str)
            
            if check_type not in self.parameter_schemas:
                self.warnings.append(f"Rule {rule_name}: Unknown check_type for parameter validation")
                return True
            
            schema = self.parameter_schemas[check_type]
            
            # Check required parameters
            for required_param in schema['required']:
                if required_param not in params:
                    print(f"ERROR {rule_name}: Missing required parameter '{required_param}' for {check_type}")
                    self.errors.append(f"Rule {rule_name}: Missing required parameter '{required_param}'")
                    return False
            
            # Validate specific parameter types and values
            if check_type == 'DELTA':
                threshold = params.get('threshold_percent')
                if not isinstance(threshold, (int, float)) or threshold <= 0:
                    self.warnings.append(f"Rule {rule_name}: threshold_percent should be positive number")
                
                if 'comparison_days' in params:
                    days = params['comparison_days']
                    if not isinstance(days, int) or days <= 0:
                        self.warnings.append(f"Rule {rule_name}: comparison_days should be positive integer")
            
            elif check_type == 'NULL_CHECK':
                max_null = params.get('max_null_count')
                if not isinstance(max_null, int) or max_null < 0:
                    self.warnings.append(f"Rule {rule_name}: max_null_count should be non-negative integer")
            
            elif check_type == 'DUPLICATE_CHECK':
                key_columns = params.get('key_columns')
                if not isinstance(key_columns, list) or len(key_columns) == 0:
                    self.errors.append(f"Rule {rule_name}: key_columns should be non-empty list")
                    return False
                
                max_dup = params.get('max_duplicate_groups')
                if not isinstance(max_dup, int) or max_dup < 0:
                    self.warnings.append(f"Rule {rule_name}: max_duplicate_groups should be non-negative integer")
            
            elif check_type == 'STATIC_VALUE':
                expected_value = params.get('expected_value')
                if not isinstance(expected_value, (int, float)):
                    self.warnings.append(f"Rule {rule_name}: expected_value should be number")
                
                if 'tolerance_percent' in params:
                    tolerance = params['tolerance_percent']
                    if not isinstance(tolerance, (int, float)) or tolerance < 0:
                        self.warnings.append(f"Rule {rule_name}: tolerance_percent should be non-negative number")
            
            return True
            
        except json.JSONDecodeError as e:
            print(f"ERROR {rule_name}: Invalid JSON in parameters_json")
            self.errors.append(f"Rule {rule_name}: Invalid JSON in parameters_json: {str(e)}")
            return False
    
    def validate_schemas_config(self) -> bool:
        """Validasi schemas_enhanced.json"""
        print("\nValidasi Schemas Configuration...")
        
        config_file = self.project_root / "01_config/schemas_enhanced.json"
        
        if not config_file.exists():
            self.errors.append("schemas_enhanced.json not found")
            return False
        
        try:
            with open(config_file, 'r') as f:
                schemas_data = json.load(f)
            
            # Check required top-level keys
            if 'metadata' not in schemas_data:
                self.warnings.append("schemas_enhanced.json missing metadata section")
            
            if 'schemas' not in schemas_data:
                self.errors.append("schemas_enhanced.json missing schemas section")
                return False
            
            schemas = schemas_data['schemas']
            print(f"Found {len(schemas)} schema definitions")
            
            # Validate each schema
            for schema_name, schema_def in schemas.items():
                if 'tables' in schema_def:
                    tables = schema_def['tables']
                    print(f"OK Schema {schema_name}: {len(tables)} tables")
                    
                    for table_name, table_def in tables.items():
                        if 'columns' not in table_def:
                            self.warnings.append(f"Table {schema_name}.{table_name} missing columns definition")
                        else:
                            columns = table_def['columns']
                            print(f"  OK Table {table_name}: {len(columns)} columns")
                else:
                    self.warnings.append(f"Schema {schema_name} missing tables definition")
            
            print("OK Schemas configuration valid")
            self.validation_results.append(f"PASS: Schemas configuration valid ({len(schemas)} schemas)")
            return True
            
        except Exception as e:
            print(f"ERROR Schemas config error: {e}")
            self.errors.append(f"Schemas config error: {e}")
            return False
    
    def validate_cross_references(self) -> bool:
        """Validasi konsistensi antar file konfigurasi"""
        print("\nValidasi Cross-Reference Consistency...")
        
        try:
            # Load all config files
            rules_df = pd.read_csv(self.project_root / "01_config/ews_rules_config_enhanced.csv")
            
            with open(self.project_root / "01_config/schemas_enhanced.json", 'r') as f:
                schemas_data = json.load(f)
            
            schemas = schemas_data.get('schemas', {})
            
            # Check if all schema_name.table_to_check in rules exist in schemas
            missing_references = []
            
            for idx, rule in rules_df.iterrows():
                schema_name = rule.get('schema_name')
                table_name = rule.get('table_to_check')
                rule_name = rule.get('rule_name')
                
                if pd.notna(schema_name) and pd.notna(table_name):
                    if schema_name in schemas:
                        schema_def = schemas[schema_name]
                        if 'tables' in schema_def:
                            tables = schema_def['tables']
                            if table_name not in tables:
                                missing_references.append(f"Rule {rule_name}: table {schema_name}.{table_name} not found in schemas")
                        else:
                            missing_references.append(f"Rule {rule_name}: schema {schema_name} has no tables definition")
                    else:
                        missing_references.append(f"Rule {rule_name}: schema {schema_name} not found")
            
            if missing_references:
                print(f"WARNING Found {len(missing_references)} missing schema references:")
                for ref in missing_references:
                    print(f"   - {ref}")
                    self.warnings.extend(missing_references)
            else:
                print("OK All schema references valid")
                self.validation_results.append("PASS: All schema references consistent")
            
            return True
            
        except Exception as e:
            print(f"ERROR Cross-reference validation error: {e}")
            self.errors.append(f"Cross-reference validation error: {e}")
            return False
    
    def print_summary(self):
        """Cetak ringkasan hasil validasi"""
        print("\n" + "=" * 60)
        print("RINGKASAN VALIDASI KONFIGURASI")
        print("=" * 60)
        
        print(f"OK Validasi Berhasil: {len(self.validation_results)}")
        print(f"WARNING Peringatan: {len(self.warnings)}")
        print(f"ERROR Error: {len(self.errors)}")
        
        if self.errors:
            print(f"\nERROR YANG HARUS DIPERBAIKI:")
            for i, error in enumerate(self.errors, 1):
                print(f"   {i}. {error}")
        
        if self.warnings:
            print(f"\nWARNING (bisa diabaikan):")
            for i, warning in enumerate(self.warnings, 1):
                print(f"   {i}. {warning}")
        
        # Configuration quality score
        total_checks = len(self.validation_results) + len(self.warnings) + len(self.errors)
        success_rate = len(self.validation_results) / total_checks * 100 if total_checks > 0 else 0
        
        print(f"\nConfiguration Quality Score: {success_rate:.1f}%")
        
        # Overall status
        if not self.errors:
            print(f"\nKONFIGURASI VALID - SIAP UNTUK LANGKAH 2!")
            return True
        else:
            print(f"\nKONFIGURASI TIDAK VALID - PERBAIKI ERROR DI ATAS!")
            return False
    
    def run_validation(self) -> bool:
        """Jalankan semua validasi konfigurasi"""
        validations = [
            ("Environment Config", self.validate_environment_config),
            ("Job Config", self.validate_job_config),
            ("Rules Config", self.validate_rules_config),
            ("Schemas Config", self.validate_schemas_config),
            ("Cross References", self.validate_cross_references)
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
    """Main function untuk menjalankan validasi konfigurasi"""
    
    # Check if we're in the right directory
    if not (Path.cwd() / "01_config").exists():
        print("ERROR: Harus dijalankan dari root directory proyek")
        print("   Pastikan Anda berada di direktori ews_enhanced_system_fixed_improved/")
        return 1
    
    # Run validation
    validator = ConfigValidator()
    success = validator.run_validation()
    
    # Save validation log
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = Path("04_logs") / f"config_validation_{timestamp}.log"
    
    # Ensure logs directory exists
    log_file.parent.mkdir(exist_ok=True)
    
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(f"EWS Configuration Validation Report\n")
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
    
    print(f"\nConfiguration validation log saved: {log_file}")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())