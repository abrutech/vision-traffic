import boto3, time, sys
from flask import Flask, Response, request
import threading
import cv2

from stream_back import send_stream

app = Flask(__name__)
app.config["DEBUG"] = True

def run_flask_app():
  app.run(host='0.0.0.0', debug=True, use_reloader=False)

@app.route('/api/v1/stream_back', methods=['GET'])
def stream_result():
  return Response(send_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/v1/get_tracking_frame', methods=['GET'])
def get_tracking_frame():
  return Response(out, mimetype='multipart/x-mixed-replace; boundary=frame')

# def stream():

if __name__ == '__main__':

    global out

    flask_thread = threading.Thread(target=run_flask_app, daemon=True)
    flask_thread.start()

    # while True:
    #     encimg = stream()
    path = "../data/video_input/side_tiny.mp4"

    while True: # infinite loop - open video again and again
        cap = cv2.VideoCapture(path)

        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        while cap.isOpened(): # loop over frames
            ret, frame = cap.read()
            if ret: # valid frame
                result, encimg = cv2.imencode('.webp', frame, [int(cv2.IMWRITE_WEBP_QUALITY), 5])

                # factor = 10*60*60*24/1024/1024
                # print(f'uncompressed size: {frame.size//1024}KB; {int(frame.size*factor)} MB/day; compressed size: {encimg.size//1024}KB {int(encimg.size*factor)} MB/day')

                # decimg = cv2.imdecode(encimg, 1)
                # # cv2.imshow('decompressed img', decimg)

                length = str(len(encimg)).encode() # convert to bytes
                out = (b'--frame\r\n'
                    b'Content-Type: image/webp\r\n'
                    b'Content-Length: ' + length + b'\r\n'
                    b'\r\n'+ bytearray(encimg) + b'\r\n')

            if cv2.waitKey(25) & 0xFF == ord('q'):
                break