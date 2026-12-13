# Deploy with CloudFormation (CLI)

This document explains how to launch the Fnd a Time app with **AWS CloudFormation** and the **AWS CLI**. 


## Prerequisites

You need the **AWS CLI** installed and configured with current AWS Academy Learner Lab credentials in the `[default]` profile. The commands below use region `us-east-1`.


## Create the stack

`cloudformation.yaml` creates:

* A DynamoDB table named `FindATime`
* ALB security group: HTTP port 80 from anywhere
* API security group: port 5000 only from the ALB security group and SSH port 22 from anywhere
* Launch template(`t3.micro`, key `vockey`, `LabInstanceProfile`)
* Target group, health check path `/health`
* Application load balancer forwarding HTTP port 80 to the target group
* Auto Scaling group (minimum 1, desired 1, maximum 3) with a target tracking policy on average CPU utilization at 50

```bash
bash deploy.sh
```

User data installs the app and starts Gunicorn. Gunicorn calls Amazon DynamoDB with `LabInstanceProfile`. 


## After the stack is complete

Read the load balancer DNS name from the stack output:

```bash
aws cloudformation describe-stacks \
    --region us-east-1 \
    --stack-name find-a-time \
    --query "Stacks[0].Outputs" \
    --output table
```

**CREATE_COMPLETE does not mean the app is ready.** User data still installs packages, clones the repo, and starts Gunicorn. Wait a few minutes, then:

```bash
curl -s http://LOAD_BALANCER_DNS_NAME_HERE/health
```

A 200 response indicates that the Flask health endpoint considers the application healthy, including its database connectivity check. 


## Delete the stack

To delete the stack:

```bash
aws cloudformation delete-stack \
    --region us-east-1 \
    --stack-name find-a-time

aws cloudformation wait stack-delete-complete \
    --region us-east-1 \
    --stack-name find-a-time
```

Deleting this stack removes the Auto Scaling group and its instances, the load balancer, the target group, the launch template, both security groups, and the `FindATime` table. It does not delete the static S3 bucket. 
