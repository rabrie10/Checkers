# ☁️ Cloud Deployment Guide for Checkers Game

This guide provides comprehensive instructions for deploying the Checkers game to major cloud platforms.

## 🎯 Quick Start Options

| Platform | Complexity | Cost | Setup Time |
|----------|------------|------|------------|
| **Azure Container Instances** | ⭐⭐ Easy | $ Low | 15 min |
| **AWS ECS Fargate** | ⭐⭐⭐ Medium | $$ Medium | 30 min |
| **Google Cloud Run** | ⭐⭐ Easy | $ Low | 20 min |

## 🔧 Prerequisites

- Docker and Docker Compose installed
- Cloud provider account (Azure/AWS/GCP)
- GitHub account for CI/CD
- Domain name (optional, for custom URLs)

---

## 🟦 Azure Deployment

### Option 1: Automated with GitHub Actions

1. **Fork the repository** and enable GitHub Actions

2. **Set up Azure credentials:**
   ```powershell
   # Create service principal
   az ad sp create-for-rbac --name "CheckersGameSP" --role contributor --scopes /subscriptions/YOUR_SUBSCRIPTION_ID --sdk-auth
   ```

3. **Add GitHub Secrets:**
   - `AZURE_CREDENTIALS` - Output from step 2
   - `AZURE_SUBSCRIPTION_ID` - Your Azure subscription ID
   - `ACR_USERNAME` - Container registry username
   - `ACR_PASSWORD` - Container registry password

4. **Push to main branch** - GitHub Actions will automatically deploy

### Option 2: Manual Deployment

```powershell
# Clone and navigate
git clone YOUR_REPO_URL
cd Checkers

# Run deployment script
.\scripts\deploy-azure.ps1 -ResourceGroup "checkers-rg" -Location "eastus"
```

### Azure Access URLs
- **Frontend**: `http://checkers-game-UNIQUE.eastus.azurecontainer.io`
- **Backend**: `http://checkers-game-UNIQUE.eastus.azurecontainer.io:8000`
- **API Docs**: `http://checkers-game-UNIQUE.eastus.azurecontainer.io:8000/docs`

---

## 🟠 AWS Deployment

### Option 1: Automated with GitHub Actions

1. **Set up AWS credentials** in GitHub Secrets:
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`

2. **Push to main branch** with AWS workflow enabled

### Option 2: Manual Deployment

```bash
# Make script executable
chmod +x scripts/deploy-aws.sh

# Deploy to AWS
./scripts/deploy-aws.sh us-east-1 checkers-game-stack checkers-game
```

### AWS Access URLs
- **Frontend**: `http://checkers-alb-UNIQUE.us-east-1.elb.amazonaws.com`
- **Backend**: `http://checkers-alb-UNIQUE.us-east-1.elb.amazonaws.com:8000`

---

## 🟢 Google Cloud Deployment

### Cloud Run Deployment

```bash
# Set project and region
gcloud config set project YOUR_PROJECT_ID
gcloud config set run/region us-central1

# Build and deploy backend
cd backend
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/checkers-backend
gcloud run deploy checkers-backend --image gcr.io/YOUR_PROJECT_ID/checkers-backend --platform managed --allow-unauthenticated

# Build and deploy frontend
cd ../frontend
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/checkers-frontend
gcloud run deploy checkers-frontend --image gcr.io/YOUR_PROJECT_ID/checkers-frontend --platform managed --allow-unauthenticated
```

---

## 🔒 Security Configuration

### Environment Variables

Create `.env.production` files for each environment:

```bash
# Production Backend
NODE_ENV=production
CORS_ORIGINS=https://your-frontend-url.com
JWT_SECRET=your-super-secure-secret-here
DATABASE_URL=your-production-database-url
```

### HTTPS Setup

For production, configure SSL/TLS:

**Azure**: Use Application Gateway or Azure Front Door
**AWS**: Use Application Load Balancer with ACM certificates
**GCP**: Cloud Run provides HTTPS automatically

---

## 📊 Monitoring & Logging

### Azure
- **Application Insights** for monitoring
- **Log Analytics** for centralized logging
- **Azure Monitor** for alerts

### AWS
- **CloudWatch** for logging and monitoring
- **X-Ray** for distributed tracing
- **CloudTrail** for audit logs

### GCP
- **Cloud Logging** for centralized logs
- **Cloud Monitoring** for metrics
- **Error Reporting** for error tracking

---

## 🚀 CI/CD Pipeline Features

### Included Workflows
- ✅ **Automated testing** on PR
- ✅ **Multi-stage builds** (test → build → deploy)
- ✅ **Container image scanning**
- ✅ **Zero-downtime deployments**
- ✅ **Rollback capabilities**
- ✅ **Environment promotion** (staging → production)

### Workflow Triggers
- `push` to `main` → Production deployment
- `pull_request` → Testing and preview
- Manual trigger → Choose environment

---

## 💰 Cost Optimization

### Azure
- Use **B1s** instances for small workloads
- **Reserved instances** for 30-70% savings
- **Auto-scaling** to handle traffic spikes

### AWS
- **Fargate Spot** for non-critical workloads
- **CloudWatch** to monitor and optimize resources
- **AWS Cost Explorer** for cost analysis

### GCP
- **Cloud Run** scales to zero (pay per request)
- **Sustained use discounts** automatically applied
- **Committed use contracts** for predictable workloads

---

## 🔧 Troubleshooting

### Common Issues

**Container fails to start:**
```bash
# Check logs
docker logs CONTAINER_ID
# Azure
az container logs --name checkers-game --resource-group checkers-rg
# AWS
aws ecs describe-tasks --cluster checkers-cluster --tasks TASK_ARN
```

**CORS errors:**
- Verify frontend URL in backend CORS configuration
- Check environment variables are properly set

**Database connection issues:**
- Ensure connection strings are correct
- Verify network security groups allow database access

### Health Check Endpoints

- **Backend Health**: `GET /health`
- **Database Health**: `GET /health/db`
- **Frontend**: Returns 200 on any valid route

---

## 📈 Scaling Considerations

### Horizontal Scaling
- **Azure**: Increase container instances
- **AWS**: Adjust ECS service desired count
- **GCP**: Cloud Run auto-scales based on requests

### Database Scaling
- Consider **PostgreSQL** or **MySQL** for production
- Use **Redis** for session storage and caching
- Implement **connection pooling**

### CDN Integration
- **Azure CDN** for static assets
- **CloudFront** for AWS deployments
- **Cloud CDN** for Google Cloud

---

## 🎮 Go Live Checklist

- [ ] Domain name configured
- [ ] SSL certificate installed
- [ ] Environment variables set
- [ ] Database backups configured
- [ ] Monitoring alerts set up
- [ ] CI/CD pipeline tested
- [ ] Security scan passed
- [ ] Performance testing completed
- [ ] Documentation updated

---

## 🆘 Support

For deployment issues:
1. Check the workflow logs in GitHub Actions
2. Review cloud provider logs
3. Verify all secrets and environment variables
4. Test locally with `docker-compose` first

**Happy Gaming! 🎮**