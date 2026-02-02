import sys
import os
import traceback

print(f"sys.path: {sys.path}")
print(f"CWD: {os.getcwd()}")

try:
    print("Importing conftest via file execution simulation...")
    # pytest imports conftest by path, effectively executing it.
    # We can try to import it as a module 'tests.conftest'
    import tests.conftest
    print("Conftest OK")
except Exception:
    traceback.print_exc()
