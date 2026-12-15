# Deploy with CloudFormation (CLI)

This document explains how to deploy the Find a Time application
using AWS CloudFormation, the AWS CLI, and S3.

## Prerequisites

You need the AWS CLI installed and configured with current AWS
Academy Learner Lab credentials in the [default] profile.
The commands below use region us-east-1.

## Create the Stack

`cloudformation.yaml` creates:

- A DynamoDB table named `FindATime`
- ALB security group allowing HTTP on port 80
- API security group allowing port 5000 from the ALB and SSH on port 22
- Launch template (`t3.micro`, `vockey`, `LabInstanceProfile`) with detailed monitoring
- Target group with health check path `/health`
- Application Load Balancer
- Auto Scaling group (minimum 1, desired 1, maximum 3) with target CPU utilization of 50%

```bash
bash deploy.sh
```

User data installs the application from the main branch and starts
Gunicorn with three workers using systemd. The application accesses
DynamoDB using credentials provided through `LabInstanceProfile`.

## After the Stack is Complete

Retrieve the load balancer DNS name from the stack outputs:

```bash
aws cloudformation describe-stacks \
    --region us-east-1 \
    --stack-name find-a-time \
    --query "Stacks[0].Outputs" \
    --output table
```

User data may still be running after the stack is complete.
Check that the API is healthy:

```bash
curl -i http://LOAD_BALANCER_DNS_NAME_HERE/health
```

## Deploy the Pages to S3

The S3 website bucket is separate from the CloudFormation
deployment of the API and database.

Create a copy of the static files from the project root:

```bash
mkdir -p /tmp/find-a-time-static
cp -R src/find_a_time/static/. /tmp/find-a-time-static/
nano /tmp/find-a-time-static/config.js
```

Set `DEPLOY_URL` in the copied configuration file:

```javascript
const DEPLOY_URL = "http://LOAD_BALANCER_DNS_NAME_HERE";
```

Choose a globally unique, lowercase bucket name and create the bucket:

```bash
BUCKET_NAME="find-a-time-static-your-unique-name"

aws s3api create-bucket \
    --bucket "$BUCKET_NAME" \
    --region us-east-1

aws s3 website "s3://$BUCKET_NAME" \
    --index-document index.html \
    --region us-east-1
```

Configure public read access:

```bash
aws s3api put-public-access-block \
    --bucket "$BUCKET_NAME" \
    --public-access-block-configuration \
    "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=false,RestrictPublicBuckets=false" \
    --region us-east-1
```

Create and apply the bucket policy:

```bash
cat > /tmp/find-a-time-bucket-policy.json <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::$BUCKET_NAME/*"
        }
    ]
}
EOF

aws s3api put-bucket-policy \
    --bucket "$BUCKET_NAME" \
    --policy file:///tmp/find-a-time-bucket-policy.json \
    --region us-east-1
```

Upload the static files and obtain the website URL:

```bash
aws s3 sync /tmp/find-a-time-static/ \
    "s3://$BUCKET_NAME/" \
    --region us-east-1

echo "http://$BUCKET_NAME.s3-website-us-east-1.amazonaws.com"
```

Only static frontend files should be uploaded to this public bucket.
The deployment uses HTTP.

## Delete the Deployment

Delete the API infrastructure:

```bash
aws cloudformation delete-stack \
    --region us-east-1 \
    --stack-name find-a-time

aws cloudformation wait stack-delete-complete \
    --region us-east-1 \
    --stack-name find-a-time
```

Deleting the stack also deletes the `FindATime` table and its contents.

To delete the website bucket and its contents, set `BUCKET_NAME`
to the name of the bucket created during deployment:

```bash
BUCKET_NAME="find-a-time-static-your-unique-name"

aws s3 rb "s3://$BUCKET_NAME" --force --region us-east-1
```

## Debugging

Connect to the affected EC2 instance using SSH or Systems Manager.

Check user data logs, service status, and application logs:

```bash
sudo less /var/log/cloud-init-output.log
systemctl status find-a-time-web.service
sudo journalctl -u find-a-time-web.service
```

Check the API directly:

```bash
curl -i http://localhost:5000/health
```

If the frontend cannot retrieve events, check `DEPLOY_URL` in
the deployed `config.js`.
