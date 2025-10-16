# Cloudflare Configuration for Checkers Game
# This file configures Cloudflare for SSL termination and domain management

# DNS Records Configuration
# Add these DNS records in your Cloudflare dashboard:

# A Record for main domain
# Name: @ (or checkers)
# IPv4: YOUR_SERVER_IP_ADDRESS
# Proxy status: Proxied (orange cloud)

# CNAME Record for API subdomain (optional)
# Name: api
# Target: checkers.yourdomain.com
# Proxy status: Proxied (orange cloud)

# Cloudflare Page Rules for Checkers Game
# Rule 1: Force HTTPS
# URL: http://*checkers.yourdomain.com/*
# Settings: Always Use HTTPS

# Rule 2: API Routing
# URL: checkers.yourdomain.com/api/*
# Settings: 
#   - Forwarding URL: 301 - https://checkers.yourdomain.com:8000/$1

# Rule 3: WebSocket Support
# URL: checkers.yourdomain.com/ws/*
# Settings:
#   - Forwarding URL: 301 - wss://checkers.yourdomain.com:8000/ws/$1

# SSL/TLS Configuration
# Mode: Full (strict) - Recommended for production
# Edge Certificates: Universal SSL (Free)
# Custom hostname (if using subdomain): checkers.yourdomain.com

# Security Settings
# Security Level: Medium
# Challenge Passage: 1 hour
# Browser Integrity Check: On
# Always Online: On

# Performance Settings
# Auto Minify: CSS, JavaScript, HTML
# Brotli: On
# Rocket Loader: Off (can interfere with React)
# Mirage: On
# Polish: Lossless

# Caching Settings
# Browser Cache TTL: 4 hours
# Caching Level: Standard
# Query String Sort: On

# Firewall Rules (optional)
# Rule 1: Block bad bots
# Expression: (cf.client.bot) and not (cf.verified_bot_category in {"Search Engine" "Social Media"})
# Action: Block

# Origin Rules
# If using non-standard ports (like 8000 for API):
# Host Header Override: checkers.yourdomain.com
# Resolve Override: YOUR_ACTUAL_SERVER_IP