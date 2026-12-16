#!/usr/bin/env bash
#
# Read-only AWS inventory for the Student Study Planner project.
#
# Uses the default AWS credential provider chain (for example an EC2 instance
# role) and never stores or prints credentials. All operations below are
# Describe/Get calls only; this script does not create, modify, or delete
# AWS resources.

set -Eeuo pipefail

export AWS_PAGER=""
export AWS_CLI_AUTO_PROMPT="off"

DEFAULT_REGION="us-east-1"
REGION="$DEFAULT_REGION"
BUCKET="${S3_BUCKET_NAME:-}"

usage() {
  cat <<'EOF'
Usage: scripts/aws/inspect-resources.sh [OPTIONS]

Read-only inventory of EC2 instances, EBS volumes/snapshots, and S3 bucket
versioning/public-access settings. Uses the default AWS credential chain.

Options:
  --region REGION   AWS region to inspect (default: us-east-1)
  --bucket BUCKET   S3 bucket name (or set S3_BUCKET_NAME)
  -h, --help        Show this help and exit

Examples:
  scripts/aws/inspect-resources.sh --bucket my-study-bucket
  S3_BUCKET_NAME=my-study-bucket scripts/aws/inspect-resources.sh --region us-east-1

Exit codes:
  0   Success
  1   AWS CLI operation failed
  2   Invalid arguments or missing bucket name
  127 AWS CLI is not installed
EOF
}

usage_error() {
  printf 'Error: %s\n' "$*" >&2
  printf 'Use --help for usage information.\n' >&2
  exit 2
}

require_aws_cli() {
  if ! command -v aws >/dev/null 2>&1; then
    printf 'Error: AWS CLI (aws) was not found in PATH.\n' >&2
    printf 'Install AWS CLI v2 before running this script.\n' >&2
    exit 127
  fi
}

# Run one read-only AWS CLI operation and fail with a concise message.
run_aws() {
  local description="$1"
  shift

  if ! aws "$@"; then
    printf 'Error: %s failed. Check AWS credentials, region, and permissions.\n' \
      "$description" >&2
    exit 1
  fi
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --region)
      [[ $# -ge 2 && -n "$2" ]] || usage_error "--region requires a value"
      REGION="$2"
      shift 2
      ;;
    --region=*)
      REGION="${1#*=}"
      [[ -n "$REGION" ]] || usage_error "--region requires a value"
      shift
      ;;
    --bucket)
      [[ $# -ge 2 && -n "$2" ]] || usage_error "--bucket requires a value"
      BUCKET="$2"
      shift 2
      ;;
    --bucket=*)
      BUCKET="${1#*=}"
      [[ -n "$BUCKET" ]] || usage_error "--bucket requires a value"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage_error "unknown argument: $1"
      ;;
  esac
done

[[ -n "$REGION" ]] || usage_error "AWS region must not be empty"
[[ -n "$BUCKET" ]] || usage_error \
  "S3 bucket name is required. Use --bucket NAME or set S3_BUCKET_NAME."

[[ "$REGION" != -* ]] || usage_error "AWS region must not start with '-'"
[[ "$BUCKET" != -* ]] || usage_error "S3 bucket name must not start with '-'"
[[ "$REGION" =~ ^[a-z]{2}(-[a-z]+)+-[0-9]+$ ]] || usage_error \
  "Invalid AWS region format: $REGION"
[[ "$BUCKET" =~ ^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$ ]] || usage_error \
  "Invalid S3 bucket name format: $BUCKET"

require_aws_cli

printf 'Read-only AWS inventory\n'
printf 'Region: %s\n' "$REGION"
printf 'S3 bucket: %s\n\n' "$BUCKET"

printf '== EC2 instances ==\n'
# Read-only EC2 inventory: state, size, and network placement.
run_aws "EC2 instance inventory" ec2 describe-instances \
  --region "$REGION" \
  --query 'Reservations[].Instances[].{InstanceId:InstanceId,State:State.Name,InstanceType:InstanceType,AvailabilityZone:Placement.AvailabilityZone}' \
  --output table

printf '\n== EBS volumes ==\n'
# Read-only EBS inventory: attached volumes, size/type, and source snapshots.
run_aws "EBS volume inventory" ec2 describe-volumes \
  --region "$REGION" \
  --query 'Volumes[].{VolumeId:VolumeId,State:State,Size:Size,VolumeType:VolumeType,AvailabilityZone:AvailabilityZone,SnapshotId:SnapshotId,Attachments:Attachments[].{InstanceId:InstanceId,Device:Device,State:State}}' \
  --output table

printf '\n== EBS snapshots owned by this account ==\n'
# Read-only snapshot inventory limited to snapshots owned by the caller.
run_aws "EBS snapshot inventory" ec2 describe-snapshots \
  --region "$REGION" \
  --owner-ids self \
  --query 'Snapshots[].{SnapshotId:SnapshotId,VolumeId:VolumeId,State:State,StartTime:StartTime,VolumeSize:VolumeSize}' \
  --output table

printf '\n== S3 bucket versioning ==\n'
# Read-only S3 versioning configuration for the configured bucket.
run_aws "S3 bucket versioning inspection" s3api get-bucket-versioning \
  --region "$REGION" \
  --bucket "$BUCKET" \
  --output json

printf '\n== S3 Block Public Access ==\n'
# Missing bucket-level configuration is a valid inventory result, not a
# credentials or permissions failure.
if ! bpa_output="$(aws s3api get-public-access-block \
    --region "$REGION" \
    --bucket "$BUCKET" \
    --output json 2>&1)"; then
  if [[ "$bpa_output" == *"NoSuchPublicAccessBlockConfiguration"* ]]; then
    printf 'Block Public Access is not configured for bucket: %s\n' "$BUCKET"
  else
    printf '%s\n' "$bpa_output" >&2
    printf 'Error: S3 Block Public Access inspection failed. Check AWS credentials, region, and permissions.\n' >&2
    exit 1
  fi
else
  printf '%s\n' "$bpa_output"
fi

printf '\nRead-only inventory completed successfully.\n'
