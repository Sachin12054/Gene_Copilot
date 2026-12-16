for pkg in ['xgboost', 'catboost', 'lightgbm', 'sklearn', 'scipy', 'shap', 'optuna']:
    try:
        mod = __import__(pkg)
        ver = getattr(mod, '__version__', 'unknown')
        print(f"{pkg}: INSTALLED ({ver})")
    except ImportError:
        print(f"{pkg}: NOT INSTALLED")
