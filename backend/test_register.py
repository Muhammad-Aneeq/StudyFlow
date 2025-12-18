"""Quick test script to debug registration endpoint."""
import asyncio
import httpx

async def test_register():
    """Test registration endpoint."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "http://localhost:8000/api/v1/auth/register",
                json={"email": "test@example.com", "password": "password123"},
                timeout=30.0
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
        except Exception as e:
            print(f"Error: {type(e).__name__}: {e}")

if __name__ == "__main__":
    asyncio.run(test_register())
