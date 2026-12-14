#!/bin/bash
set -euo pipefail

REGION="us-east-1"

VPC_ID=$(aws ec2 describe-vpcs \
  --region "$REGION" \
  --filters Name=is-default,Values=true \
  --query 'Vpcs[0].VpcId' \
  --output text)

SUBNET_A=$(aws ec2 describe-subnets \
  --region "$REGION" \
  --filters Name=vpc-id,Values="$VPC_ID" Name=default-for-az,Values=true Name=availability-zone,Values=us-east-1a \
  --query 'Subnets[0].SubnetId' \
  --output text)

SUBNET_B=$(aws ec2 describe-subnets \
  --region "$REGION" \
  --filters Name=vpc-id,Values="$VPC_ID" Name=default-for-az,Values=true Name=availability-zone,Values=us-east-1b \
  --query 'Subnets[0].SubnetId' \
  --output text)

aws cloudformation deploy \
  --region "$REGION" \
  --template-file cloudformation.yaml \
  --stack-name find-a-time \
  --parameter-overrides \
    VpcId="$VPC_ID" \
    SubnetIds="$SUBNET_A,$SUBNET_B"
    