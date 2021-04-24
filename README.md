## Elastic Inference on CNN only

Activate environment, Install Git LFS, Pull. (run these one by one, make sure each completes successfully)
```
source activate amazonei_pytorch_latest_p36
curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.deb.sh | sudo bash
sudo apt-get install git-lfs
git clone https://github.com/abrutech/vision-traffic
cd vision-traffic/
git submodule update --init --recursive
```

Run Demo (size of .pt file should be 14507264)
```
cd vision-traffic/cnn/yolov5
ls -l weights/abrutech_relu_yolo5s_scripted.pt
python ./yolov5_class.py
```

## Full Analytics Demo

1. Pull this repo, cd into the directory
```
git clone https://github.com/abrutech/vision-traffic.git
cd vision-traffic
```

2. Make sure NVIDIA-GPUs are setup
```
nvidia-smi
```
3. Install conda
4. Create an environment, activate it, install packages
```
conda create --name torch -y
conda activate torch
conda install pytorch matplotlib opencv -y
pip install gdown
```
5. Copy the sample videos (9 MB) for demo:
```
mkdir data/video_input 
gdown -O data/video_input/stab_tiny.mp4 --id 1DtpYSm1Jf7btRQpyJ0utTNPKYLaF6XoD
gdown -O data/video_input/angle6_tiny.mp4 --id 16BZyCLLrkvVC91cuZ3YCzSn12A5R0Hu_
```
6. Run Analytics Demo
```
python analytics.py
```
## Check CNN only
```
cd cnn/yolov5
python yolov5_class.py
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
