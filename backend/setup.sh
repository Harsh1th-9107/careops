#!/bin/bash

echo "🚀 CareOps Backend Setup Script"
echo "================================"

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration before continuing!"
    echo "Press Enter when ready..."
    read
fi

# Check if using Docker
read -p "Use Docker for setup? (y/n): " use_docker

if [ "$use_docker" = "y" ]; then
    echo "🐳 Starting with Docker..."
    
    # Check if docker-compose exists
    if ! command -v docker-compose &> /dev/null; then
        echo "❌ docker-compose not found. Please install Docker and Docker Compose."
        exit 1
    fi
    
    # Build and start services
    docker-compose up -d --build
    
    echo "✅ Services started!"
    echo "📊 Backend API: http://localhost:8000"
    echo "📚 API Docs: http://localhost:8000/docs"
    echo ""
    echo "View logs with: docker-compose logs -f backend"
    
else
    echo "💻 Setting up local development environment..."
    
    # Check Python version
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 not found. Please install Python 3.11+"
        exit 1
    fi
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        echo "📦 Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    echo "🔌 Activating virtual environment..."
    source venv/bin/activate
    
    # Install dependencies
    echo "📥 Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Check PostgreSQL
    echo "🗄️  Checking PostgreSQL..."
    if ! command -v psql &> /dev/null; then
        echo "⚠️  PostgreSQL client not found. Make sure PostgreSQL is installed and running."
        echo "You may need to create the database manually:"
        echo "  createdb careops_db"
    fi
    
    # Create database tables
    echo "🏗️  Creating database tables..."
    python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)" || {
        echo "⚠️  Could not create tables. Make sure DATABASE_URL in .env is correct."
    }
    
    echo ""
    echo "✅ Setup complete!"
    echo ""
    echo "To start the server:"
    echo "  source venv/bin/activate"
    echo "  uvicorn main:app --reload --host 0.0.0.0 --port 8000"
    echo ""
    echo "📊 Backend API will be at: http://localhost:8000"
    echo "📚 API Docs will be at: http://localhost:8000/docs"
fi

echo ""
echo "🎉 Setup complete! Happy coding!"
