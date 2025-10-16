# 🔒 HTTPS & Custom Domain Setup Guide

This guide covers setting up HTTPS and custom domains for your Checkers game across different cloud platforms.

## 🎯 Quick Setup Options

| Platform | SSL Method | Domain Management | Complexity |
|----------|------------|-------------------|------------|
| **Cloudflare** | Free Universal SSL | Cloudflare DNS | ⭐ Easy |
| **Azure Front Door** | Azure Managed SSL | Azure DNS | ⭐⭐ Medium |
| **AWS ALB + ACM** | AWS Certificate Manager | Route 53 | ⭐⭐⭐ Advanced |

---

## 🟦 Option 1: Cloudflare (Recommended for Beginners)

### Why Cloudflare?
- ✅ **Free SSL certificates**
- ✅ **Global CDN included**
- ✅ **DDoS protection**
- ✅ **Easy DNS management**
- ✅ **Works with any hosting provider**

### Setup Steps

1. **Deploy your application** (any cloud provider)
2. **Get your server IP address**
3. **Configure Cloudflare**:

```bash
# Edit the configuration file
nano .cloudflare/setup-cloudflare.sh

# Update these variables:
DOMAIN="yourdomain.com"
SUBDOMAIN="checkers"
SERVER_IP="YOUR_SERVER_IP"
API_TOKEN="YOUR_CLOUDFLARE_API_TOKEN"
ZONE_ID="YOUR_ZONE_ID"

# Run the setup script
chmod +x .cloudflare/setup-cloudflare.sh
./.cloudflare/setup-cloudflare.sh
```

4. **Manual Cloudflare Setup** (if script doesn't work):
   - Add A record: `checkers` → `YOUR_SERVER_IP` (Proxied ☁️)
   - SSL/TLS mode: **Full (strict)**
   - Page Rules: Force HTTPS
   - Firewall: Configure as needed

### Access Your App
- **Frontend**: `https://checkers.yourdomain.com`
- **Backend**: `https://checkers.yourdomain.com:8000` or `/api`

---

## 🟠 Option 2: AWS with Application Load Balancer + ACM

### Prerequisites
- Domain registered (can be outside AWS)
- Route 53 hosted zone (recommended)
- AWS CLI configured

### Setup Steps

```bash
# Deploy with HTTPS support
./scripts/deploy-aws.sh us-east-1 checkers-https checkers-game checkers.yourdomain.com Z1234567890ABC

# Parameters:
# - Region: us-east-1
# - Stack name: checkers-https
# - ECR repo: checkers-game
# - Domain: checkers.yourdomain.com
# - Hosted Zone ID: Z1234567890ABC (from Route 53)
```

### Manual ACM Certificate Setup
```bash
# Request certificate
aws acm request-certificate \
    --domain-name checkers.yourdomain.com \
    --validation-method DNS \
    --region us-east-1

# Get certificate ARN
aws acm list-certificates --region us-east-1

# Deploy with existing certificate
./scripts/deploy-aws.sh us-east-1 checkers-https checkers-game checkers.yourdomain.com Z1234567890ABC arn:aws:acm:us-east-1:123456789012:certificate/12345678-1234-1234-1234-123456789012
```

### DNS Validation
1. ACM will create DNS validation records
2. Add these records to your DNS provider
3. Certificate validates automatically (5-10 minutes)

---

## 🟦 Option 3: Azure Front Door + Custom Domain

### Prerequisites
- Domain registered
- Azure DNS zone (optional)

### Setup Steps

```powershell
# Deploy with HTTPS support
.\scripts\deploy-azure.ps1 -ResourceGroup "checkers-rg" -EnableHTTPS -DomainName "checkers.yourdomain.com"
```

### Manual Azure Setup
1. Deploy basic container instances first
2. Create Front Door resource
3. Add custom domain
4. Configure SSL certificate (Azure managed)
5. Set up routing rules

---

## 🌐 Domain Configuration

### Option A: Using Your Existing Domain Provider

1. **Get your application's IP/CNAME**:
   - Azure: Container group FQDN
   - AWS: Load balancer DNS name
   - Cloudflare: Your server IP

2. **Add DNS records**:
   ```
   Type: A or CNAME
   Name: checkers (or @)
   Value: YOUR_APP_ADDRESS
   TTL: 300 (5 minutes)
   ```

### Option B: Transfer Domain to Cloud Provider

**AWS Route 53**:
```bash
# Create hosted zone
aws route53 create-hosted-zone --name yourdomain.com --caller-reference $(date +%s)

# Get nameservers
aws route53 get-hosted-zone --id Z1234567890ABC
```

**Azure DNS**:
```bash
# Create DNS zone
az network dns zone create -g checkers-rg -n yourdomain.com

# Get nameservers
az network dns zone show -g checkers-rg -n yourdomain.com
```

---

## 🔧 Backend Configuration Updates

Update your backend to handle the new domain:

### Environment Variables
```bash
# Add to your .env file
CORS_ORIGINS=https://checkers.yourdomain.com,https://www.checkers.yourdomain.com
FRONTEND_URL=https://checkers.yourdomain.com
```

### Code Updates (already done in main.py)
```python
# CORS origins now support environment variables
cors_origins = os.getenv("CORS_ORIGINS", "...").split(",")
```

---

## 🧪 Testing Your HTTPS Setup

### SSL/TLS Testing
```bash
# Test SSL certificate
curl -I https://checkers.yourdomain.com

# Detailed SSL test
openssl s_client -connect checkers.yourdomain.com:443 -servername checkers.yourdomain.com

# Online SSL test
# Visit: https://www.ssllabs.com/ssltest/
```

### API Testing
```bash
# Test backend API
curl https://checkers.yourdomain.com/docs

# Test WebSocket (if applicable)
wscat -c wss://checkers.yourdomain.com/ws/test-game-id
```

### Frontend Testing
1. Open `https://checkers.yourdomain.com`
2. Check browser security indicators (🔒 lock icon)
3. Test all game functionality
4. Verify audio system works over HTTPS

---

## 🔒 Security Best Practices

### SSL/TLS Configuration
- **Minimum TLS version**: 1.2
- **Cipher suites**: Modern only
- **HSTS headers**: Enable
- **Certificate transparency**: Enable

### Cloudflare Security
```
SSL/TLS Mode: Full (strict)
Always Use HTTPS: On
Authenticated Origin Pulls: On (optional)
```

### AWS ALB Security
```
Security Policy: ELBSecurityPolicy-TLS-1-2-2017-01
Target Group Protocol: HTTPS (if backend supports)
```

### Content Security Policy
Add to your frontend:
```html
<meta http-equiv="Content-Security-Policy" content="default-src 'self' https:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';">
```

---

## 📊 Monitoring & Maintenance

### Certificate Renewal
- **Cloudflare**: Automatic (90 days)
- **AWS ACM**: Automatic if DNS validation
- **Azure**: Automatic for managed certificates

### Monitoring Tools
- **SSL expiry monitoring**: UptimeRobot, Pingdom
- **Performance**: GTmetrix, PageSpeed Insights
- **Security**: Security Headers, Mozilla Observatory

### Log Monitoring
```bash
# Cloudflare logs
# Access via Cloudflare dashboard

# AWS ALB logs
aws logs describe-log-groups --log-group-name-prefix /aws/elasticloadbalancing

# Azure Application Gateway logs
az monitor activity-log list --resource-group checkers-rg
```

---

## 🚨 Troubleshooting

### Common Issues

**Certificate not trusted**:
- Check certificate chain completeness
- Verify domain validation
- Clear browser cache

**Mixed content warnings**:
- Ensure all resources load over HTTPS
- Update API endpoints to use HTTPS
- Check WebSocket connections (use wss://)

**CORS errors**:
- Update backend CORS origins
- Include both www and non-www versions
- Verify protocol matches (https)

**Domain not resolving**:
- Check DNS propagation: `dig checkers.yourdomain.com`
- Verify nameserver configuration
- Wait for TTL expiry

### Emergency Rollback
```bash
# Cloudflare: Disable proxy (gray cloud)
# AWS: Update Route 53 to point to original ALB
# Azure: Remove custom domain from Front Door
```

---

## 💰 Cost Considerations

| Platform | SSL Cost | CDN Cost | DNS Cost |
|----------|----------|----------|----------|
| **Cloudflare** | Free | Free | Free |
| **AWS** | Free (ACM) | $0.085/GB | $0.50/zone/month |
| **Azure** | Free (managed) | $0.081/GB | $0.50/zone/month |

---

## ✅ Go-Live Checklist

- [ ] Domain purchased and accessible
- [ ] SSL certificate installed and valid
- [ ] DNS records configured correctly
- [ ] Backend CORS updated for new domain
- [ ] All HTTP traffic redirects to HTTPS
- [ ] API endpoints accessible via new domain
- [ ] WebSocket connections work over WSS
- [ ] Audio system functions over HTTPS
- [ ] Performance testing completed
- [ ] Security scan passed (A+ SSL rating)
- [ ] Monitoring and alerts configured
- [ ] Backup domain strategy prepared

---

## 🆘 Quick Commands Reference

```bash
# Test domain resolution
nslookup checkers.yourdomain.com
dig checkers.yourdomain.com

# Test SSL certificate
curl -I https://checkers.yourdomain.com
openssl s_client -connect checkers.yourdomain.com:443

# Test backend API
curl https://checkers.yourdomain.com/docs

# Check DNS propagation
# Visit: https://whatsmydns.net

# SSL test
# Visit: https://www.ssllabs.com/ssltest/
```

**Your Checkers game is now ready for production with HTTPS! 🎮🔒**