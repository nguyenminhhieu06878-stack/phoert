#!/bin/bash

echo "🚀 Setting up Vietnamese NLP Knowledge Graph System..."

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Create directories
echo -e "${YELLOW}Creating directories...${NC}"
mkdir -p backend/logs
mkdir -p nlp_models/phobert
mkdir -p nlp_models/ner
mkdir -p nlp_models/re
mkdir -p nlp_models/data

# Backend setup
echo -e "${YELLOW}Setting up backend...${NC}"
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Copy .env file
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file. Please update with your settings.${NC}"
fi

cd ..

# Frontend setup
echo -e "${YELLOW}Setting up frontend...${NC}"
cd frontend

# Install Node dependencies
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi

cd ..

# Docker setup
echo -e "${YELLOW}Checking Docker...${NC}"
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✓ Docker is installed${NC}"
else
    echo -e "${YELLOW}⚠ Docker is not installed. Please install Docker to use containerized setup.${NC}"
fi

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Update backend/.env with your configuration"
echo "2. Start Neo4j: docker-compose up -d neo4j"
echo "3. Start backend: cd backend && source venv/bin/activate && python main.py"
echo "4. Start frontend: cd frontend && npm start"
echo ""
echo "Or use Docker Compose:"
echo "  docker-compose up -d"
echo ""
