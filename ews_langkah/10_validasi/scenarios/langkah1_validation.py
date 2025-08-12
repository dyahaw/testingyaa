#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LANGKAH 1 VALIDATION SCENARIO
Scenario-specific validator untuk LANGKAH 1 requirements

TUJUAN:
- Orchestrator khusus untuk validasi LANGKAH 1
- Menjalankan 3 validator core secara berurutan
- Mengumpulkan hasil dan membuat summary
- Memberikan verdict apakah siap untuk LANGKAH 2
"""

import sys
from pathlib import Path
from datetime import datetime  # ← PERBAIKAN: Tambah import datetime
from typing import List, Dict, Any

# Import core validators
sys.path.append(str(Path(__file__).parent.parent))
from core.structure_validator import StructureValidator
from core.config_validator import ConfigValidator  
from core.engine_compatibility_tester import BasicEngineTest

class Langkah1Validator:
    """
    Validator khusus untuk LANGKAH 1 requirements
    
    FUNGSI:
    - Menjalankan semua validasi yang diperlukan untuk LANGKAH 1
    - Mengumpulkan hasil dari setiap validator
    - Membuat summary dan menentukan overall success
    - Menyediakan data untuk reporter
    """
    
    def __init__(self, mode: str = 'testing'):
        self.mode = mode
        self.project_root = Path(__file__).parent.parent.parent
        self.results = {
            'scenario': 'langkah1',
            'mode': mode,
            'validations': [],
            'overall_success': False,
            'summary': {}
        }
    
    def run_validation(self) -> bool:
        """
        Jalankan semua validasi untuk LANGKAH 1
        
        FLOW:
        1. Structure Validation - Memastikan folder dan file ada
        2. Configuration Validation - Validasi isi konfigurasi
        3. Engine Compatibility - Test bahwa engine bisa baca config
        
        RETURN: bool - True jika semua validasi passed
        """
        
        validations = [
            ("Structure Validation", self._run_structure_validation),
            ("Configuration Validation", self._run_config_validation), 
            ("Engine Compatibility", self._run_engine_compatibility)
        ]
        
        overall_success = True
        
        for validation_name, validation_func in validations:
            print(f"\nRunning {validation_name}...")
            
            try:
                success = validation_func()
                
                self.results['validations'].append({
                    'name': validation_name,
                    'success': success,
                    'timestamp': str(datetime.now())  # ← FIXED: datetime sudah di-import
                })
                
                if success:
                    print(f"OK {validation_name} - PASSED")
                else:
                    print(f"ERROR {validation_name} - FAILED") 
                    overall_success = False
                    
            except Exception as e:
                print(f"ERROR {validation_name} crashed: {e}")
                self.results['validations'].append({
                    'name': validation_name,
                    'success': False,
                    'error': str(e),
                    'timestamp': str(datetime.now())  # ← FIXED: datetime sudah di-import
                })
                overall_success = False
        
        self.results['overall_success'] = overall_success
        self._generate_summary()
        
        return overall_success
    
    def _run_structure_validation(self) -> bool:
        """
        Run structure validation
        
        TUJUAN: Memastikan semua folder dan file yang diperlukan ada
        - Direktori struktur sesuai rencana implementasi
        - File konfigurasi ada dan readable
        - Data testing tersedia
        """
        validator = StructureValidator(self.project_root)
        return validator.run_validation()
    
    def _run_config_validation(self) -> bool:
        """
        Run configuration validation
        
        TUJUAN: Memvalidasi isi file konfigurasi secara detail
        - Environment config sections valid
        - Rules config format benar
        - Parameters JSON valid per check_type
        - Schema consistency
        """
        validator = ConfigValidator(self.project_root)
        return validator.run_validation()
        
    def _run_engine_compatibility(self) -> bool:
        """
        Run engine compatibility test
        
        TUJUAN: Test bahwa engine design compatible dengan konfigurasi
        - Configuration loading simulation
        - Rules parsing works
        - Parameters validation
        - Data path resolution
        """
        tester = BasicEngineTest(self.project_root)
        return tester.run_tests()
    
    def _generate_summary(self):
        """
        Generate validation summary
        
        TUJUAN: Membuat ringkasan statistik dari hasil validasi
        - Total validations run
        - Success/failure count  
        - Success rate percentage
        """
        passed = sum(1 for v in self.results['validations'] if v['success'])
        total = len(self.results['validations'])
        
        self.results['summary'] = {
            'total_validations': total,
            'passed': passed,
            'failed': total - passed,
            'success_rate': (passed / total * 100) if total > 0 else 0
        }
    
    def get_results(self) -> Dict[str, Any]:
        """Get validation results for reporter"""
        return self.results