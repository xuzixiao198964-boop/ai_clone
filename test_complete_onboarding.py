import requests
import random
import string
import time

BASE_URL = "http://67.209.191.197/api/v1"

def generate_random_username():
    return 'test_' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_complete_onboarding():
    print_section("Complete Onboarding Flow Test")

    # 1. Register
    username = generate_random_username()
    password = "test123456"

    print(f"[1] Registering user: {username}")
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json={"username": username, "password": password},
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code != 200:
            print(f"ERROR: {response.text}")
            return False

        user_data = response.json()["data"]
        user_id = user_data["id"]
        print(f"User ID: {user_id}")
        print(f"Onboarding completed: {user_data['onboarding_completed']}")
    except Exception as e:
        print(f"ERROR: {e}")
        return False

    # 2. Login
    print(f"\n[2] Logging in...")
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"username": username, "password": password},
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code != 200:
            print(f"ERROR: {response.text}")
            return False

        token = response.json()["data"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print(f"Token obtained: {token[:30]}...")
    except Exception as e:
        print(f"ERROR: {e}")
        return False

    # 3. Get user profile
    print(f"\n[3] Getting user profile...")
    try:
        response = requests.get(
            f"{BASE_URL}/users/me",
            headers=headers,
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            profile = response.json()["data"]
            print(f"Username: {profile['username']}")
            print(f"Onboarding completed: {profile['onboarding_completed']}")
    except Exception as e:
        print(f"ERROR: {e}")

    # 4. Get personality profile (should auto-create)
    print(f"\n[4] Getting personality profile...")
    try:
        response = requests.get(
            f"{BASE_URL}/personality/profile",
            headers=headers,
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            profile = response.json()["data"]
            print(f"Profile ID: {profile['id']}")
            print(f"Dimensions: {profile['dimensions']}")
        else:
            print(f"ERROR: {response.text}")
    except Exception as e:
        print(f"ERROR: {e}")

    # 5. Start MBTI test
    print(f"\n[5] Starting MBTI test...")
    try:
        response = requests.post(
            f"{BASE_URL}/mbti/start",
            headers=headers,
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code != 200:
            print(f"ERROR: {response.text}")
            return False

        question = response.json()["data"]
        print(f"First question ID: {question['question_id']}")
        print(f"Dimension: {question['dimension_name']}")
        print(f"Progress: {question['progress']['current']}/{question['progress']['total']}")
    except Exception as e:
        print(f"ERROR: {e}")
        return False

    # 6. Answer all 16 questions
    print(f"\n[6] Answering all 16 questions...")
    for i in range(16):
        try:
            # Random answer from available options
            answer = random.choice(question['options'])['value']

            print(f"  Q{i+1}: {question['question_id']} -> {answer}", end="")

            response = requests.post(
                f"{BASE_URL}/mbti/answer",
                headers=headers,
                json={
                    "question_id": question['question_id'],
                    "answer": answer
                },
                timeout=30
            )

            if response.status_code != 200:
                print(f" [ERROR: {response.status_code}]")
                print(f"Response: {response.text}")
                return False

            result = response.json()["data"]

            if result.get("completed"):
                print(f" [COMPLETED]")
                print(f"\n  MBTI Type: {result['result']['type']}")
                print(f"  Description: {result['result']['description'][:80]}...")
                mbti_result = result['result']
                break
            else:
                print(f" [OK]")
                question = result
                time.sleep(0.5)  # Small delay between questions

        except Exception as e:
            print(f" [ERROR: {e}]")
            return False

    # 7. Check user model was created
    print(f"\n[7] Checking user model...")
    try:
        response = requests.get(
            f"{BASE_URL}/user-model/complete",
            headers=headers,
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            model = response.json()["data"]
            print(f"Model version: {model.get('version', 'N/A')}")
            print(f"MBTI type: {model.get('mbti', {}).get('type', 'N/A')}")
            print(f"Personality traits: {list(model.get('personality', {}).keys())}")
        else:
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"ERROR: {e}")

    # 8. Update basic info (simulate onboarding form)
    print(f"\n[8] Updating basic info...")
    try:
        response = requests.put(
            f"{BASE_URL}/users/me",
            headers=headers,
            json={
                "nickname": "测试用户",
                "email": f"{username}@test.com"
            },
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Basic info updated")
    except Exception as e:
        print(f"ERROR: {e}")

    # 9. Mark onboarding as completed
    print(f"\n[9] Completing onboarding...")
    try:
        response = requests.put(
            f"{BASE_URL}/users/me/onboarding",
            headers=headers,
            timeout=10
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Onboarding completed!")
        else:
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"ERROR: {e}")

    # 10. Verify final state
    print(f"\n[10] Verifying final state...")
    try:
        response = requests.get(
            f"{BASE_URL}/users/me",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            profile = response.json()["data"]
            print(f"Username: {profile['username']}")
            print(f"Nickname: {profile.get('nickname', 'N/A')}")
            print(f"Email: {profile.get('email', 'N/A')}")
            print(f"Onboarding completed: {profile['onboarding_completed']}")
    except Exception as e:
        print(f"ERROR: {e}")

    print_section("Test Completed Successfully!")
    return True

if __name__ == "__main__":
    success = test_complete_onboarding()
    exit(0 if success else 1)
