from flask import Flask, request
import logging,os

'''
Flask App
'''
application = app = Flask(__name__)

@app.route("/api/v1/echo1", methods=["POST"])
def echo1():
    log_txt = 'Process id: ' + str(os.getpid())
    logging.critical(log_txt)
        
    return request.data.decode("UTF-8")


@app.route("/api/v1/echo2", methods=["POST"])
def echo2():
    log_txt = 'Process id: ' + str(os.getpid())
    logging.critical(log_txt)
            
    return request.data.decode("UTF-8")

if __name__ == "__main__":
    application.run(debug=True)
