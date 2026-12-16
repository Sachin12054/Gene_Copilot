#!/usr/bin/env python3
for pkg in ['pandas', 'pyarrow', 'fastparquet', 'numpy', 'scipy', 'sklearn', 'xgboost']:
    try:
        m = __import__(pkg)
        version = getattr(m, '__version__', 'unknown')
        print(f'{pkg}: available (version {version})')
    except ImportError:
        print(f'{pkg}: NOT available')
