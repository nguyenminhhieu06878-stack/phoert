#!/bin/bash

echo "🚀 Starting Vietnamese NLP Knowledge Graph System..."
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ]; then
    echo -e "${RED}❌ Error: docker-compose.yml not found${NC}"
    echo "Please run this script from the project root directory"
    exit 1
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running${NC}"
    echo ""
    echo "Please start Docker Desktop:"
    echo "1. Open Docker Desktop application"
    echo "2. Wait for it to start (whale icon in menu bar)"
    echo "3. Run this script again"
    echo ""
    echo "Or install Docker Desktop from: https://www.docker.com/products/docker-desktop"
    exit 1
fi

echo -e "${GREEN}✓ Docker is running${NC}"

# Setup backend
echo ""
echo -e "${YELLOW}Setting up backend...${NC}"
cd backend

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3.10 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

# Create .env if not exists
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# Create logs directory
mkdir -p logs

cd ..

echo -e "${GREEN}✓ Backend setup complete${NC}"

# Start services
echo ""
echo -e "${YELLOW}Starting services with Docker Compose...${NC}"
echo "This may take a few minutes on first run..."
echo ""

docker-compose up -d

echo ""
echo -e "${GREEN}✅ Services started!${NC}"
echo ""
echo "Waiting for services to be ready..."
sleep 10

# Check services
echo ""
echo "Service Status:"
docker-compose ps

echo ""
echo -e "${GREEN}🎉 System is ready!${NC}"
echo ""
echo "Access the application:"
echo "  📚 API Documentation: http://localhost:8000/docs"
echo "  🔧 Backend API:       http://localhost:8000"
echo "  🌐 Frontend:          http://localhost:3000"
echo "  📊 Neo4j Browser:     http://localhost:7474"
echo "     Username: neo4j"
echo "     Password: password123"
echo ""
echo "Useful commands:"
echo "  View logs:    docker-compose logs -f"
echo "  Stop all:     docker-compose down"
echo "  Restart:      docker-compose restart"
echo ""
