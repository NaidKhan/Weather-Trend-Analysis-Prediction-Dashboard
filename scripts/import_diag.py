import sys
import traceback
import importlib
import os

sys.path.insert(0, r'C:\Users\hello\Desktop\Weather Trend Analysis & Prediction Dashboard\src\src')
importlib.invalidate_caches()

try:
    m = importlib.import_module('data_loader')
    print('loaded module:', m)
    print('has load_csv:', hasattr(m, 'load_csv'))
    print('attrs:', [n for n in dir(m) if 'load' in n.lower()])
except Exception:
    traceback.print_exc()
