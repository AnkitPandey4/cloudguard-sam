import json
import os
import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3")
ec2 = boto3.client("ec2")
sns = boto3.client("sns")

SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
MODE = os.environ.get("MODE", "auto").lower()


def send_alert(subject, message):
    if not SNS_TOPIC_ARN:
        return
    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=subject[:100],
        Message=json.dumps(message, indent=2),
    )


def remediate_s3(detail):
    bucket_name = detail.get("requestParameters", {}).get("bucketName")
    if not bucket_name:
        return {"status": "skipped", "reason": "No bucketName found"}

    action_taken = "dry-run: would block public access"
    if MODE == "auto":
        s3.put_public_access_block(
            Bucket=bucket_name,
            PublicAccessBlockConfiguration={
                "BlockPublicAcls": True,
                "IgnorePublicAcls": True,
                "BlockPublicPolicy": True,
                "RestrictPublicBuckets": True,
            },
        )
        action_taken = "auto-remediated: enabled S3 PublicAccessBlock"

    return {
        "resource_type": "S3Bucket",
        "resource_id": bucket_name,
        "risk_level": "HIGH",
        "mode": MODE,
        "action": action_taken,
    }


def remediate_sg(detail):
    params = detail.get("requestParameters", {})
    sg_id = params.get("groupId")
    if not sg_id:
        return {"status": "skipped", "reason": "No groupId found"}

    ip_permissions = params.get("ipPermissions", {}).get("items", [])
    exposed_rules = []

    for perm in ip_permissions:
        from_port = perm.get("fromPort")
        to_port = perm.get("toPort")
        if from_port is not None and to_port is not None and from_port <= 22 <= to_port:
            for ip_range in perm.get("ipRanges", {}).get("items", []):
                if ip_range.get("cidrIp") == "0.0.0.0/0":
                    exposed_rules.append({
                        "IpProtocol": perm.get("ipProtocol", "tcp"),
                        "FromPort": from_port,
                        "ToPort": to_port,
                        "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
                    })
            for ipv6_range in perm.get("ipv6Ranges", {}).get("items", []):
                if ipv6_range.get("cidrIpv6") == "::/0":
                    exposed_rules.append({
                        "IpProtocol": perm.get("ipProtocol", "tcp"),
                        "FromPort": from_port,
                        "ToPort": to_port,
                        "Ipv6Ranges": [{"CidrIpv6": "::/0"}],
                    })

    if not exposed_rules:
        return {"status": "safe", "resource_id": sg_id, "reason": "No public SSH rule"}

    action_taken = "dry-run: would revoke public SSH rule"
    if MODE == "auto":
        ec2.revoke_security_group_ingress(GroupId=sg_id, IpPermissions=exposed_rules)
        action_taken = "auto-remediated: revoked public SSH (port 22) ingress"

    return {
        "resource_type": "SecurityGroup",
        "resource_id": sg_id,
        "risk_level": "HIGH",
        "mode": MODE,
        "action": action_taken,
        "revoked_rules": exposed_rules,
    }


def lambda_handler(event, context):
    detail = event.get("detail", {})
    event_name = detail.get("eventName", "")

    try:
        if event_name == "PutBucketPolicy":
            result = remediate_s3(detail)
        elif event_name == "AuthorizeSecurityGroupIngress":
            result = remediate_sg(detail)
        else:
            return {"statusCode": 200, "body": f"Ignored event: {event_name}"}

        if result.get("risk_level") == "HIGH":
            send_alert(f"[CloudGuard] {result['risk_level']} Risk: {event_name}", result)

        return {"statusCode": 200, "body": json.dumps(result)}
    except ClientError as e:
        error_msg = {"event": event_name, "error": str(e)}
        send_alert(f"[CloudGuard] Remediation Error: {event_name}", error_msg)
        raise
