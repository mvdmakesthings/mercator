#!/bin/bash
set -e

echo "🌎 Mercator Setup Script"
echo "========================"

# Check for required dependencies
echo "🔍 Checking required dependencies..."
command -v node >/dev/null 2>&1 || { echo "Node.js is required but not installed. Aborting." >&2; exit 1; }
command -v npm >/dev/null 2>&1 || { echo "npm is required but not installed. Aborting." >&2; exit 1; }
command -v git >/dev/null 2>&1 || { echo "git is required but not installed. Aborting." >&2; exit 1; }

# Verify node version
NODE_VERSION=$(node -v | cut -d 'v' -f 2)
NODE_MAJOR=$(echo $NODE_VERSION | cut -d '.' -f 1)
if [ $NODE_MAJOR -lt 14 ]; then
  echo "Mercator requires Node.js v14 or higher. You have v$NODE_VERSION. Aborting."
  exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
  echo "📝 Creating .env file..."
  cp .env.example .env
  echo "✅ Created .env file. Please update it with your credentials."
fi

# Install dependencies
echo "📦 Installing dependencies..."
npm install

# Setup database
echo "🗄️ Setting up database..."
npm run db:setup

# Build the project
echo "🔨 Building the project..."
npm run build

# Run tests
echo "🧪 Running verification tests..."
npm test

echo "✅ Mercator setup complete!"
echo "📚 See README.md for usage instructions."
echo "🚀 Run 'npm start' to start the development server."
