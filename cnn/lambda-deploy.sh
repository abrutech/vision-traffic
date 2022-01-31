git pull origin
cp ../config.yaml infer-lambda/app/config.yaml
cd infer-lambda
sudo service docker start
sam build && sam deploy
rm app/config.yaml
