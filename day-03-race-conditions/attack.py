import urllib.request
import json
import threading
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:8000/accounts/transfer"
PAYLOAD = json.dumps({
    "from_account_id": "ACC001",
    "to_account_id": "ACC002",
    "amount": "1000.00",
}).encode("utf-8")

# Forces all 5 threads to wait at the starting line and fire simultaneously
barrier = threading.Barrier(5)

def send_transfer(i):
    req = urllib.request.Request(URL, data=PAYLOAD, headers={"Content-Type": "application/json"}, method="POST")
    barrier.wait()  # Wait for all threads to be ready
    
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"Request {i}: SUCCESS -> {resp.read().decode()}")
    except Exception as e:
        print(f"Request {i}: BLOCKED -> {e}")

with ThreadPoolExecutor(max_workers=5) as executor:
    executor.map(send_transfer, range(1, 6))
