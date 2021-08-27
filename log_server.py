from flask import Flask
import flask
import json

app = Flask(__name__)

@app.route('/log',methods=['POST'])
def log():
  print(flask.request.form['msg'])
  return "OK"

if __name__ == '__main__':
  app.run()