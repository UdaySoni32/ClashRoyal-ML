
import sys
import os

print(f"Python Executable: {sys.executable}")
print(f"CWD: {os.getcwd()}")
print("Sys Path:")
for p in sys.path:
    print(f"  {p}")

try:
    import gymnasium
    print(f"Gymnasium Imported: {gymnasium.__file__}")
except ImportError as e:
    print(f"Gymnasium Import Failed: {e}")

try:
    import numpy
    print(f"Numpy Imported: {numpy.__file__}")
except ImportError as e:
    print(f"Numpy Import Failed: {e}")
