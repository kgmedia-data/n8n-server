#!/bin/bash

set -e

# --- 1. Variable Definition ---
DEPLOY_DIR="/home/ubuntu/n8n-stag" 

echo "Starting n8n deployment to $EC2_IP..."

# --- 2. Navigasi dan Pull Kode Terbaru ---
mkdir -p $DEPLOY_DIR
cd $DEPLOY_DIR

# Pull latest code
git pull origin main

# --- 3. Create .env file  ---
echo "Creating file .env with secrets..."
cat > .env << EOF
# --- n8n Core Settings ---
N8N_HOST=$N8N_HOST
N8N_PROTOCOL=$N8N_PROTOCOL
WEBHOOK_URL=$N8N_PROTOCOL://$N8N_HOST:5678
GENERIC_TIMEZONE=$GENERIC_TIMEZONE

# --- Security/Credentials ---
N8N_BASIC_AUTH_ACTIVE=true
N8N_BASIC_AUTH_USER=$N8N_USER
N8N_BASIC_AUTH_PASSWORD=$N8N_PASSWORD

GOOGLE_STORAGE_PROJECT_ID=$GOOGLE_STORAGE_PROJECT_ID
GOOGLE_STORAGE_BUCKET_ID=$GOOGLE_STORAGE_BUCKET_ID
EPAPER_SOCKS5_PROXY=$EPAPER_SOCKS5_PROXY
BROWSERLESS_TOKEN=$BROWSERLESS_TOKEN
GCP_SA_KEY=$GCP_SA_KEY
EOF

# --- 4. Run Docker Compose ---
echo "Running n8n service..."
docker-compose up -d --build --remove-orphans

# --- 5. Check Status ---
echo "N8N container status:"
docker ps -f name=n8n

echo "Deployment finished successfully."