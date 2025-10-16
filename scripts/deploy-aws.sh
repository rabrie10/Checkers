#!/bin/bash
# AWS Deployment Script with HTTPS Support
# Prerequisites: AWS CLI installed and configured

REGION=${1:-us-east-1}
STACK_NAME=${2:-checkers-game-stack}
ECR_REPO=${3:-checkers-game}
DOMAIN_NAME=${4:-""}
HOSTED_ZONE_ID=${5:-""}
CERTIFICATE_ARN=${6:-""}

echo "🚀 Starting AWS deployment..."

# Create ECR repository if it doesn't exist
echo "📦 Creating ECR repository..."
aws ecr describe-repositories --repository-names $ECR_REPO --region $REGION 2>/dev/null || \
aws ecr create-repository --repository-name $ECR_REPO --region $REGION

# Get ECR login
echo "🔑 Logging into ECR..."
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $(aws sts get-caller-identity --query Account --output text).dkr.ecr.$REGION.amazonaws.com

# Build and push backend
echo "🏗️ Building and pushing backend image..."
cd ../backend
BACKEND_IMAGE=$(aws sts get-caller-identity --query Account --output text).dkr.ecr.$REGION.amazonaws.com/$ECR_REPO:backend-latest
docker build -t $BACKEND_IMAGE .
docker push $BACKEND_IMAGE

# Build and push frontend
echo "🏗️ Building and pushing frontend image..."
cd ../frontend
FRONTEND_IMAGE=$(aws sts get-caller-identity --query Account --output text).dkr.ecr.$REGION.amazonaws.com/$ECR_REPO:frontend-latest
docker build -t $FRONTEND_IMAGE .
docker push $FRONTEND_IMAGE

# Deploy CloudFormation stack
echo "🚀 Deploying CloudFormation stack..."
cd ../.aws

# Choose template based on whether HTTPS is requested
if [ -n "$DOMAIN_NAME" ] && [ -n "$HOSTED_ZONE_ID" ]; then
    echo "🔒 Deploying with HTTPS support..."
    TEMPLATE_FILE="cloudformation-https.json"
    PARAMETERS="ImageTag=latest DomainName=$DOMAIN_NAME HostedZoneId=$HOSTED_ZONE_ID"
    
    if [ -n "$CERTIFICATE_ARN" ]; then
        PARAMETERS="$PARAMETERS CertificateArn=$CERTIFICATE_ARN"
    fi
else
    echo "📝 Deploying without HTTPS (use HTTP only)..."
    TEMPLATE_FILE="cloudformation.json"
    PARAMETERS="ImageTag=latest"
fi

aws cloudformation deploy \
    --template-file $TEMPLATE_FILE \
    --stack-name $STACK_NAME \
    --parameter-overrides $PARAMETERS \
    --capabilities CAPABILITY_IAM \
    --region $REGION

# Get outputs
if [ -n "$DOMAIN_NAME" ]; then
    # HTTPS deployment
    CUSTOM_DOMAIN_URL=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --query 'Stacks[0].Outputs[?OutputKey==`CustomDomainURL`].OutputValue' \
        --output text \
        --region $REGION 2>/dev/null)
    
    LOAD_BALANCER_DNS=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --query 'Stacks[0].Outputs[?OutputKey==`LoadBalancerDNS`].OutputValue' \
        --output text \
        --region $REGION)
    
    CERTIFICATE_ARN_OUTPUT=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --query 'Stacks[0].Outputs[?OutputKey==`CertificateArn`].OutputValue' \
        --output text \
        --region $REGION 2>/dev/null)
    
    echo "✅ HTTPS Deployment complete!"
    echo "🌐 Custom Domain (HTTPS): $CUSTOM_DOMAIN_URL"
    echo "🔧 Backend API (HTTPS): $CUSTOM_DOMAIN_URL/api"
    echo "📚 API Docs (HTTPS): $CUSTOM_DOMAIN_URL/docs"
    echo "🔗 Load Balancer DNS: https://$LOAD_BALANCER_DNS"
    echo "🔒 Certificate ARN: $CERTIFICATE_ARN_OUTPUT"
    
    if [ -z "$CERTIFICATE_ARN" ]; then
        echo "⚠️  Certificate validation required:"
        echo "   Check Route 53 for DNS validation records"
        echo "   Certificate validation may take 5-10 minutes"
    fi
    
else
    # HTTP deployment
    LOAD_BALANCER_DNS=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --query 'Stacks[0].Outputs[?OutputKey==`LoadBalancerDNS`].OutputValue' \
        --output text \
        --region $REGION)
    
    echo "✅ HTTP Deployment complete!"
    echo "🌐 Frontend: http://$LOAD_BALANCER_DNS"
    echo "🔧 Backend API: http://$LOAD_BALANCER_DNS/api"
    echo "📚 API Docs: http://$LOAD_BALANCER_DNS/docs"
    echo ""
    echo "💡 To enable HTTPS, run with domain parameters:"
    echo "   ./deploy-aws.sh $REGION $STACK_NAME $ECR_REPO your-domain.com your-hosted-zone-id [certificate-arn]"
fi

# Deploy ECS service (if cluster exists)
echo "🔄 Updating ECS service..."
aws ecs list-services --cluster checkers-cluster --region $REGION >/dev/null 2>&1
if [ $? -eq 0 ]; then
    aws ecs update-service \
        --cluster checkers-cluster \
        --service checkers-service \
        --force-new-deployment \
        --region $REGION 2>/dev/null || echo "⚠️  ECS service update skipped (service may not exist yet)"
fi

echo "🎉 AWS deployment completed successfully!"