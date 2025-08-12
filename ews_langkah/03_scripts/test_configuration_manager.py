#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test ConfigurationManager - LANGKAH 2A
Comprehensive testing for ConfigurationManager module

TESTING STRATEGY:
1. Test with existing configuration from LANGKAH 1
2. Validate all methods work correctly
3. Test both local_csv and production_db mode detection
4. Verify path construction and schema loading

Author: EWS Development Team
Version: 2.0.0 (LANGKAH 2A Testing)
"""

import sys
import os
from pathlib import Path

# Add current directory to path for importing ews_modules
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import our module
try:
    from ews_modules.configuration_manager import ConfigurationManager
except ImportError as e:
    print(f"ERROR: Cannot import ConfigurationManager: {e}")
    print("Make sure you're running this from the correct directory")
    print("Expected structure: 03_scripts/ews_modules/configuration_manager.py")
    sys.exit(1)

def test_basic_initialization():
    """Test 1: Basic initialization"""
    print("\n" + "="*60)
    print("TEST 1: Basic ConfigurationManager Initialization")
    print("="*60)
    
    try:
        config = ConfigurationManager()
        print("✓ ConfigurationManager initialized successfully")
        
        # Check basic properties
        print(f"✓ Environment: {config.environment}")
        print(f"✓ Data source mode: {config.data_source_mode}")
        print(f"✓ Project root: {config.project_root}")
        
        return True, config
    
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return False, None

def test_configuration_validation(config):
    """Test 2: Configuration validation"""
    print("\n" + "="*60)
    print("TEST 2: Configuration Validation")
    print("="*60)
    
    try:
        is_valid = config.validate_configuration()
        
        if is_valid:
            print("✓ Configuration validation passed")
        else:
            print("✗ Configuration validation failed")
        
        return is_valid
    
    except Exception as e:
        print(f"✗ Validation test failed: {e}")
        return False

def test_mode_detection(config):
    """Test 3: Mode detection methods"""
    print("\n" + "="*60)
    print("TEST 3: Mode Detection Methods")
    print("="*60)
    
    try:
        print(f"✓ is_testing_mode(): {config.is_testing_mode()}")
        print(f"✓ is_production_mode(): {config.is_production_mode()}")
        print(f"✓ is_csv_mode(): {config.is_csv_mode()}")
        print(f"✓ is_database_mode(): {config.is_database_mode()}")
        
        # Verify logical consistency
        if config.is_testing_mode() and config.is_production_mode():
            print("✗ ERROR: Cannot be both testing and production mode")
            return False
        
        if config.is_csv_mode() and config.is_database_mode():
            print("✗ ERROR: Cannot be both CSV and database mode")
            return False
        
        print("✓ Mode detection logical consistency verified")
        return True
    
    except Exception as e:
        print(f"✗ Mode detection test failed: {e}")
        return False

def test_path_construction(config):
    """Test 4: Path construction methods"""
    print("\n" + "="*60)
    print("TEST 4: Path Construction Methods")
    print("="*60)
    
    if not config.is_csv_mode():
        print("⚠ Skipping path tests - not in CSV mode")
        return True
    
    try:
        # Test data file path construction
        data_path = config.get_data_file_path("dm_customer", "customer_icons")
        print(f"✓ Data file path: {data_path}")
        
        # Check if the path makes sense
        expected_parts = ["02_data_testing", "dm_customer", "customer_icons.csv"]
        path_str = str(data_path)
        
        for part in expected_parts:
            if part not in path_str:
                print(f"✗ Expected '{part}' in path: {path_str}")
                return False
        
        # Test log file path
        log_path = config.get_log_file_path("test_log")
        print(f"✓ Log file path: {log_path}")
        
        # Test output file path
        output_path = config.get_output_file_path("test_report")
        print(f"✓ Output file path: {output_path}")
        
        return True
    
    except Exception as e:
        print(f"✗ Path construction test failed: {e}")
        return False

def test_schema_loading(config):
    """Test 5: Schema loading and access"""
    print("\n" + "="*60)
    print("TEST 5: Schema Loading and Access")
    print("="*60)
    
    try:
        # Check if schemas were loaded
        print(f"✓ Loaded schemas: {list(config.schemas.keys())}")
        
        if not config.schemas:
            print("⚠ No schemas loaded - this may be expected")
            return True
        
        # Test schema access for a known table
        schema = config.get_table_schema("dm_customer", "customer_icons")
        
        if schema:
            print("✓ Successfully retrieved table schema")
            columns = schema.get('columns', [])
            print(f"✓ Table has {len(columns)} columns")
            
            # Print first few columns for verification
            for i, col in enumerate(columns[:3]):
                col_name = col.get('name', 'Unknown')
                col_type = col.get('type', 'Unknown')
                print(f"   Column {i+1}: {col_name} ({col_type})")
        else:
            print("⚠ No schema found for dm_customer.customer_icons")
        
        return True
    
    except Exception as e:
        print(f"✗ Schema loading test failed: {e}")
        return False

def test_configuration_access(config):
    """Test 6: Configuration value access"""
    print("\n" + "="*60)
    print("TEST 6: Configuration Value Access")
    print("="*60)
    
    try:
        # Test getting configuration sections
        default_section = config.get_config_section('DEFAULT')
        print(f"✓ DEFAULT section has {len(default_section)} keys")
        
        # Test getting specific values
        if config.is_testing_mode():
            test_section = config.get_config_section('testing')
            print(f"✓ Testing section has {len(test_section)} keys")
            
            # Test specific value access
            data_source_mode = config.get_config_value('testing', 'data_source_mode', 'unknown')
            print(f"✓ Data source mode from config: {data_source_mode}")
        
        # Test non-existent value with default
        non_existent = config.get_config_value('nonexistent', 'key', 'default_value')
        print(f"✓ Non-existent key returned default: {non_existent}")
        
        return True
    
    except Exception as e:
        print(f"✗ Configuration access test failed: {e}")
        return False

def test_full_table_name_construction(config):
    """Test 7: Full table name construction"""
    print("\n" + "="*60)
    print("TEST 7: Full Table Name Construction")
    print("="*60)
    
    try:
        # Test table name construction
        full_name = config.get_full_table_name("dm_customer", "customer_icons")
        print(f"✓ Full table name: {full_name}")
        
        # Verify format based on mode
        if config.is_csv_mode():
            expected = "customer_icons"
            if full_name != expected:
                print(f"✗ Expected '{expected}' but got '{full_name}'")
                return False
        else:
            expected = "dm_customer.customer_icons"
            if full_name != expected:
                print(f"✗ Expected '{expected}' but got '{full_name}'")
                return False
        
        print("✓ Table name format is correct for current mode")
        return True
    
    except Exception as e:
        print(f"✗ Full table name test failed: {e}")
        return False

def run_all_tests():
    """Run all ConfigurationManager tests"""
    print("STARTING CONFIGURATIONMANAGER COMPREHENSIVE TESTS")
    print("=" * 80)
    
    # Test 1: Basic initialization
    success, config = test_basic_initialization()
    if not success:
        print("\n❌ CRITICAL: Basic initialization failed. Cannot continue.")
        return False
    
    # Store test results
    test_results = []
    
    # Run all tests
    tests = [
        ("Configuration Validation", lambda: test_configuration_validation(config)),
        ("Mode Detection", lambda: test_mode_detection(config)),
        ("Path Construction", lambda: test_path_construction(config)),
        ("Schema Loading", lambda: test_schema_loading(config)),
        ("Configuration Access", lambda: test_configuration_access(config)),
        ("Table Name Construction", lambda: test_full_table_name_construction(config))
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            test_results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} crashed: {e}")
            test_results.append((test_name, False))
    
    # Print final summary
    print("\n" + "="*80)
    print("FINAL TEST SUMMARY")
    print("="*80)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
        if result:
            passed += 1
    
    print(f"\nRESULT: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! ConfigurationManager is ready for LANGKAH 2B")
        config.print_configuration_summary()
        return True
    else:
        print("❌ Some tests failed. Please review and fix issues.")
        return False

def main():
    """Main test runner"""
    print("ConfigurationManager Test Suite - LANGKAH 2A")
    print("Testing with existing configuration from LANGKAH 1")
    print("")
    
    # Check if we're in the right directory
    expected_files = [
        "01_config/environment_config_enhanced.ini",
        "01_config/ews_rules_config_enhanced.csv",
        "01_config/schemas_enhanced.json"
    ]
    
    missing_files = []
    for file_path in expected_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ ERROR: Missing required configuration files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nPlease run this test from the ews_langkah root directory")
        print("where LANGKAH 1 configuration files are present.")
        return 1
    
    # Run all tests
    success = run_all_tests()
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())