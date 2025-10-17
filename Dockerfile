# Multi-service Dockerfile for easy deployment
FROM node:20-alpine as frontend-build
WORKDIR /app/frontend

# Copy package files and install dependencies
COPY frontend/package*.json ./
RUN npm ci --silent

# Copy source, fix permissions, and build
COPY frontend/ ./
RUN chmod +x node_modules/.bin/vite && node_modules/.bin/vite build

FROM python:3.11-slim
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./

# Copy built frontend
COPY --from=frontend-build /app/frontend/dist ./static

# Create startup script
RUN echo '#!/bin/bash\nexec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}' > start.sh
RUN chmod +x start.sh

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["./start.sh"]