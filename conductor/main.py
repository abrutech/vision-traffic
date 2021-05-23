import flask, boto3, time

app = flask.Flask(__name__)
app.config["DEBUG"] = True


instance_id = "i-066a03a5a6fd280f1"
region = "ap-northeast-1"

ec2_resource = boto3.resource('ec2', region_name=region)
instance = ec2_resource.Instance(instance_id)

@app.route('/', methods=['GET'])
def home():
  return "<h1>Use API endpoints instead</h1>"

@app.route('/api/v1/startec2', methods=['GET'])
def start_ec2():
  instance.start()
  instance.wait_until_running()
  if instance.state['Name'] == 'running':
    return instance.public_dns_name
  else:
    return "<h1>EC2 did not start!</h1>"

@app.route('/api/v1/echo', methods=['GET'])
def echo():
  request = flask.request.get_json()
  return request

if __name__ == '__main__':
    app.run(host='0.0.0.0')
