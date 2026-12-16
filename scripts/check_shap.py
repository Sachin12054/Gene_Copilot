#!/usr/bin/env python3
for pkg in ['joblib', 'shap']:
    try:
        m = __import__(pkg)
        print(f"{pkg}: available (version {getattr(m, '__version__', 'unknown')})")
    except ImportError:
        print(f"{pkg}: NOT available")
