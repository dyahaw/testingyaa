#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EWS Modules Package - LANGKAH 2A
Modular EWS Engine Components

ARCHITECTURE:
- ConfigurationManager: Configuration and path management
- RuleLoader: Rule loading and filtering  
- DataReader: Data reading abstraction (CSV/Database)
- RuleExecutor: Rule execution engine
- ResultLogger: Result logging and reporting

VERSION: 2.0.0 (LANGKAH 2A)
"""

__version__ = "2.0.0"
__author__ = "EWS Development Team"

# Import core modules for easy access
from .configuration_manager import ConfigurationManager

# Version info
VERSION_INFO = {
    'version': __version__,
    'phase': 'LANGKAH 2A',
    'focus': 'Local CSV Mode Foundation',
    'author': __author__
}

def print_version_info():
    """Print version and phase information"""
    print(f"EWS Modules v{VERSION_INFO['version']}")
    print(f"Phase: {VERSION_INFO['phase']}")
    print(f"Focus: {VERSION_INFO['focus']}")
    print(f"Author: {VERSION_INFO['author']}")

# Module availability check
def check_module_availability():
    """Check which modules are available"""
    available_modules = []
    missing_modules = []
    
    modules_to_check = [
        'configuration_manager',
        'rule_loader', 
        'data_reader',
        'rule_executor',
        'result_logger'
    ]
    
    for module_name in modules_to_check:
        try:
            __import__(f'ews_modules.{module_name}')
            available_modules.append(module_name)
        except ImportError:
            missing_modules.append(module_name)
    
    print(f"Available modules: {available_modules}")
    if missing_modules:
        print(f"Missing modules (to be implemented): {missing_modules}")
    
    return available_modules, missing_modules

# Package initialization
print(f"EWS Modules Package v{__version__} - {VERSION_INFO['phase']}")