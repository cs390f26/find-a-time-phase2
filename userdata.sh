#!/bin/bash

# Exit if a command fails, an undefined variable is used,
# or a command in a pipeline fails.
set -euo pipefail

APP_DIR="/opt/find-a-time"
ENV_FILE="/etc/find-a-time.env"

REPO_URL="https:""//github.com/cs390f26/find-a-time-phase2.git"
WEB_HEALTH_URL="http:""//127.0.0.1:5000/health"

echo "Starting Find a Time deployment..."

# ------------------------------------------------------------
# 1. Install operating-system dependencies.
# ------------------------------------------------------------

dnf install -y \
    git \
    python3.12 \
    python3.12-pip
# ------------------------------------------------------------
# 2. Clone the application from GitHub.
# ------------------------------------------------------------

git clone \
    --branch main \
    --single-branch \
    "$REPO_URL" \
    "$APP_DIR"

# The application services run as ec2-user.
chown -R ec2-user:ec2-user "$APP_DIR"

# ------------------------------------------------------------
# # ------------------------------------------------------------

# ------------------------------------------------------------
# 3. Create the Python virtual environment and install the app.
# ------------------------------------------------------------

sudo -u ec2-user \
    /usr/bin/python3.12 -m venv "$APP_DIR/.venv"

sudo -u ec2-user \
    "$APP_DIR/.venv/bin/pip" install \
    -r "$APP_DIR/requirements.txt"

sudo -u ec2-user \
    "$APP_DIR/.venv/bin/pip" install \
    -e "$APP_DIR"


# ------------------------------------------------------------
# 4.  Create the application environment configuration.
# ------------------------------------------------------------

cat > "$ENV_FILE" <<EOF_ENV
AWS_DEFAULT_REGION=us-east-1
FIND_A_TIME_TABLE_NAME=FindATime
EOF_ENV

chown root:ec2-user "$ENV_FILE"
chmod 640 "$ENV_FILE"

# ------------------------------------------------------------
# 5. Install the systemd service definitions.
# ------------------------------------------------------------

cp \
    "$APP_DIR/deploy/find-a-time-web.service" \
    /etc/systemd/system/find-a-time-web.service

systemctl daemon-reload

systemctl enable find-a-time-web.service

# ------------------------------------------------------------

# ------------------------------------------------------------

# ------------------------------------------------------------
# 6. Start the Gunicorn web service.
# ------------------------------------------------------------

systemctl start find-a-time-web.service

# ------------------------------------------------------------
# 7. Verify that the complete application is responding.
# ------------------------------------------------------------

WEB_READY=false

for attempt in {1..30}; do
    if curl \
        --fail \
        --silent \
        "$WEB_HEALTH_URL"
    then
        WEB_READY=true
        echo
        break
    fi

    sleep 1
done

if [ "$WEB_READY" != "true" ]; then
    echo "Find a Time web application did not become ready."
    exit 1
fi

echo "Find a Time deployment completed successfully."
