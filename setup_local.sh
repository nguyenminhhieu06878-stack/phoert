#!/bin/bash

echo "🔧 Setting up for LOCAL development (without Docker)..."
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check Python
if ! command -v python3.10 &> /dev/null; then
    echo -e "${RED}❌ Python 3.10 not found${NC}"
    echo "Installing Python 3.10..."
    brew install python@3.10
fi

echo -e "${GREEN}✓ Python 3.10 found${NC}"

# Setup backend
echo ""
echo -e "${YELLOW}Setting up backend...${NC}"
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3.10 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies (this may take a while)..."
pip install -r requirements.txt

# Create .env
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
fi

# Create logs directory
mkdir -p logs

echo -e "${GREEN}✓ Backend setup complete${NC}"

cd ..

# Check if Docker is available for Neo4j
echo ""
echo -e "${YELLOW}Checking Docker for Neo4j...${NC}"

if docker info > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Docker is available${NC}"
    echo ""
    echo "Starting Neo4j with Docker..."
    
    # Check if neo4j container exists
    if docker ps -a | grep -q neo4j; then
        echo "Neo4j container exists, starting it..."
        docker start neo4j
    else
        echo "Creating new Neo4j container..."
        docker run -d \
          --name neo4j \
          -p 7474:7474 -p 7687:7687 \
          -e NEO4J_AUTH=neo4j/password123 \
          neo4j:latest
    fi
    
    echo -e "${GREEN}✓ Neo4j started${NC}"
else
    echo -e "${RED}❌ Docker not available${NC}"
    echo "You need to install Neo4j manually or start Docker Desktop"
    echo "Download Neo4j: https://neo4j.com/download/"
fi

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "To start the backend:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python3.10 main.py"
echo ""
echo "Backend will run at: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "Neo4j Browser: http://localhost:7474 (neo4j/password123)"
echo ""
