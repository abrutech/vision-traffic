## Run the server demo

### Server side:

Local machine with conda:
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
nohup python -O app.py --server
```

#### Client side:
```
cd frontend
python api_requests.py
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

## TODO
- Density measurement
- Queue Length
