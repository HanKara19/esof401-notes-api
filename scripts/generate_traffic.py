"""Sends normal, failing and slow requests to the Notes API.

Usage: python scripts/generate_traffic.py [rounds]
"""
import json
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "http://localhost:5000"


def send(method, path, body=None):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(BASE_URL + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 20
for i in range(1, rounds + 1):
    results = [
        send("POST", "/notes", {"title": f"Note {i}", "content": "generated"}),  # 201
        send("GET", "/notes"),                                                    # 200
        send("GET", f"/notes?id={i}"),                                            # 200
        send("GET", "/notes?id=9999"),                                            # 404
        send("POST", "/notes", {"content": "missing title"}),                     # 400
    ]
    if i % 3 == 0:
        results.append(send("GET", "/notes?fail=1"))                              # 500
    if i % 5 == 0:
        results.append(send("GET", "/notes?delay=2"))                             # slow request
    print(f"round {i}: {results}")
    time.sleep(0.5)
