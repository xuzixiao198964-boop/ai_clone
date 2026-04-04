import requests
import random
import string

BASE_URL = "http://67.209.191.197/api/v1"

def generate_random_username():
    return 'test_' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))

def test_mbti_flow():
    print("=== Testing MBTI Flow ===\n")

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

    # 2. Login
    print(f"\n[2] Logging in...")
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": username, "password": password},
        timeout=10
    )
    print(f"Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return

    token = response.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"Token obtained")

    # 3. Start MBTI test
    print(f"\n[3] Starting MBTI test...")
    response = requests.post(
        f"{BASE_URL}/mbti/start",
        headers=headers,
        timeout=10
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code != 200:
        print(f"[ERROR] Failed to start test")
        return

    question = response.json()["data"]
    print(f"\nFirst question:")
    print(f"  ID: {question['question_id']}")
    print(f"  Text: {question['question_text']}")
    print(f"  Progress: {question['progress']['current']}/{question['progress']['total']}")

    # 4. Answer all questions
    for i in range(16):
        print(f"\n[4.{i+1}] Answering question {i+1}/16...")

        # Random answer from available options
        answer = random.choice(question['options'])['value']
        print(f"  Question: {question['question_id']}")
        print(f"  Answer: {answer}")

        response = requests.post(
            f"{BASE_URL}/mbti/answer",
            headers=headers,
            json={
                "question_id": question['question_id'],
                "answer": answer
            },
            timeout=30
        )

        print(f"Status: {response.status_code}")

        if response.status_code != 200:
            print(f"[ERROR] {response.text}")
            return

        result = response.json()["data"]

        if result.get("completed"):
            print(f"\n[SUCCESS] Test completed!")
            print(f"MBTI Type: {result['result']['type']}")
            print(f"Description: {result['result']['description'][:100]}...")
            break
        else:
            question = result
            print(f"Next question: {question['question_id']}")

    print("\n=== Test Passed! ===")

if __name__ == "__main__":
    test_mbti_flow()
