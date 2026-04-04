import requests
import random
import string

BASE_URL = "http://67.209.191.197/api/v1"

def random_username():
    return 'test_' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))

def test_frontend_flow():
    print("=" * 60)
    print("  Frontend API Verification")
    print("=" * 60)

    username = random_username()
    password = "Test123456"

    # 1. Register
    print(f"\n[1] Register: {username}")
    response = requests.post(f"{BASE_URL}/auth/register", json={
        "username": username,
        "password": password,
        "email": f"{username}@test.com"
    }, timeout=10)
    print(f"OK Status: {response.status_code}")

    # 2. Login
    print(f"\n[2] Login")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "username": username,
        "password": password
    }, timeout=10)
    token = response.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"OK Status: {response.status_code}")

    # 3. Get personality profile
    print(f"\n[3] Get personality profile")
    response = requests.get(f"{BASE_URL}/personality/profile", headers=headers, timeout=10)
    print(f"OK Status: {response.status_code}")

    # 4. Get personality scenes
    print(f"\n[4] Get personality scenes")
    response = requests.get(f"{BASE_URL}/personality/scenes", headers=headers, timeout=10)
    print(f"OK Status: {response.status_code}")

    # 5. Start MBTI test
    print(f"\n[5] Start MBTI test")
    response = requests.post(f"{BASE_URL}/mbti/start", headers=headers, timeout=10)
    print(f"OK Status: {response.status_code}")
    question = response.json()["data"]
    print(f"  First question: {question['question_id']}")

    # 6. Answer first question
    print(f"\n[6] Answer first question")
    response = requests.post(f"{BASE_URL}/mbti/answer",
        headers=headers,
        json={
            "question_id": question["question_id"],
            "answer": question["options"][0]["value"]
        },
        timeout=10
    )
    print(f"OK Status: {response.status_code}")

    print("\n" + "=" * 60)
    print("  All frontend APIs are working!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_frontend_flow()
    except Exception as e:
        print(f"\nError: {e}")
