# **CloudGuard — Real-Time AWS Security Auto-Fixer & Zombie Cost Hunter**

[![AWS SAM](https://img.shields.io/badge/IaC-AWS%20SAM-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)](https://aws.amazon.com/serverless/sam/)
[![AWS Lambda](https://img.shields.io/badge/Compute-AWS%20Lambda-FF9900?style=for-the-badge&logo=awslambda&logoColor=white)](https://aws.amazon.com/lambda/)
[![CloudTrail](https://img.shields.io/badge/Security-AWS%20CloudTrail-DD344C?style=for-the-badge&logo=amazonaws&logoColor=white)](https://aws.amazon.com/cloudtrail/)
[![EventBridge](https://img.shields.io/badge/Events-Amazon%20EventBridge-DD344C?style=for-the-badge&logo=amazonaws&logoColor=white)](https://aws.amazon.com/eventbridge/)
[![Amazon Bedrock](https://img.shields.io/badge/GenAI-Amazon%20Bedrock-8C4FFF?style=for-the-badge&logo=amazonaws&logoColor=white)](https://aws.amazon.com/bedrock/)
[![Amazon SNS](https://img.shields.io/badge/Alerts-Amazon%20SNS-DD344C?style=for-the-badge&logo=amazonaws&logoColor=white)](https://aws.amazon.com/sns/)

> **An event-driven AWS security auto-remediation and FinOps cost-governance platform that locks misconfigurations in seconds, hunts idle cloud waste weekly, and explains incidents using Generative AI.**

---

## 1. Problem Statement (Backed by Real-World Evidence)

![82% Cloud Breaches](https://img.shields.io/badge/82%25-Cloud%20Data%20Breaches-DD344C?style=flat-square)
![$80M+ Fine](https://img.shields.io/badge/%2480M%2B-Capital%20One%20Fine-B22222?style=flat-square)
![32% Cloud Waste](https://img.shields.io/badge/27%25--32%25-Wasted%20Cloud%20Spend-FF9900?style=flat-square)

> [!CAUTION]
> **Real-World Impact:** A single `0.0.0.0/0` SSH rule or public S3 bucket can be discovered by automated internet scanners in **under 60 seconds**, while forgotten EBS volumes and Elastic IPs silently drain **~30% of monthly cloud budgets**.

| Risk Area | Real-World Evidence & Impact | Source |
| :--- | :--- | :--- |
| **Cloud Misconfigurations** | **82% of data breaches** involve data stored in the cloud, with human misconfiguration as a leading root cause. | [IBM Cost of a Data Breach Report](https://www.ibm.com/reports/data-breach) |
| **Public S3 / Exposed Ports** | The **2019 Capital One breach** (100M+ customer records) stemmed from a cloud misconfiguration, resulting in **$80M+ in fines**. | [US OCC / Capital One Settlement](https://www.occ.gov/news-issuances/news-releases/2020/nr-occ-2020-101.html) |
| **Zombie Cloud Waste** | Enterprises waste **27%–32% of their cloud spend** on idle, unattached, or forgotten resources. | [Flexera State of the Cloud Report](https://www.flexera.com/blog/cloud/cloud-computing-trends-flexera-state-of-the-cloud-report/) |
| **Slow Incident Triage** | Raw CloudTrail JSON logs delay root-cause analysis, leaving teams vulnerable during critical response windows. | [Verizon DBIR](https://www.verizon.com/business/resources/reports/dbir/) |

```text
[Developer Error: Public S3 / Open SSH] ──(Seconds)──► [Automated Bot Scans] ──► [Data Breach / $80M+ Risk]
[Forgotten EBS / Unused EIP]           ──(Months)───► [Silent Billing]      ──► [~30% Wasted Cloud Spend]
[Raw CloudTrail JSON Logs]             ──(Hours)────► [Manual Triage]       ──► [Delayed IaC Remediation]
```

---

## 2. Solution

> [!TIP]
> **CloudGuard** acts as an automated **24x7 Security Guard + FinOps Auditor** — eliminating human response lag, preventing data leaks before attackers strike, and stopping silent monthly billing surprises.

1. **Real-Time Security Auto-Remediation (Stops Breaches in Seconds):**
   - **What happens:** The moment a developer accidentally attaches a public S3 bucket policy (`PutBucketPolicy`) or opens SSH port `22` to the entire internet (`0.0.0.0/0` via `AuthorizeSecurityGroupIngress`), **CloudTrail** and **EventBridge** trigger `AutoRemediatorFunction` within seconds.
   - **How it fixes it:** In `auto` mode, it immediately enables **S3 PublicAccessBlock** or **revokes the exposed SSH rule** on the EC2 Security Group. In `dry-run` mode, it safely logs the risk without modifying resources and sends an alert.
2. **Weekly Zombie Cost Audit (Stops Silent Cloud Waste):**
   - **What happens:** Every Monday at 10:00 AM UTC, **EventBridge** triggers `ZombieScannerFunction` to audit the AWS account.
   - **How it saves money:** It scans for **unattached EBS volumes** (`$0.05/GB-month`) and **unused Elastic IPs** (`$3.65/month`) left behind after server deletions, calculates the exact monthly dollar waste, and emails a clean FinOps report via **SNS**.
3. **GenAI Incident Explainer (Eliminates Manual Log Triage):**
   - **What happens:** Instead of forcing engineers to read complex raw CloudTrail JSON logs, `IncidentExplainerFunction` sends the security event to **Amazon Bedrock (Claude 3.5 Sonnet)**.
   - **What you get:** Within seconds, your team receives a structured 4-part email: **Incident Summary**, **Risk Level**, **Copy-Pasteable Terraform Fix**, and **Immediate Human Action**.

---

## 3. Architecture Workflow (Landscape)

![CloudGuard Architecture](docs/architecture.jpg)

**Step-by-Step Workflow:**
1. **CloudTrail Detection:** Captures `PutBucketPolicy` and `AuthorizeSecurityGroupIngress` API calls in real time.
2. **EventBridge Routing:** Routes security events to `AutoRemediatorFunction` & `IncidentExplainerFunction`, and triggers `ZombieScannerFunction` every Monday.
3. **Auto-Remediation:** `AutoRemediatorFunction` applies `PutPublicAccessBlock` on S3 or `RevokeSecurityGroupIngress` on EC2 Security Groups.
4. **GenAI Triage:** `IncidentExplainerFunction` invokes **Amazon Bedrock (Claude 3.5 Sonnet)** to produce a 4-part incident report + Terraform fix.
5. **SNS Delivery:** All security alerts, AI explanations, and weekly FinOps reports are published to **Amazon SNS**.

*(Icon Reference: [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/))*

---

## 4. Key Features

- **Zero-Touch Security Remediation:** Fixes public S3 buckets and exposed SSH ports in seconds before attackers can exploit them.
- **Safe `dry-run` vs `auto` Mode:** Switch between alert-only (`dry-run`) and automatic lockdown (`auto`) via a single SAM parameter.
- **Automated FinOps Governance:** Quantifies exact monthly dollar waste from unattached EBS volumes and unused Elastic IPs.
- **Actionable GenAI Reports:** Converts cryptic CloudTrail JSON into human-readable summaries with copy-pasteable Terraform fixes.

---

## 5. Tech Stack

| Component | Technology | Why It Was Chosen |
| :--- | :--- | :--- |
| **IaC** | **AWS SAM** (`template.yaml`) | Declarative, serverless-native IaC with built-in local build & least-privilege policy templates |
| **Compute** | **AWS Lambda (Python 3.12)** | Pay-per-use serverless execution with zero idle server cost |
| **Monitoring** | **AWS CloudTrail & EventBridge** | Real-time API event routing and serverless cron scheduling |
| **GenAI** | **Amazon Bedrock (Claude 3.5 Sonnet)** | Managed, secure LLM API without managing GPU infrastructure |
| **Alerts** | **Amazon SNS** | Lightweight, reliable pub/sub delivery to email or Slack/webhooks |

---

## 6. Step-by-Step Making & Deployment

1. **Initialize Project & Lambdas:** Created `auto_remediator`, `zombie_scanner`, and `incident_explainer` in Python 3.12 using `boto3`.
2. **Define Infrastructure (`template.yaml`):** Configured least-privilege IAM roles, EventBridge rules, and SNS topic in AWS SAM.
3. **Build & Deploy:**
```bash
# 1. Build the SAM application
sam build

# 2. Deploy interactively to your AWS account
sam deploy --guided
```

---

## 7. Project Structure

```text
cloudguard-sam/
├── lambda/
│   ├── auto_remediator/
│   │   ├── app.py              # S3 PublicAccessBlock & SSH port 22 auto-remediation
│   │   └── requirements.txt
│   ├── zombie_scanner/
│   │   ├── app.py              # Weekly unattached EBS & unused EIP cost scanner
│   │   └── requirements.txt
│   └── incident_explainer/
│       ├── app.py              # Bedrock Claude 3.5 Sonnet 4-part incident explainer
│       └── requirements.txt
├── template.yaml               # Complete AWS SAM template
├── .gitignore
└── README.md
```

---

## 8. Sample Outputs & Verification Screenshots

### Sample SNS Output — Zombie Cost Report
```text
CloudGuard Weekly Zombie Cost Report
========================================
Unattached EBS Volumes: 1 ($5.00/month)
Unused Elastic IPs:     1 ($3.65/month)
Total Estimated Waste:  $8.65/month
```

### Sample SNS Output — Bedrock AI Incident Analysis
```text
1. INCIDENT SUMMARY: Port 22 (SSH) was opened to 0.0.0.0/0 on Security Group sg-0abc123.
2. RISK LEVEL: HIGH — Exposes instances to automated brute-force attacks.
3. TERRAFORM FIX: Restrict ingress cidr_blocks to your corporate VPN IP.
4. IMMEDIATE ACTION: Verify if any unauthorized SSH sessions occurred in CloudTrail.
```

### AWS Console Verification *(Add screenshots after deployment)*
- **AWS Lambda Console:** `<!-- ![Lambda Functions](docs/lambda-console.png) -->`  
  *What is this:* All 3 deployed Lambda functions. *What's happening:* EventBridge triggers them on security events or weekly cron. *Result:* Sub-second serverless execution.
- **Amazon SNS Email Alert:** `<!-- ![SNS Alert](docs/sns-alert.png) -->`  
  *What is this:* Live email notification from `CloudGuardAlerts`. *What's happening:* SNS delivers formatted remediation/cost reports. *Result:* Instant team visibility.

---

### Live AWS Console Verification & Execution Proof

> [!NOTE]
> All components below were deployed declaratively via **AWS SAM (`cloudguard-sam`)** in `us-east-1` and verified with live execution.

#### 1. AWS CloudFormation Stack (`cloudguard-sam`) — `CREATE_COMPLETE`
![CloudFormation Outputs](docs/cloudformation-outputs.jpg)
- **What is this:** The deployed `cloudguard-sam` CloudFormation stack in `us-east-1` showing `CREATE_COMPLETE` status and exported resource ARNs.
- **What's happening:** AWS SAM compiled `template.yaml` and automatically provisioned all 3 Lambda functions, least-privilege IAM roles, EventBridge rules, and the `CloudGuardAlerts` SNS topic.
- **Result:** 100% reproducible, zero-manual-console Infrastructure as Code deployment.

#### 2. Amazon SNS Live Email Notification — Weekly Zombie Cost Report
![SNS Email Alert](docs/sns-email-alert.jpg)
- **What is this:** A live email alert delivered by **Amazon SNS (`CloudGuardAlerts`)** after invoking `ZombieScannerFunction`.
- **What's happening:** The Lambda scanned all EC2 EBS volumes (`status=available`) and Elastic IPs (`no association`), calculated monthly waste (`$0.00/mo` — clean account), and published the formatted FinOps report.
- **Result:** Instant, actionable cost visibility delivered straight to the engineering team's inbox.

#### 3. AWS Lambda — `AutoRemediatorFunction` (Security Auto-Fixer)
![Lambda Auto-Remediator](docs/lambda-auto-remediator.jpg)
- **What is this:** The deployed `AutoRemediatorFunction` (Python 3.12) wired to an **Amazon EventBridge** trigger.
- **What's happening:** Listens for `PutBucketPolicy` and `AuthorizeSecurityGroupIngress` CloudTrail events; in `auto` mode, it immediately applies `PutPublicAccessBlock` or revokes public SSH (`0.0.0.0/0` port 22) rules.
- **Result:** Sub-second security lockdown before automated internet scanners can exploit exposed resources.

#### 4. AWS Lambda — `ZombieScannerFunction` (Weekly FinOps Auditor)
![Lambda Zombie Scanner](docs/lambda-zombie-scanner.jpg)
- **What is this:** The deployed `ZombieScannerFunction` (Python 3.12) scheduled via **EventBridge** (`cron(0 10 ? * MON *)`).
- **What's happening:** Audits unattached EBS volumes (`$0.05/GB-month`) and unused Elastic IPs (`$3.65/month`) every Monday at 10:00 AM UTC.
- **Result:** Eliminates silent cloud billing waste without manual console checks.

#### 5. AWS Lambda — `IncidentExplainerFunction` (Bedrock GenAI Triage)
![Lambda Incident Explainer](docs/lambda-incident-explainer.jpg)
- **What is this:** The deployed `IncidentExplainerFunction` (Python 3.12) integrated with **Amazon Bedrock (Claude 3.5 Sonnet)**.
- **What's happening:** Receives security events, builds a structured prompt, and invokes Claude 3.5 Sonnet to generate a 4-part analysis (**Incident Summary**, **Risk Level**, **Terraform Fix**, **Immediate Action**).
- **Result:** Turns raw CloudTrail JSON into human-readable remediation guidance in seconds.

#### 6. Amazon EventBridge — Real-Time Security Rules
![EventBridge Rules](docs/eventbridge-rules.jpg)
- **What is this:** Active **Amazon EventBridge** rules (`Enabled`, `default` event bus) created by the `cloudguard-sam` stack.
- **What's happening:** Continuously matches CloudTrail management events and fans them out simultaneously to `AutoRemediatorFunction` and `IncidentExplainerFunction`.
- **Result:** Zero-polling, event-driven security automation.

---

## 9. Security, Cost Breakdown & Troubleshooting

### Security
- **Least-Privilege IAM:** Each Lambda only has permissions for its exact task (`s3:PutBucketPublicAccessBlock`, `ec2:RevokeSecurityGroupIngress`, `ec2:DescribeVolumes/Addresses`, `bedrock:InvokeModel`).
- **Dry-Run Safety:** Set `RemediationMode=dry-run` during initial rollout to audit without modifying resources.

### Cost Breakdown
- **Lambda, EventBridge, SNS:** Covered under **AWS Free Tier** for typical portfolio/dev usage (`$0.00/month`).
- **Amazon Bedrock:** Pay-per-token (~`$0.003` per incident explanation).
- **Zombie Savings:** Identifies `$0.05/GB-month` (EBS) + `$3.65/month` (EIP) in wasted spend.

### Troubleshooting
- **EventBridge not triggering?** Ensure **AWS CloudTrail** has an active trail logging management events in the same region.
- **Bedrock `AccessDeniedException`?** Enable **Claude 3.5 Sonnet** model access in the Amazon Bedrock Console (`Model access` → `Manage model access`).
- **No SNS emails?** Confirm the subscription link sent to your email after subscribing to `CloudGuardAlerts`.

---

## Author

**Ankit Pandey** — *AWS Certified Solutions Architect – Associate | AWS Certified AI Practitioner*  
[GitHub](https://github.com/AnkitPandey4) | [LinkedIn](https://linkedin.com/in/ankit-pandey-1a1787341)