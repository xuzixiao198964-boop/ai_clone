import requests
import random

BASE_URL = "http://67.209.191.197:8000/api/v1"

# 注册
username = f"test_user_{random.randint(1000, 9999)}"
register_data = {
    "username": username,
    "password": "test123456",
    "email": f"{username}@test.com"
}
print(f"注册用户: {username}")
resp = requests.post(f"{BASE_URL}/auth/register", json=register_data)
print(f"注册响应: {resp.status_code}")

# 登录
login_data = {"username": username, "password": "test123456"}
resp = requests.post(f"{BASE_URL}/auth/login", json=login_data)
token = resp.json()["data"]["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print(f"登录成功，token: {token[:20]}...")

# 开始测试
resp = requests.post(f"{BASE_URL}/mbti/start", headers=headers)
print(f"开始测试响应: {resp.status_code}")
print(f"第一个问题: {resp.json()['data']['question_id']}")

# 提交第一个答案
print("\n提交第一个答案...")
answer_data = {"question_id": "ei_1", "answer": "E"}
try:
    resp = requests.post(f"{BASE_URL}/mbti/answer", json=answer_data, headers=headers, timeout=10)
    print(f"提交答案响应: {resp.status_code}")
    print(f"响应内容: {resp.text[:500]}")
except Exception as e:
    print(f"提交答案失败: {e}")
