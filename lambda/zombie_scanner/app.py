import json
import os
import boto3
from botocore.exceptions import ClientError

ec2 = boto3.client("ec2")
sns = boto3.client("sns")

SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
EBS_COST_PER_GB = 0.05
EIP_COST_PER_MONTH = 3.65


def scan_unattached_ebs():
    volumes = []
    paginator = ec2.get_paginator("describe_volumes")
    for page in paginator.paginate(Filters=[{"Name": "status", "Values": ["available"]}]):
        for vol in page.get("Volumes", []):
            size_gb = vol.get("Size", 0)
            monthly_cost = round(size_gb * EBS_COST_PER_GB, 2)
            volumes.append({
                "volume_id": vol["VolumeId"],
                "size_gb": size_gb,
                "volume_type": vol.get("VolumeType", "unknown"),
                "az": vol.get("AvailabilityZone", "unknown"),
                "monthly_cost_usd": monthly_cost,
            })
    return volumes


def scan_unused_eips():
    unused_eips = []
    response = ec2.describe_addresses()
    for addr in response.get("Addresses", []):
        if not addr.get("AssociationId") and not addr.get("NetworkInterfaceId"):
            unused_eips.append({
                "allocation_id": addr.get("AllocationId", "N/A"),
                "public_ip": addr.get("PublicIp", "N/A"),
                "monthly_cost_usd": EIP_COST_PER_MONTH,
            })
    return unused_eips


def build_report(ebs_list, eip_list):
    ebs_waste = sum(v["monthly_cost_usd"] for v in ebs_list)
    eip_waste = sum(e["monthly_cost_usd"] for e in eip_list)
    total_waste = round(ebs_waste + eip_waste, 2)

    lines = [
        "CloudGuard Weekly Zombie Cost Report",
        "=" * 40,
        f"Unattached EBS Volumes: {len(ebs_list)} (${ebs_waste:.2f}/month)",
        f"Unused Elastic IPs:     {len(eip_list)} (${eip_waste:.2f}/month)",
        f"Total Estimated Waste:  ${total_waste:.2f}/month",
        "",
    ]

    if ebs_list:
        lines.append("Unattached EBS Details:")
        for v in ebs_list:
            lines.append(
                f"  - {v['volume_id']} | {v['size_gb']} GB ({v['volume_type']}) | ${v['monthly_cost_usd']:.2f}/mo"
            )
        lines.append("")

    if eip_list:
        lines.append("Unused Elastic IP Details:")
        for e in eip_list:
            lines.append(
                f"  - {e['public_ip']} (Alloc: {e['allocation_id']}) | ${e['monthly_cost_usd']:.2f}/mo"
            )
        lines.append("")

    if not ebs_list and not eip_list:
        lines.append("No zombie resources found. Your AWS account is clean!")

    return "\n".join(lines), total_waste


def lambda_handler(event, context):
    try:
        ebs_list = scan_unattached_ebs()
        eip_list = scan_unused_eips()
        report_text, total_waste = build_report(ebs_list, eip_list)

        if SNS_TOPIC_ARN:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=f"[CloudGuard] Weekly Zombie Report - ${total_waste:.2f}/mo Waste",
                Message=report_text,
            )

        return {
            "statusCode": 200,
            "body": json.dumps({
                "unattached_ebs_count": len(ebs_list),
                "unused_eip_count": len(eip_list),
                "total_monthly_waste_usd": total_waste,
            }),
        }
    except ClientError as e:
        if SNS_TOPIC_ARN:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject="[CloudGuard] Zombie Scanner Error",
                Message=str(e),
            )
        raise
