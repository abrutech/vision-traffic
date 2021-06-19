import cv2

path = "../data/video_input/side_tiny.mp4"

'''
Stripped down version of actual algorithm
Run this file in the inference server.
'''

def send_stream():
    while True: # infinite loop - open video again and again
        cap = cv2.VideoCapture(path)

        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        while cap.isOpened(): # loop over frames
            ret, frame = cap.read()
            if ret: # valid frame
                
                '''
                frame is available here, as a numpy array (uint8) object of shape (480, 704, 3)
                The algorithm will run here and modify frame, to add tracking lines, bounding boxes...etc

                We need to stream these "frame" objects and show them in frontend

                1. POST/GET requests would be a bad idea
                        - Uncompressed data rate at 10 fps = 480*704*3*10*60*60*24 = 815 GB/day (yes)
                        - Webp compressed data rate at 10 fps = 3.96 GB/day
                2. AWS Kinesis / AWS Cloudfront may be the solutions
                '''
                

                # result, encimg = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 30])
                result, encimg = cv2.imencode('.webp', frame, [int(cv2.IMWRITE_WEBP_QUALITY), 5])

                factor = 10*60*60*24/1024/1024
                print(f'uncompressed size: {frame.size//1024}KB; {int(frame.size*factor)} MB/day; compressed size: {encimg.size//1024}KB {int(encimg.size*factor)} MB/day')

                decimg = cv2.imdecode(encimg, 1)
                # cv2.imshow('decompressed img', decimg)
                length = str(len(encimg)).encode() # convert to bytes
                yield(b'--frame\r\n'
                    b'Content-Type: image/webp\r\n'
                    b'Content-Length: ' + length + b'\r\n'
                    b'\r\n'+ bytearray(encimg) + b'\r\n')

            if cv2.waitKey(25) & 0xFF == ord('q'):
                break
