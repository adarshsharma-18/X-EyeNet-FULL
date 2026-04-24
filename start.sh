#!/bin/bash

echo "Starting X-EyeNet FastAPI Server..."
echo ""
echo "Server will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Press CTRL+C to stop the server"
echo ""

uvicorn main:app --reload --host 0.0.0.0 --port 8000
