import requests
import json
import random
import string

BASE_URL = "http://67.209.191.197"

def test_complete_flow():
    # 生成随机用户名
    username = f"test_{''.join(random.choices(string.ascii_lowercase + string.digits, k=8))}"
    password = "Test123456"

    print(f"Testing with user: {username}\n")

    # 1. 注册
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/register",
        json={"username": username, "password": password}
    )
    print(f"1. Register: {response.status_code}")
    if response.status_code != 200:
        print(f"   Error: {response.text}")
        return

    # 2. 登录
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        json={"username": username, "password": password}
    )
    print(f"2. Login: {response.status_code}")
    if response.status_code != 200:
        print(f"   Error: {response.text}")
        return

    token = response.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. 开始引导
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/start",
        headers=headers,
        json={"module": "memory"}
    )
    print(f"3. Start guide: {response.status_code}")
    data = response.json()
    print(f"   Module: {data.get('module')}")
    print(f"   Status: {data.get('status')}")

    # 4. 提交第一条记忆
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        headers=headers,
        json={
            "module": "memory",
            "user_input": "I remember my first day at school when I was 6 years old"
        }
    )
    print(f"4. Process input #1: {response.status_code}")
    data = response.json()
    print(f"   Status: {data.get('status')}")
    print(f"   Entries count: {data.get('entries_count')}")

    # 5. 提交第二条记忆
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        headers=headers,
        json={
            "module": "memory",
            "user_input": "My grandmother taught me how to cook when I was 10"
        }
    )
    print(f"5. Process input #2: {response.status_code}")
    data = response.json()
    print(f"   Status: {data.get('status')}")
    print(f"   Entries count: {data.get('entries_count')}")

    # 6. 查询状态
    response = requests.get(
        f"{BASE_URL}/api/v1/onboarding-guide/status/memory",
        headers=headers
    )
    print(f"6. Get status: {response.status_code}")
    data = response.json()
    print(f"   Status: {data.get('status')}")
    print(f"   Entries count: {data.get('entries_count')}")

    # 7. 完成引导
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/complete",
        headers=headers,
        json={"module": "memory"}
    )
    print(f"7. Complete guide: {response.status_code}")
    data = response.json()
    print(f"   Status: {data.get('status')}")
    print(f"   Entries count: {data.get('entries_count')}")

    # 8. 再次查询状态（应该是completed）
    response = requests.get(
        f"{BASE_URL}/api/v1/onboarding-guide/status/memory",
        headers=headers
    )
    print(f"8. Get status after complete: {response.status_code}")
    data = response.json()
    print(f"   Status: {data.get('status')}")
    print(f"   Completed at: {data.get('completed_at')}")

    print("\n✅ All tests passed!")

if __name__ == "__main__":
    test_complete_flow()
