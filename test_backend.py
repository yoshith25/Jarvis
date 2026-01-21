"""
Test script for Jarvis backend
"""
import asyncio
import aiohttp
import json

async def test_chat():
    """Test the chat endpoint"""
    url = "http://localhost:8000/chat"
    
    payload = {
        "message": "Hello, Jarvis!",
        "session_id": "test_session_123"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as response:
                result = await response.json()
                print("Chat response:", result)
    except Exception as e:
        print(f"Error testing chat: {e}")

async def test_health():
    """Test the health endpoint"""
    url = "http://localhost:8000/health"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                result = await response.json()
                print("Health check:", result)
    except Exception as e:
        print(f"Error testing health: {e}")

async def test_root():
    """Test the root endpoint"""
    url = "http://localhost:8000/"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                result = await response.json()
                print("Root response:", result)
    except Exception as e:
        print(f"Error testing root: {e}")

async def main():
    print("Testing Jarvis backend endpoints...")
    await test_root()
    await test_health()
    await test_chat()

if __name__ == "__main__":
    asyncio.run(main())