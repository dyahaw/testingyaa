# EWS VALIDATION SUITE

## Overview
Folder ini berisi semua script validasi untuk sistem EWS, terorganisir dalam struktur yang scalable dan maintainable.

## Structure
```
10_validasi/
├── core/                     # Core validation modules
│   ├── structure_validator.py     # Validasi struktur direktori & file
│   ├── config_validator.py        # Validasi konfigurasi detail  
│   ├── engine_compatibility_tester.py # Test compatibility engine
│   └── validation_reporter.py     # Report generator
├── scenarios/                # Scenario-specific validators
│   ├── langkah1_validation.py     # LANGKAH 1 requirements
│   ├── langkah2_validation.py     # LANGKAH 2 requirements (future)
│   └── pre_deployment_validation.py # Pre-deployment checks (future)
├── templates/                # Report templates
├── logs/                     # Validation logs
└── run_all_validations.py   # Main entry point
```

## Usage

### LANGKAH 1 Validation
```bash
python 10_validasi/run_all_validations.py --scenario=langkah1
```

### Development Workflow
```bash
# After configuration changes
python 10_validasi/run_all_validations.py --scenario=langkah1

# After engine code changes  
python 10_validasi/run_all_validations.py --scenario=langkah2

# Before deployment
python 10_validasi/run_all_validations.py --scenario=pre_deployment --mode=production
```

## When to Run Validations

### MANDATORY (Development)
- ✅ After any configuration file changes
- ✅ After engine code modifications
- ✅ Before git commits
- ✅ Before deployment to production

### AUTOMATED (CI/CD)
- ✅ On every pull request
- ✅ Before merge to main branch
- ✅ As part of deployment pipeline

### PERIODIC (Production)
- ✅ Daily health checks
- ✅ After incident resolution
- ✅ Weekly compliance validation

## Integration

### Git Hooks
```bash
# Add to .git/hooks/pre-commit
python 10_validasi/run_all_validations.py --scenario=pre_commit
```

### CI/CD Pipeline
```yaml
validate_config:
  script:
    - python 10_validasi/run_all_validations.py --scenario=pre_deployment
```

## Adding New Validations

1. Create validator in `core/` for reusable components
2. Create scenario in `scenarios/` for specific requirements  
3. Update `run_all_validations.py` to include new scenario
4. Add tests and documentation

## Backward Compatibility

Original validation scripts are preserved as `.backup` files during migration for reference.
