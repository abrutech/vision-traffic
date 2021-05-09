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
from botocore.client import Config
import paramiko
import numpy as np
from PIL import Image

import torch
import torchvision.transforms as transforms
from torch.autograd import Variable
import torchvision.utils as vutils

gpu = -1
region = "ap-northeast-1"
bucket_name = "abrutechtest"
object_name = "uploads"

# list of inference servers
instances = ["i-06964e0a602cdd915"]
host = "54.178.1.223"

ec2 = boto3.client(
    "ec2",
    region_name=region,
)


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

    k = paramiko.RSAKey.from_private_key_file("/tmp/inference_key.pem")
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    print("Connecting to " + host)
    c.connect(hostname=host, username="ec2-user", pkey=k)
    print("Connected to " + host)

    command = "cd testpython tester.py"
    print("Executing {}".format(command))
    stdin, stdout, stderr = c.exec_command(command)
    print(stdout.read())
    print(stderr.read())

    return {
        "message": "Script execution completed. See Cloudwatch logs for complete output"
    }

def getSignedS3url(event, context):
    """
    lambda handler to execute the image transformation
    """
    # warming up the lambda
    if event.get("source") in ["aws.events", "serverless-plugin-warmup"]:
        print("Lambda is warm!")
        return {}

    data = json.loads(event["body"])

    # Generate a presigned S3 POST URL
    s3_client = boto3.client(
        "s3",
        config=Config(signature_version="s3v4"),
        aws_access_key_id="AKIASJAAQWS2GQQNXQH6",
        aws_secret_access_key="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",
    )
    print("uploaded file: {}".format(data.get('body', {}).get('filename')))

    response = s3_client.generate_presigned_url(
        ClientMethod="put_object",
        Params={"Bucket": bucket_name, "Key": "uploads/{}".format(data.get('body', {}).get('filename'))},
        ExpiresIn=3600, 
        HttpMethod="PUT",
    )

    return {
        "statusCode": 200,
        "body": response,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }
