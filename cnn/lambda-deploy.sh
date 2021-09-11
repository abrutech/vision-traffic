git pull origin
cd infer-lambda
sudo service docker start
sam build && sam deploy
