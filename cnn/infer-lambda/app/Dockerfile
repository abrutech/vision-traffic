FROM public.ecr.aws/lambda/python:3.8

# Copy the earlier created requirements.txt file to the container
COPY requirements.txt ./

# Install the python requirements from requirements.txt
RUN python3.8 -m pip install -r requirements.txt
RUN yum install mesa-libGL -y

# Copy the earlier created app.py file to the container
COPY app.py ./
COPY yolov5.py ./
COPY bbox_utils.py ./
COPY cnn_utils.py ./
COPY config_secrets.yaml ./
COPY config_public.yaml ./

# Download weights
RUN mkdir cnn
RUN gdown https://drive.google.com/uc?id=1BNF_M8BJAJtSm1aiVBkMnoPYutcueCjV -O ./cnn/yolov5s_scripted_cpu.pt

# Set the CMD to your handler
CMD ["app.infer"]
