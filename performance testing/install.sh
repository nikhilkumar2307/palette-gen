#!/bin/bash

echo "🚀 Installing Performance Testing Dependencies"
echo "=============================================="

# Install basic requirements
echo "📦 Installing basic requirements..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Basic requirements installed successfully"
else
    echo "❌ Failed to install basic requirements"
    exit 1
fi

# Try to install advanced requirements
echo ""
echo "📊 Attempting to install visualization libraries..."
echo "   (This may fail on some systems - that's okay!)"

pip install matplotlib pandas numpy seaborn 2>/dev/null

if [ $? -eq 0 ]; then
    echo "✅ Visualization libraries installed successfully"
    echo "🎨 You can now generate performance charts!"
else
    echo "⚠️  Visualization libraries failed to install"
    echo "   This is common on macOS - you can still run all tests!"
    echo "   Results will be shown as text summaries instead of charts."
fi

echo ""
echo "🎯 Installation complete!"
echo ""
echo "Next steps:"
echo "1. Get your LoadBalancer IP: kubectl get service palette-gen-loadbalancer"
echo "2. Run a test: python run_tests.py --host http://YOUR_LB_IP --scenario load_test"
echo ""