
## Run Profiling via API

1. Update DEV_EMAIL to your email in config.yaml
2. Run the server in __debug__ mode
3. Send an empty post request to following endpoint to start the fake (and ready) session. At the end of the session (after a minute) you'll get an email with profiling results. Note down the configuration and 'percall' of 'predict_bboxes' in a sheet.

```
http://{IP_ADDRESS}:5000/api/v1/start/TO_START
```

## Run the server demo

### Server side:

Local server with conda:
```
conda create -n server_eia python=3.6
conda activate server_eia
conda install flask
conda install -c conda-forge opencv
conda install -c pytorch pytorch=1.5 torchvision
```

AWS without elastic inference, but with deep learning AMI:
```
source activate pytorch_latest_p37
```

Run in background in production mode
- nohup: run in background (can close the SSH terminal)
- -O: optimized (not in debug mode) 
```
git clone https://github.com/abrutech/vision-traffic.git
cd vision-traffic
nohup python -O application.py
```

#### Client side:
```
python frontend/api_requests.py
```

## Demo CNN only

Activate environment
```
source activate amazonei_pytorch_latest_p36
git clone https://github.com/abrutech/vision-traffic
```

Run Demo (size of .pt file should be 14507264)
```
cd vision-traffic/cnn
python ./yolov5.py
```

## Deploy to elastic beanstalk

1. Create an aws profile named `eb-cli` and configure it with your access keys
2. Install EB CLI tools
3. Commit all pending changes
4. Create environment with required env name and instance type (Preferably t2.large)
```
eb create my-env --instance_type=t2.large
```
5. After doing any changes, commit them to git and push
6. Deploy to environment 
```
eb deploy
```
7. Terminate the env after usage
```
eb terminate
```

## Configuring codepipeline

## TODO
- Density measurement
- Queue Length
