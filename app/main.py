# import the libraries

import time
from flask import Flask, jsonify

# create the flask application

app = Flask(__name__)

START_TIME = time.monotonic()

# define the health endpoint

@app.route("/health", methods=["GET"])
def health():
    uptime = round(time.monotonic() - START_TIME, 1)
    return jsonify({
        "status": "ok",
        "service": "notes-api",
        "uptime_seconds": uptime,
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)