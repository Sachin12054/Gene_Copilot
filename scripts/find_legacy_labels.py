import os

patterns = ['model_classification']
matches = []

for root, dirs, files in os.walk('backend'):
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f)
            with open(path, 'r', encoding='utf-8', errors='ignore') as fp:
                for i, line in enumerate(fp, 1):
                    if any(p in line for p in patterns):
                        matches.append((path, i, line.strip()))

for m in matches:
    print(f'{m[0]}:{m[1]}: {m[2]}')
