from flask import Flask, request
import json

app = Flask(__name__)

@app.route("/")
def home():
    return "FYP Webhook is running"

@app.route("/webhook", methods=["POST"])
def webhook():
    print("=== NEW EMAIL RECEIVED ===")
    print(request.data.decode()[:2000])
    print("==========================")
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)