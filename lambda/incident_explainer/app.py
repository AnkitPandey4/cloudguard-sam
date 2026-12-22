import json
import os
import boto3
from botocore.exceptions import ClientError

bedrock = boto3.client("bedrock-runtime")
sns = boto3.client("sns")

SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20240620-v1:0")


def build_prompt(event_name, detail):
    user_identity = detail.get("userIdentity", {}).get("arn", "Unknown")
    source_ip = detail.get("sourceIPAddress", "Unknown")
    region = detail.get("awsRegion", "Unknown")
    params = json.dumps(detail.get("requestParameters", {}), indent=2)

    return (
        "You are an AWS Cloud Security Architect. Analyze this AWS CloudTrail security event "
        "and respond strictly in the following 4-part format:\n\n"
        "1. INCIDENT SUMMARY\n"
        "2. RISK LEVEL\n"
        "3. TERRAFORM FIX\n"
        "4. IMMEDIATE ACTION\n\n"
        f"Event Name: {event_name}\n"
        f"AWS Region: {region}\n"
        f"Actor ARN: {user_identity}\n"
        f"Source IP: {source_ip}\n"
        f"Request Parameters:\n{params}\n"
    )


def invoke_bedrock(prompt):
    payload = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 800,
        "temperature": 0.2,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    }

    response = bedrock.invoke_model(
        modelId=MODEL_ID,
        contentType="application/json",
        accept="application/json",
        body=json.dumps(payload),
    )

    body = json.loads(response["body"].read())
    return body["content"][0]["text"]


def lambda_handler(event, context):
    detail = event.get("detail", {})
    event_name = detail.get("eventName", "UnknownEvent")

    try:
        prompt = build_prompt(event_name, detail)
        explanation = invoke_bedrock(prompt)

        if SNS_TOPIC_ARN:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=f"[CloudGuard AI] Incident Analysis: {event_name}"[:100],
                Message=explanation,
            )

        return {
            "statusCode": 200,
            "body": json.dumps({
                "event": event_name,
                "explanation": explanation,
            }),
        }
    except ClientError as e:
        if SNS_TOPIC_ARN:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=f"[CloudGuard AI] Explainer Error: {event_name}"[:100],
                Message=str(e),
            )
        raise
