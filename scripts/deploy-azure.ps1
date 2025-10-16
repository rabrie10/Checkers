# Azure Deployment Script with HTTPS Support
# Prerequisites: Azure CLI installed and logged in

param(
    [string]$ResourceGroup = "checkers-rg",
    [string]$Location = "eastus",
    [string]$RegistryName = "checkersregistry",
    [string]$ContainerGroup = "checkers-game",
    [string]$DomainName = "",
    [switch]$EnableHTTPS = $false
)

Write-Host "🚀 Starting Azure deployment..." -ForegroundColor Green

# Create resource group
Write-Host "📁 Creating resource group..." -ForegroundColor Yellow
az group create --name $ResourceGroup --location $Location

# Create container registry
Write-Host "📦 Creating container registry..." -ForegroundColor Yellow
az acr create --resource-group $ResourceGroup --name $RegistryName --sku Basic --admin-enabled true

# Build and push images
Write-Host "🏗️ Building and pushing backend image..." -ForegroundColor Yellow
Set-Location "..\backend"
az acr build --registry $RegistryName --image checkers-backend:latest .

Write-Host "🏗️ Building and pushing frontend image..." -ForegroundColor Yellow
Set-Location "..\frontend"
az acr build --registry $RegistryName --image checkers-frontend:latest .

# Deploy container group
Write-Host "🚀 Deploying container group..." -ForegroundColor Yellow
Set-Location "..\.azure"
az deployment group create `
    --resource-group $ResourceGroup `
    --template-file azure-deploy.json `
    --parameters containerGroupName=$ContainerGroup containerRegistryName=$RegistryName

# Get the public IP
$fqdn = az container show --name $ContainerGroup --resource-group $ResourceGroup --query ipAddress.fqdn --output tsv

if ($EnableHTTPS -and $DomainName) {
    Write-Host "🔒 Setting up HTTPS with custom domain..." -ForegroundColor Yellow
    
    # Deploy Front Door for HTTPS
    az deployment group create `
        --resource-group $ResourceGroup `
        --template-file azure-frontdoor.json `
        --parameters frontDoorName="$ContainerGroup-fd" customDomainName=$DomainName backendHostName=$fqdn
    
    $frontDoorFqdn = az deployment group show `
        --resource-group $ResourceGroup `
        --name azure-frontdoor `
        --query properties.outputs.frontDoorEndpointHostName.value `
        --output tsv
    
    Write-Host "✅ Deployment complete with HTTPS!" -ForegroundColor Green
    Write-Host "🌐 Frontend (HTTPS): https://$DomainName" -ForegroundColor Cyan
    Write-Host "🔧 Backend API (HTTPS): https://$DomainName/api" -ForegroundColor Cyan
    Write-Host "📚 API Docs (HTTPS): https://$DomainName/docs" -ForegroundColor Cyan
    Write-Host "🔗 Front Door FQDN: https://$frontDoorFqdn" -ForegroundColor Cyan
    
    Write-Host "⚠️  Please configure DNS:" -ForegroundColor Yellow
    Write-Host "   Add CNAME record: $DomainName -> $frontDoorFqdn" -ForegroundColor Yellow
    
} else {
    Write-Host "✅ Deployment complete!" -ForegroundColor Green
    Write-Host "🌐 Frontend: http://$fqdn" -ForegroundColor Cyan
    Write-Host "🔧 Backend API: http://$fqdn:8000" -ForegroundColor Cyan
    Write-Host "📚 API Docs: http://$fqdn:8000/docs" -ForegroundColor Cyan
    
    if (-not $DomainName) {
        Write-Host "💡 To enable HTTPS, run with -EnableHTTPS -DomainName 'your-domain.com'" -ForegroundColor Yellow
    }
}