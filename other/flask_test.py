import boto3, time, sys
from flask import Flask, Response, request

from stream_back import send_stream

app = Flask(__name__)
app.config["DEBUG"] = True

@app.route('/api/v1/stream_back', methods=['GET'])
def stream_result():
  return Response(send_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(host='0.0.0.0')
