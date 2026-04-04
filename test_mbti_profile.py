import requests
import random

BASE_URL = "http://67.209.191.197/api/v1"

def test():
    # 注册新用户
    username = f"test_user_{random.randint(1000, 9999)}"
    password = "Test123456"

    print(f"1. 注册用户: {username}")
    resp = requests.post(f"{BASE_URL}/auth/register", json={
        "username": username,
        "password": password,
        "email": f"{username}@test.com"
    })
    print(f"   状态: {resp.status_code}")

    # 登录
    print(f"\n2. 登录")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "username": username,
        "password": password
    })
    print(f"   状态: {resp.status_code}")
    token = resp.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 开始MBTI测试
    print(f"\n3. 开始MBTI测试")
    resp = requests.post(f"{BASE_URL}/mbti/start", headers=headers)
    data = resp.json()["data"]

    # 回答16个问题
    print(f"\n4. 回答16个问题")
    for i in range(16):
        resp = requests.post(f"{BASE_URL}/mbti/answer",
                           headers=headers,
                           json={
                               "question_id": data['question_id'],
                               "answer": "A"
                           })

        if resp.status_code == 200:
            result = resp.json()["data"]
            if result.get("completed"):
                print(f"   第{i+1}题: 完成！MBTI类型: {result['result']['type']}")
                break
            else:
                data = result
                print(f"   第{i+1}题: {data['question_id']}")

    # 检查personality profile
    print(f"\n5. 检查personality profile")
    resp = requests.get(f"{BASE_URL}/personality/profile", headers=headers)
    print(f"   状态: {resp.status_code}")
    if resp.status_code == 200:
        profile = resp.json()["data"]
        print(f"   dimensions: {profile.get('dimensions', {})}")
        print(f"   core_tags: {profile.get('core_tags', 'N/A')}")

    # 获取用户模型
    print(f"\n6. 获取用户模型")
    resp = requests.get(f"{BASE_URL}/user-model/complete", headers=headers)
    print(f"   状态: {resp.status_code}")
    if resp.status_code == 200:
        model = resp.json()["data"]
        print(f"   MBTI: {model.get('personality', {}).get('mbti_type', 'N/A')}")
        print(f"   Big Five: {model.get('personality', {}).get('big_five', {})}")

if __name__ == "__main__":
    test()
