try:
    import unzip_requirements
except ImportError:
    pass

import json
from io import BytesIO
import time
import os
import base64

import boto3
import numpy as np
from PIL import Image

import torch
import torchvision.transforms as transforms
from torch.autograd import Variable
import torchvision.utils as vutils

gpu = -1

def echoServer(event, context):
    """
    lambda handler to execute the image transformation
    """
    # warming up the lambda
    if event.get("source") in ["aws.events", "serverless-plugin-warmup"]:
        print("Lambda is warm!")
        return {}

    data = json.loads(event["body"])
    print('This is my data', data)

    return {
        "statusCode": 200,
        "body": json.dumps(data),
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }

def fuckYouServer(event, context):
    """
    lambda handler to execute the image transformation
    """
    # warming up the lambda
    if event.get("source") in ["aws.events", "serverless-plugin-warmup"]:
        print("Lambda is warm!")
        return {}

    data = json.loads(event["body"])
    print('This is my data', data)

    return {
        "statusCode": 200,
        "body": "Fuck you Boo!",
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }
