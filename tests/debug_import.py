import sys
import os
import traceback

print(f"sys.path: {sys.path}")
print(f"CWD: {os.getcwd()}")

try:
    print("Listing app directory...")
    print(os.listdir("app"))
    
    print("Listing app/services directory...")
    print(os.listdir("app/services"))

    print("Importing app...")
    import app
    print(f"App file: {app.__file__}")

    print("Importing app.services...")
    import app.services
    print(f"Services file: {app.services.__file__}")

    print("Importing app.services.user_service...")
    import app.services.user_service
    print("User Service OK")

except Exception:
    traceback.print_exc()
