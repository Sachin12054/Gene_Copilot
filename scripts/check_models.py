#!/usr/bin/env python3
import os

print("=== MODELS DIRECTORY AUDIT ===")
for f in os.listdir("models"):
    p = os.path.join("models", f)
    print(f"{f}: {os.path.getsize(p):,} bytes")
