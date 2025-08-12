#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ConfigurationManager - LANGKAH 2A
Clean and Simple Configuration Management for EWS Engine

DESIGN PRINCIPLES:
1. Single source of truth dari environment_config_enhanced.ini
2. Dual-mode support (local_csv vs production_db)
3. NO credential management - production akan menggunakan Kerberos
4. NO database_mappings.json dependency - aturan CSV adalah satu-satunya sumber kebenaran
5. Clean separation of concerns

Author: EWS Development Team
Version: 2.0.0 (LANGKAH 2A - Clean Foundation)
"""

import os
import json
import configparser
from pathlib import Path
from typing import Dict, Optional, Any, Union
from datetime import datetime

class ConfigurationManager:
    """
    Clean and simple configuration manager
    
    RESPONSIBILITIES:
    - Read environment_config_enhanced.ini
    - Determine execution mode (local_csv or production_db)
    - Provide configuration paths
    - Load schemas from schemas_enhanced.json
    
    NOT RESPONSIBLE FOR:
    - Database credentials (will use Kerberos in production)
    - Complex table mappings (rules CSV is single source of truth)
    """
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.config = configparser.ConfigParser()
        self.schemas = {}
        
        # Load environment configuration
        self._load_environment_config()
        
        # Determine execution mode from config
        self._determine_execution_mode()
        
        # Setup paths based on mode
        self._setup_paths()
        
        # Load schemas for data validation
        self._load_schemas()
        
        print(f"ConfigurationManager initialized:")
        print(f"   Mode: {self.data_source_mode}")
        print(f"   Environment: {self.environment}")
        print(f"   Project root: {self.project_root}")
    
    def _load_environment_config(self):
        """Load environment configuration from INI file"""
        config_file = self.project_root / "01_config/environment_config_enhanced.ini"
        
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        
        self.config.read(config_file)
        print(f"OK Loaded configuration from: {config_file}")
    
    def _determine_execution_mode(self):
        """Determine execution mode from configuration"""
        # Check if we have testing section and it's configured for local_csv
        if 'testing' in self.config:
            testing_config = self.config['testing']
            data_source_mode = testing_config.get('data_source_mode', 'local_csv')
            
            if data_source_mode == 'local_csv':
                self.environment = 'testing'
                self.data_source_mode = 'local_csv'
                return
        
        # Check if we have production section
        if 'production' in self.config:
            production_config = self.config['production']
            data_source_mode = production_config.get('data_source_mode', 'production_db')
            
            if data_source_mode == 'production_db':
                self.environment = 'production'
                self.data_source_mode = 'production_db'
                return
        
        # Default fallback to testing mode
        self.environment = 'testing'
        self.data_source_mode = 'local_csv'
        print(f"WARNING: Using default mode: {self.data_source_mode}")
    
    def _setup_paths(self):
        """Setup file paths based on execution mode"""
        if self.data_source_mode == 'local_csv':
            # Testing mode - use local CSV files
            self.data_path = self.project_root / "02_data_testing"
            self.logs_path = self.project_root / "04_logs"
            self.output_path = self.project_root / "05_output"
            
            # Configuration files
            self.job_config_file = self.project_root / "01_config/ews_job_config.csv"
            self.rules_config_file = self.project_root / "01_config/ews_rules_config_enhanced.csv"
            self.schemas_file = self.project_root / "01_config/schemas_enhanced.json"
            
            # Ensure directories exist
            for path in [self.data_path, self.logs_path, self.output_path]:
                path.mkdir(exist_ok=True)
            
            print(f"OK Local CSV mode - data path: {self.data_path}")
            
        else:
            # Production mode - will use database connections
            # These will be used in LANGKAH 2B
            self.job_config_table = "EWS_JOB_CONFIG"
            self.rules_config_table = "EWS_RULES_CONFIG"
            self.run_history_table = "EWS_RUN_HISTORY"
            self.dashboard_table = "DASH_MNTR_JOB_1"
            
            print(f"OK Production DB mode - will use database tables")
    
    def _load_schemas(self):
        """Load table schemas from schemas_enhanced.json"""
        if self.data_source_mode == 'local_csv':
            try:
                with open(self.schemas_file, 'r') as f:
                    schemas_data = json.load(f)
                
                self.schemas = schemas_data.get('schemas', {})
                print(f"OK Loaded {len(self.schemas)} schema definitions")
                
                # Print available schemas for debugging
                for schema_name, schema_def in self.schemas.items():
                    tables = schema_def.get('tables', {})
                    print(f"   Schema {schema_name}: {len(tables)} tables")
                    
            except Exception as e:
                print(f"WARNING: Could not load schemas: {e}")
                self.schemas = {}
        else:
            # In production mode, schemas will be handled differently
            print("OK Production mode - schemas will be loaded from database metadata")
    
    # ============================================================================
    # CONFIGURATION ACCESS METHODS
    # ============================================================================
    
    def is_testing_mode(self) -> bool:
        """Check if running in testing mode"""
        return self.environment == 'testing'
    
    def is_production_mode(self) -> bool:
        """Check if running in production mode"""
        return self.environment == 'production'
    
    def is_csv_mode(self) -> bool:
        """Check if using CSV data source"""
        return self.data_source_mode == 'local_csv'
    
    def is_database_mode(self) -> bool:
        """Check if using database data source"""
        return self.data_source_mode == 'production_db'
    
    def get_config_section(self, section_name: str) -> Dict[str, Any]:
        """Get configuration section as dictionary"""
        if section_name not in self.config:
            return {}
        
        return dict(self.config[section_name])
    
    def get_config_value(self, section: str, key: str, default: Any = None) -> Any:
        """Get specific configuration value"""
        try:
            return self.config.get(section, key, fallback=default)
        except:
            return default
    
    # ============================================================================
    # PATH AND FILE ACCESS METHODS
    # ============================================================================
    
    def get_data_file_path(self, schema_name: str, table_name: str) -> Path:
        """
        Get path to CSV data file
        
        IMPORTANT: Uses schema_name from rules to construct file path
        NO dependency on database_mappings.json
        """
        if not self.is_csv_mode():
            raise ValueError("get_data_file_path only available in CSV mode")
        
        file_path = self.data_path / schema_name / f"{table_name}.csv"
        return file_path
    
    def get_table_schema(self, schema_name: str, table_name: str) -> Optional[Dict]:
        """Get table schema definition"""
        if schema_name in self.schemas:
            schema_def = self.schemas[schema_name]
            if 'tables' in schema_def and table_name in schema_def['tables']:
                return schema_def['tables'][table_name]
        
        return None
    
    def get_full_table_name(self, schema_name: str, table_name: str) -> str:
        """
        Get full table name for database operations
        
        DESIGN: Uses schema_name from rules directly
        NO complex mapping logic needed
        """
        if self.is_csv_mode():
            # In CSV mode, return just table name for clarity
            return table_name
        else:
            # In production mode, return schema.table format
            return f"{schema_name}.{table_name}"
    
    # ============================================================================
    # LOGGING AND OUTPUT METHODS
    # ============================================================================
    
    def get_log_file_path(self, log_name: str) -> Path:
        """Get path for log file"""
        if not self.is_csv_mode():
            raise ValueError("get_log_file_path only available in CSV mode")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.logs_path / f"{log_name}_{timestamp}.csv"
        return log_file
    
    def get_output_file_path(self, output_name: str) -> Path:
        """Get path for output file"""
        if not self.is_csv_mode():
            raise ValueError("get_output_file_path only available in CSV mode")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.output_path / f"{output_name}_{timestamp}.html"
        return output_file
    
    # ============================================================================
    # VALIDATION METHODS
    # ============================================================================
    
    def validate_configuration(self) -> bool:
        """Validate configuration completeness"""
        errors = []
        
        # Check required sections
        required_sections = ['DEFAULT']
        if self.environment == 'testing':
            required_sections.append('testing')
        elif self.environment == 'production':
            required_sections.append('production')
        
        for section in required_sections:
            if section not in self.config:
                errors.append(f"Missing required section: {section}")
        
        # Check file existence in CSV mode
        if self.is_csv_mode():
            required_files = [
                self.job_config_file,
                self.rules_config_file,
                self.schemas_file
            ]
            
            for file_path in required_files:
                if not file_path.exists():
                    errors.append(f"Missing required file: {file_path}")
        
        if errors:
            print("CONFIGURATION VALIDATION ERRORS:")
            for error in errors:
                print(f"   ERROR: {error}")
            return False
        else:
            print("OK Configuration validation passed")
            return True
    
    def print_configuration_summary(self):
        """Print summary of current configuration"""
        print("\n" + "="*50)
        print("CONFIGURATION SUMMARY")
        print("="*50)
        print(f"Environment: {self.environment}")
        print(f"Data Source Mode: {self.data_source_mode}")
        print(f"Project Root: {self.project_root}")
        
        if self.is_csv_mode():
            print(f"Data Path: {self.data_path}")
            print(f"Logs Path: {self.logs_path}")
            print(f"Output Path: {self.output_path}")
            print(f"Available Schemas: {list(self.schemas.keys())}")
        else:
            print("Database Tables:")
            print(f"   Job Config: {self.job_config_table}")
            print(f"   Rules Config: {self.rules_config_table}")
            print(f"   Run History: {self.run_history_table}")
            print(f"   Dashboard: {self.dashboard_table}")
        
        print("="*50)

# ============================================================================
# USAGE EXAMPLE AND TESTING
# ============================================================================

def main():
    """Example usage of ConfigurationManager"""
    try:
        # Initialize configuration manager
        config = ConfigurationManager()
        
        # Validate configuration
        is_valid = config.validate_configuration()
        
        if is_valid:
            # Print configuration summary
            config.print_configuration_summary()
            
            # Test some methods
            print("\nTesting configuration methods:")
            print(f"Is testing mode: {config.is_testing_mode()}")
            print(f"Is CSV mode: {config.is_csv_mode()}")
            
            if config.is_csv_mode():
                # Test path construction
                data_path = config.get_data_file_path("dm_customer", "customer_icons")
                print(f"Sample data path: {data_path}")
                
                # Test schema access
                schema = config.get_table_schema("dm_customer", "customer_icons")
                if schema:
                    columns = schema.get('columns', [])
                    print(f"Schema columns: {len(columns)} columns")
                
                # Test log path
                log_path = config.get_log_file_path("ews_execution_history")
                print(f"Log file path: {log_path}")
        
        print("\nConfigurationManager test completed successfully!")
        return True
        
    except Exception as e:
        print(f"ERROR in ConfigurationManager test: {e}")
        return False

if __name__ == "__main__":
    main()