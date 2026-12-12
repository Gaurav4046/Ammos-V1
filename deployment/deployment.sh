#!/bin/bash
set -e

echo "================================================================="
echo "       AMMOS PRODUCTION PACKAGING DEPLOYMENT SCRIPT (LINUX)       "
echo "================================================================="

echo "📦 Step 1: Building & Launching Production Containers..."
docker-compose -f deployment/docker-compose.prod.yml --env-file deployment/.env.production up -d --build

echo "🌱 Step 2: Running Database Migrations & Seeds..."
docker exec -i ammos_backend_prod python -m database.seeds.seed_data

echo "🔍 Step 3: Verifying Production Health Probes..."
curl -s http://127.0.0.1:8000/healthz
echo ""
curl -s http://127.0.0.1:8000/ready
echo ""

echo "================================================================="
echo "🎉 AMMOS PRODUCTION DEPLOYMENT COMPLETE!"
echo "================================================================="
