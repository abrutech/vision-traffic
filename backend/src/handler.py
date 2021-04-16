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
region = 'ap-northeast-1'

# list of inference servers
instances = ['i-06964e0a602cdd915']

ec2 = boto3.client('ec2', region_name=region)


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


def startOrStopInstances(event, context):
    """
    lambda handler to execute the image transformation
    """
    # warming up the lambda
    if event.get("source") in ["aws.events", "serverless-plugin-warmup"]:
        print("Lambda is warm!")
        return {}

    data = json.loads(event["body"])
    print('This is my data', data)

    command = data["command"]
    success = True

    if command == 'START':
        ec2.start_instances(InstanceIds=instances)
    elif command == 'STOP':
        ec2.stop_instances(InstanceIds=instances)
    else:
        print('Invalid Command!')
        success = False

    return {
        "statusCode": 200,
        "body": command + "ed" if success else 'Invalid command',
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }
