#!/usr/bin/env python3
"""Test SSE error handling scenarios"""

import asyncio
import aiohttp
import json

async def test_sse_connection():
    """Test SSE connection and error handling"""
    base_url = "http://localhost:8000"
    
    print("Testing SSE endpoint...")
    
    # Test 1: Normal SSE connection
    async with aiohttp.ClientSession() as session:
        headers = {"Accept": "text/event-stream"}
        try:
            async with session.get(f"{base_url}/mcp", headers=headers) as response:
                print(f"SSE Connection Status: {response.status}")
                async for line in response.content:
                    if line:
                        decoded_line = line.decode('utf-8').strip()
                        if decoded_line.startswith('data: '):
                            data = json.loads(decoded_line[6:])
                            print(f"Received: {data}")
                            if data.get('type') == 'connection':
                                print("Connection established successfully!")
                                break
        except Exception as e:
            print(f"SSE Connection Error: {e}")
    
    # Test 2: Invalid JSON request
    print("\nTesting POST with invalid JSON...")
    async with aiohttp.ClientSession() as session:
        try:
            # Send malformed request
            response = await session.post(f"{base_url}/mcp", json={})
            result = await response.json()
            print(f"Response: {result}")
        except Exception as e:
            print(f"POST Error: {e}")
    
    # Test 3: Missing method in request
    print("\nTesting POST with missing method...")
    async with aiohttp.ClientSession() as session:
        try:
            response = await session.post(f"{base_url}/mcp", json={"id": 1})
            result = await response.json()
            print(f"Response: {result}")
        except Exception as e:
            print(f"POST Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_sse_connection())