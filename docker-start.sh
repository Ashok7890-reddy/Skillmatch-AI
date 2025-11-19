#!/bin/bash

# SkillMatch AI - Docker Quick Start Script

echo "=========================================="
echo "SkillMatch AI - Docker Quick Start"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker Desktop first:"
    echo "   https://www.docker.com/products/docker-desktop"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose:"
    echo "   https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.docker.example .env
    echo "⚠️  Please edit .env file and update passwords and secret keys!"
    echo "   Then run this script again."
    exit 0
fi

echo "✅ Environment file found"
echo ""

# Ask user which mode to run
echo "Select mode:"
echo "1) Production (optimized, no hot-reload)"
echo "2) Development (with hot-reload)"
read -p "Enter choice [1-2]: " choice

case $choice in
    1)
        echo ""
        echo "🚀 Starting SkillMatch AI in production mode..."
        docker-compose up -d
        ;;
    2)
        echo ""
        echo "🚀 Starting SkillMatch AI in development mode..."
        docker-compose -f docker-compose.dev.yml up
        ;;
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo "✅ SkillMatch AI is starting!"
echo "=========================================="
echo ""
echo "Access the application at:"
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:5000"
echo "  Health:   http://localhost:5000/health"
echo ""
echo "View logs with:"
echo "  docker-compose logs -f"
echo ""
echo "Stop with:"
echo "  docker-compose down"
echo ""
