## Run the server demo

Server side:
- nohup: run in background (can close the SSH terminal)
- -O: optimized (not in debug mode) 
```
source activate pytorch_latest_p37
git clone https://github.com/abrutech/vision-traffic.git
cd vision-traffic
nohup python -O application.py --server
```

Client side:
```
cd conductor
python test_requests.py
```

## Full Analytics Demo

1. Pull this repo, cd into the directory
```
git clone https://github.com/abrutech/vision-traffic.git
cd vision-traffic
```

2. Setup environment
  - if AWS:
    ```
    source activate amazonei_pytorch_latest_p36
    ```
  - else:
    - Make sure NVIDIA-GPUs are setup
      ```
      nvidia-smi
      ```
    - Install conda
    - Create an environment, activate it, install packages
      ```
      conda create --name torch -y
      conda activate torch
      conda install pytorch matplotlib opencv -y
      ```
3. Run Analytics Demo
```
python analytics.py
```

## Demo CNN only

Activate environment, Install Git LFS, Pull. (run these one by one, make sure each completes successfully)
```
source activate amazonei_pytorch_latest_p36
git clone https://github.com/abrutech/vision-traffic
```

Run Demo (size of .pt file should be 14507264)
```
cd vision-traffic/cnn
python ./yolov5.py
```

## Deploy Lambda Functions
1. Modify `handler.py` and `serverless.yml` to accomodate your functions
2. install serverless
```
npm install -g serverless
```
3. Create an IAM user on AWS with administrator access and name it `abrutech`. Then configure serverless with this user's credentials:
```
serverless config credentials --provider aws \
                              --key <ACCESS_KEY> \
                              --secret <SECRET_KEY> \
                              --profile abrutech
```
4. Navigate to `backend` directory
5. Install the necessary plugins
```
sls plugin install -n serverless-python-requirements
npm install --save-dev serverless-plugin-warmup
```
6. Start Docker
7. Deploy the lambda functions
```
sls deploy
```

## TODO
- Multiprocessing Pipes
- CSV
- Density measurement
- Aggregate dataset
- Space headways
- Queue Length
