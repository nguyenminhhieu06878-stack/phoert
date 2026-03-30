#!/bin/bash

echo "🚀 Simple Start - Vietnamese NLP Knowledge Graph"
echo "=================================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Create data directory
mkdir -p data
mkdir -p backend/logs

# Check Python
if ! command -v python3.10 &> /dev/null; then
    echo -e "${RED}❌ Python 3.10 not found${NC}"
    echo "Run: brew install python@3.10"
    exit 1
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

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# Create .env
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
fi

cd ..

# Check Docker for Neo4j
echo ""
echo -e "${YELLOW}Checking Neo4j...${NC}"

if docker info > /dev/null 2>&1; then
    # Docker is running
    if docker ps | grep -q neo4j; then
        echo -e "${GREEN}✓ Neo4j is already running${NC}"
    else
        echo "Starting Neo4j..."
        if docker ps -a | grep -q neo4j; then
            docker start neo4j
        else
            docker run -d \
              --name neo4j \
              -p 7474:7474 -p 7687:7687 \
              -e NEO4J_AUTH=neo4j/password123 \
              neo4j:latest
        fi
        echo "Waiting for Neo4j to start..."
        sleep 10
        echo -e "${GREEN}✓ Neo4j started${NC}"
    fi
else
    echo -e "${RED}❌ Docker not running${NC}"
    echo "Please start Docker Desktop or install Neo4j manually"
    echo ""
    echo "Continue without Neo4j? (y/n)"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start backend
echo ""
echo -e "${YELLOW}Starting backend...${NC}"
cd backend
source venv/bin/activate

echo ""
echo -e "${GREEN}✅ Starting server...${NC}"
echo ""
echo "Access points:"
echo "  📚 API Docs:    http://localhost:8000/docs"
echo "  🔧 API:         http://localhost:8000"
echo "  📊 Neo4j:       http://localhost:7474 (neo4j/password123)"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python3.10 main.py
