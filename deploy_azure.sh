#!/bin/bash

RESOURCE_GROUP="ai-agent-rg"
LOCATION="eastus"
APP_SERVICE_PLAN="ai-agent-plan"
WEB_APP_NAME="ai-agent-rag-app"
CONTAINER_REGISTRY="aiagentregistry"

echo "Creating resource group..."
az group create --name $RESOURCE_GROUP --location $LOCATION

echo "Creating container registry..."
az acr create --resource-group $RESOURCE_GROUP --name $CONTAINER_REGISTRY --sku Basic

echo "Building Docker image..."
az acr build --registry $CONTAINER_REGISTRY --image ai-agent-rag:latest .

echo "Creating App Service plan..."
az appservice plan create --name $APP_SERVICE_PLAN --resource-group $RESOURCE_GROUP --is-linux --sku B1

echo "Creating Web App..."
az webapp create --resource-group $RESOURCE_GROUP --plan $APP_SERVICE_PLAN --name $WEB_APP_NAME --deployment-container-image-name $CONTAINER_REGISTRY.azurecr.io/ai-agent-rag:latest

echo "Configuring Web App settings..."
az webapp config appsettings set --resource-group $RESOURCE_GROUP --name $WEB_APP_NAME --settings \
  OPENAI_API_KEY="${OPENAI_API_KEY}" \
  OPENAI_API_BASE="${OPENAI_API_BASE}" \
  OPENAI_API_VERSION="${OPENAI_API_VERSION}" \
  AZURE_OPENAI_DEPLOYMENT_NAME="${AZURE_OPENAI_DEPLOYMENT_NAME}" \
  AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME="${AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME}" \
  WEBSITES_PORT=8000

echo "Enabling container logging..."
az webapp log config --name $WEB_APP_NAME --resource-group $RESOURCE_GROUP --docker-container-logging filesystem

echo "Deployment complete!"
echo "App URL: https://$WEB_APP_NAME.azurewebsites.net"
