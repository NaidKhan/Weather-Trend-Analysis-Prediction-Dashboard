import traceback
p = r'C:\Users\hello\Desktop\Weather Trend Analysis & Prediction Dashboard\src\src\data_loader.py'

with open(p, 'r', encoding='utf-8') as f:
    src = f.read()

g = {}
try:
    exec(src, g)
    print('exec ok, load_csv in globals:', 'load_csv' in g)
    print('keys:', [k for k in g.keys() if 'load' in k.lower()])
except Exception:
    traceback.print_exc()
