## Full Analytics Demo

1. Pull this repo, cd into the directory
```
git clone https://github.com/abarajithan11/vision-traffic-tracker-timer.git
cd vision-traffic-tracker-timer
```

2. Make sure NVIDIA-GPUs are setup
```
nvidia-smi
```
3. Install conda
4. Create an environment, activate it, install packages
```
conda create --name tf -y
conda activate tf
conda install tensorflow-gpu matplotlib opencv -y
pip install gdown
```
5. Copy the CNN weights (579 MB), sample videos (9 MB) for demo:
```
mkdir data/video_input 
gdown -O data/video_input/stab_tiny.mp4 --id 1DtpYSm1Jf7btRQpyJ0utTNPKYLaF6XoD
gdown -O data/video_input/angle6_tiny.mp4 --id 16BZyCLLrkvVC91cuZ3YCzSn12A5R0Hu_
gdown -O cnn/yolov2_weights_oct.h5 --id 1YHJOUJxXOuBuwhr5u40mgt21yj8xdAXt
```
6. Run Analytics Demo
```
python analytics.py
```
## Timing Demo
```
python delta_timing_from_videos.py
```

## Check CNN only
1. Download test images
```
mkdir cnn/test_data/input 
mkdir cnn/test_data/output
gdown -O cnn/test_data/input/1.png --id 1f1B6qo4EJSh12Zi7E_ubxIqoLgS2M2oM
gdown -O cnn/test_data/input/2.png --id 14M9LjQJlBSz2jsMDa7CKukVxjsxae0F4
gdown -O cnn/test_data/input/3.png --id 1UEYtDo5tJ0c1DEWZ-o2NMTjsXQL7LBDl
gdown -O cnn/test_data/input/4.jpg --id 1nGV0MxaexoWL4otR-zVQ0Hd7YDFFMtfi
gdown -O cnn/test_data/input/5.jpg --id 1TEnqKBnphacJGRTOYHJ6Te0R_f8UvRRF
```
2. Run test
```
cd cnn
python yolov2.py
```

## Clone repo without SSH keys
1. Install git
```
sudo yum install git
```
2. Generate a personal access token in github
3. Clone using token
```
git clone https://abrutech:<token>@github.com/abrutech/vision-traffic.git
```
## Installing serverless prerequisites
1. Install nodejs
```
curl -sL https://rpm.nodesource.com/setup_10.x | sudo bash -
sudo yum install nodejs
```
2. Install Docker
```
sudo amazon-linux-extras install docker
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
```
sudo service docker start
```
7. Deploy the lambda functions
```
sls deploy
```

## TODO
- Multiprocessing for CNN
- Profiling and optimization
- Database for per-vehicle
- Density measurement
- Aggregate dataset
- Space headways
- Queue Length
