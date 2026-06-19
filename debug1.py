import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if os.path.exists("redscarf.db"):
    os.remove("redscarf.db")

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

r = client.get("/api/trainings/batches")
print(f"Status: {r.status_code}")
print(f"Body: {r.text[:1000]}")
