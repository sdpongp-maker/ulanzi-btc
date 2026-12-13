import os
import subprocess
from flask import Flask

app = Flask(__name__)

@app.route('/')
def trigger_update():
    result = subprocess.run(["python", "btc_push.py"], capture_output=True, text=True)
    if result.returncode == 0:
        return f"OK - Updated!\n{result.stdout}", 200
    return f"Error:\n{result.stderr}", 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
