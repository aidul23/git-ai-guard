#!/bin/bash

# Test script for git-ai-guard backend

echo "Testing Backend Configuration..."
echo "================================"
echo ""

# Test 1: Root endpoint
echo "1. Testing root endpoint..."
curl -s http://localhost:8000/ | python3 -m json.tool
echo ""
echo ""

# Test 2: Health check
echo "2. Testing health check endpoint..."
curl -s http://localhost:8000/api/health | python3 -m json.tool
echo ""
echo ""

# Test 3: Simple commit suggestion
echo "3. Testing commit suggestion with sample diff..."
curl -s -X POST http://localhost:8000/api/commit/suggest \
  -H "Content-Type: application/json" \
  -d '{
    "diff": "diff --git a/test.py b/test.py\n+++ b/test.py\n@@ -0,0 +1 @@\n+print(\"hello\")",
    "branch": "test"
  }' | python3 -m json.tool

echo ""
echo "Done!"

