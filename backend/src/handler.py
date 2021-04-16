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
import paramiko
import numpy as np
from PIL import Image

import torch
import torchvision.transforms as transforms
from torch.autograd import Variable
import torchvision.utils as vutils

gpu = -1
region = "ap-northeast-1"

# list of inference servers
instances = ["i-06964e0a602cdd915"]
host = "ec2-52-194-249-224.ap-northeast-1.compute.amazonaws.com"

ec2 = boto3.client("ec2", region_name=region)


def echoServer(event, context):
    """
    lambda handler to execute the image transformation
    """
    # warming up the lambda
    if event.get("source") in ["aws.events", "serverless-plugin-warmup"]:
        print("Lambda is warm!")
        return {}

    data = json.loads(event["body"])
    print("This is my data", data)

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
    print("This is my data", data)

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
    print("This is my data", data)

    command = data["command"]
    success = True

    if command == "START":
        ec2.start_instances(InstanceIds=instances)
    elif command == "STOP":
        ec2.stop_instances(InstanceIds=instances)
    else:
        print("Invalid Command!")
        success = False

    return {
        "statusCode": 200,
        "body": command + "ed" if success else "Invalid command",
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }


def triggerPython(event, context):
    """
    lambda handler to execute the image transformation
    """
    # warming up the lambda
    if event.get("source") in ["aws.events", "serverless-plugin-warmup"]:
        print("Lambda is warm!")
        return {}

    s3_client = boto3.client("s3")
    # Download private key file from secure S3 bucket
    s3_client.download_file(
        "abrutechtest", "secure/inference_key.pem", "/tmp/inference_key.pem"
    )

    k = paramiko.RSAKey.from_private_key_file("/tmp/keyname.pem")
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    print("Connecting to " + host)
    c.connect(hostname=host, username="ec2-user", pkey=k)
    print("Connected to " + host)

    command = "python tester.py"
    print("Executing {}".format(command))
    stdin, stdout, stderr = c.exec_command(command)
    print(stdout.read())
    print(stderr.read())

    return {
        "message": "Script execution completed. See Cloudwatch logs for complete output"
    }

