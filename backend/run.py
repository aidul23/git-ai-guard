#!/usr/bin/env python3
"""
Entry point for running the FastAPI backend directly
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

