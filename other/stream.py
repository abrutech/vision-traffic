import numpy as np
import cv2 as cv

# url = "rtsp://ron:12341234d@111.223.137.176/subtype=1"
url = "rtsp://ron:12341234d@111.223.137.175:554/Streaming/Channels/102"

cap = cv.VideoCapture(url)
if not cap.isOpened():
    print("Cannot open camera")
    exit()
while True:
    ret, frame = cap.read()
    print(frame.shape)
    if not ret:
        print("Can't receive frame (stream end?). Exiting ...")
        break
    # Our operations on the frame come here
    cv.imshow('frame', frame)
    if cv.waitKey(1) == ord('q'):
        break

cap.release()
cv.destroyAllWindows()