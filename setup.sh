#!/bin/bash

# Forged Document Analyzer Setup Script

set -e

echo "========================================="
echo "Forged Document Analyzer Setup"
echo "========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv
echo "Virtual environment created"

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt
echo "Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Created .env file"
    echo ""
    echo "IMPORTANT: Please edit .env file with your configuration before running the application"
    echo ""
else
    echo ""
    echo ".env file already exists, skipping..."
fi

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p uploads
mkdir -p models
mkdir -p logs
echo "Directories created"

# Check if Docker is available
if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
    echo ""
    echo "Docker and Docker Compose detected"
    echo "You can use 'docker-compose up' to start the services"
fi

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Set up PostgreSQL database"
echo "3. Run migrations: alembic upgrade head"
echo "4. Start the application:"
echo "   - Development: uvicorn app.main:app --reload"
echo "   - With Docker: docker-compose up"
echo ""
echo "For more information, see README.md"
