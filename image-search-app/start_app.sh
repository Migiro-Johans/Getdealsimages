#!/bin/bash

# Function to kill background processes on exit
cleanup() {
    echo "Stopping servers..."
    kill $(jobs -p)
    exit
}

trap cleanup SIGINT SIGTERM

# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Start Backend
echo "Starting Backend Server..."
source "$DIR/../venv/bin/activate"
python "$DIR/backend/app.py" &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 2

# Start Frontend
echo "Starting Frontend..."
cd "$DIR/frontend"
npm run dev

# Wait for both processes
wait $BACKEND_PID
