import requests
import random
import string

BASE_URL = "http://67.209.191.197/api/v1"

def generate_random_username():
    return 'test_' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))

def test_personality_profile():
    print("=== Testing Personality Profile API ===\n")

    # 1. Register
    username = generate_random_username()
    password = "test123456"

    print(f"[1] Registering user: {username}")
    response = requests.post(
        f"{BASE_URL}/auth/register",
        json={"username": username, "password": password},
        timeout=10
    )
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return

    user_data = response.json()
    print(f"Response: {user_data}\n")

    # 2. Login
    print(f"[2] Logging in...")
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": username, "password": password},
        timeout=10
    )
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return

    login_data = response.json()
    print(f"Response: {login_data}")
    token = login_data["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"Token: {token[:20]}...\n")

    # 3. Get personality profile (should auto-create)
    print(f"[3] Getting personality profile...")
    response = requests.get(
        f"{BASE_URL}/personality/profile",
        headers=headers,
        timeout=10
    )
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        profile = response.json()
        print(f"[OK] Profile retrieved successfully!")
        print(f"Response: {profile}")
    else:
        print(f"[ERROR] Status {response.status_code}: {response.text}")
        return

    print("\n=== Test Passed! ===")

if __name__ == "__main__":
    test_personality_profile()
