# AMMOS Production Deployment Script (Windows PowerShell)

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "       AMMOS PRODUCTION PACKAGING DEPLOYMENT SCRIPT (WINDOWS)     " -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan

Write-Host "📦 Step 1: Building & Launching Production Containers..." -ForegroundColor Yellow
docker-compose -f deployment/docker-compose.prod.yml --env-file deployment/.env.production up -d --build

Write-Host "🌱 Step 2: Running Database Migrations & Seeds..." -ForegroundColor Yellow
docker exec -i ammos_backend_prod python -m database.seeds.seed_data

Write-Host "🔍 Step 3: Verifying Production Health Probes..." -ForegroundColor Yellow
$h = Invoke-RestMethod -Uri "http://127.0.0.1:8000/healthz"
$r = Invoke-RestMethod -Uri "http://127.0.0.1:8000/ready"

Write-Host "   Healthz : $($h.status)" -ForegroundColor Green
Write-Host "   Ready   : $($r.status)" -ForegroundColor Green

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "🎉 AMMOS PRODUCTION DEPLOYMENT COMPLETE!" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan
