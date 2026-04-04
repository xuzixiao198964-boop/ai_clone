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
    print(f"   Token: {token[:50]}...")

    headers = {"Authorization": f"Bearer {token}"}

    # 开始MBTI测试
    print(f"\n3. 开始MBTI测试")
    resp = requests.post(f"{BASE_URL}/mbti/start", headers=headers)
    print(f"   状态: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()["data"]
        print(f"   第一题: {data['question_id']} - {data['question_text']}")
        print(f"   进度: {data['progress']['current']}/{data['progress']['total']}")
    else:
        print(f"   错误: {resp.text}")
        return

    # 回答16个问题
    print(f"\n4. 回答16个问题")
    for i in range(16):
        resp = requests.post(f"{BASE_URL}/mbti/answer",
                           headers=headers,
                           json={
                               "question_id": data['question_id'],
                               "answer": "A"
                           })
        print(f"   第{i+1}题: {resp.status_code}", end="")

        if resp.status_code == 200:
            result = resp.json()["data"]
            if result.get("completed"):
                print(f" - 完成！MBTI类型: {result['result']['type']}")
                break
            else:
                # 返回的就是下一个问题
                data = result
                print(f" - 下一题: {data['question_id']}")
        else:
            print(f" - 错误: {resp.text}")
            break

    # 获取用户模型
    print(f"\n5. 获取用户模型")
    resp = requests.get(f"{BASE_URL}/user-model/complete", headers=headers)
    print(f"   状态: {resp.status_code}")
    if resp.status_code == 200:
        model = resp.json()["data"]
        print(f"   MBTI: {model.get('mbti_type', 'N/A')}")
        print(f"   Big Five: {model.get('big_five', {})}")

    print(f"\n测试完成！")

if __name__ == "__main__":
    test()
