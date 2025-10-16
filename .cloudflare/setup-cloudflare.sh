#!/bin/bash
# Cloudflare DNS Setup Script using Cloudflare API
# Prerequisites: Cloudflare API token with Zone:Edit permissions

# Configuration
DOMAIN="yourdomain.com"
SUBDOMAIN="checkers"
SERVER_IP="YOUR_SERVER_IP"
API_TOKEN="YOUR_CLOUDFLARE_API_TOKEN"
ZONE_ID="YOUR_ZONE_ID"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Setting up Cloudflare DNS for Checkers Game${NC}"

# Function to make Cloudflare API calls
cloudflare_api() {
    curl -s -X "$1" "https://api.cloudflare.com/v4/zones/$ZONE_ID/dns_records$2" \
        -H "Authorization: Bearer $API_TOKEN" \
        -H "Content-Type: application/json" \
        "$3"
}

# Check if zone exists and API token is valid
echo -e "${YELLOW}🔍 Validating Cloudflare credentials...${NC}"
ZONE_CHECK=$(curl -s -X GET "https://api.cloudflare.com/v4/zones/$ZONE_ID" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json")

if echo "$ZONE_CHECK" | grep -q '"success":true'; then
    echo -e "${GREEN}✅ Cloudflare credentials validated${NC}"
else
    echo -e "${RED}❌ Invalid Cloudflare credentials. Please check your API token and Zone ID.${NC}"
    exit 1
fi

# Create A record for main application
echo -e "${YELLOW}📝 Creating A record for $SUBDOMAIN.$DOMAIN...${NC}"
A_RECORD_RESPONSE=$(cloudflare_api "POST" "" \
    -d "{
        \"type\": \"A\",
        \"name\": \"$SUBDOMAIN\",
        \"content\": \"$SERVER_IP\",
        \"ttl\": 1,
        \"proxied\": true
    }")

if echo "$A_RECORD_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✅ A record created successfully${NC}"
else
    echo -e "${RED}❌ Failed to create A record${NC}"
    echo "$A_RECORD_RESPONSE"
fi

# Create CNAME record for API subdomain (optional)
echo -e "${YELLOW}📝 Creating CNAME record for api.$SUBDOMAIN.$DOMAIN...${NC}"
CNAME_RECORD_RESPONSE=$(cloudflare_api "POST" "" \
    -d "{
        \"type\": \"CNAME\",
        \"name\": \"api.$SUBDOMAIN\",
        \"content\": \"$SUBDOMAIN.$DOMAIN\",
        \"ttl\": 1,
        \"proxied\": true
    }")

if echo "$CNAME_RECORD_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✅ CNAME record created successfully${NC}"
else
    echo -e "${YELLOW}⚠️  CNAME record might already exist or failed to create${NC}"
fi

# Configure SSL settings
echo -e "${YELLOW}🔒 Configuring SSL settings...${NC}"
SSL_RESPONSE=$(curl -s -X PATCH "https://api.cloudflare.com/v4/zones/$ZONE_ID/settings/ssl" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"value":"full"}')

if echo "$SSL_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✅ SSL configured to Full mode${NC}"
else
    echo -e "${YELLOW}⚠️  SSL configuration might have failed${NC}"
fi

# Enable Always Use HTTPS
echo -e "${YELLOW}🔒 Enabling Always Use HTTPS...${NC}"
HTTPS_RESPONSE=$(curl -s -X PATCH "https://api.cloudflare.com/v4/zones/$ZONE_ID/settings/always_use_https" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"value":"on"}')

if echo "$HTTPS_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✅ Always Use HTTPS enabled${NC}"
else
    echo -e "${YELLOW}⚠️  Always Use HTTPS configuration might have failed${NC}"
fi

# Create Page Rules for API routing
echo -e "${YELLOW}📋 Creating Page Rules...${NC}"

# Page Rule 1: Force HTTPS
PAGE_RULE_1=$(curl -s -X POST "https://api.cloudflare.com/v4/zones/$ZONE_ID/pagerules" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{
        \"targets\": [{
            \"target\": \"url\",
            \"constraint\": {
                \"operator\": \"matches\",
                \"value\": \"http://*$SUBDOMAIN.$DOMAIN/*\"
            }
        }],
        \"actions\": [{
            \"id\": \"always_use_https\"
        }],
        \"priority\": 1,
        \"status\": \"active\"
    }")

echo -e "${GREEN}✅ DNS and SSL configuration completed!${NC}"
echo -e "${GREEN}🌐 Your application will be available at: https://$SUBDOMAIN.$DOMAIN${NC}"
echo -e "${YELLOW}⏰ Note: DNS propagation may take up to 24 hours${NC}"
echo -e "${YELLOW}🔧 Backend API will be available at: https://$SUBDOMAIN.$DOMAIN/api${NC}"

# Test DNS resolution
echo -e "${YELLOW}🧪 Testing DNS resolution...${NC}"
if nslookup "$SUBDOMAIN.$DOMAIN" >/dev/null 2>&1; then
    echo -e "${GREEN}✅ DNS resolution working${NC}"
else
    echo -e "${YELLOW}⏳ DNS not yet propagated, please wait a few minutes${NC}"
fi

echo -e "${GREEN}🎉 Cloudflare setup completed successfully!${NC}"