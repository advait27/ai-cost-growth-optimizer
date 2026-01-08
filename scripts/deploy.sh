#!/bin/bash

# Deployment script for Cost Growth Optimizer

set -e

echo "🚀 Starting deployment..."

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ Virtual environment not found. Run 'python -m venv venv' first."
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -e ".[dev]"

# Run tests
echo "🧪 Running tests..."
pytest tests/ -v

# Generate sample data if needed
if [ ! -f "data/synthetic_portfolio.csv" ]; then
    echo "📊 Generating sample data..."
    python scripts/generate_synthetic_data.py
fi

# Check Streamlit config
if [ ! -f ".streamlit/config.toml" ]; then
    echo "⚠️  Warning: .streamlit/config.toml not found"
fi

echo "✅ Deployment preparation complete!"
echo ""
echo "To run the application:"
echo "  streamlit run app/streamlit_app.py"
echo ""
echo "To deploy to Streamlit Cloud:"
echo "  1. Push code to GitHub"
echo "  2. Connect repository in Streamlit Cloud"
echo "  3. Set main file: app/streamlit_app.py"
