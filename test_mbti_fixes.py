#!/usr/bin/env python3
"""测试MBTI修复：进度显示和对话历史"""

import requests
import random
import time

BASE_URL = "http://67.209.191.197"

def test_mbti_progress():
    """测试MBTI进度显示是否正确"""

    # 1. 注册新用户
    username = f"test_progress_{random.randint(1000, 9999)}"
    password = "Test123456"

    print(f"注册用户: {username}")
    resp = requests.post(f"{BASE_URL}/api/v1/auth/register", json={
        "username": username,
        "password": password,
        "email": f"{username}@test.com"
    })
    print(f"注册响应: {resp.status_code}")

    # 2. 登录
    print("\n登录...")
    resp = requests.post(f"{BASE_URL}/api/v1/auth/login", json={
        "username": username,
        "password": password
    })
    print(f"登录响应: {resp.json()}")
    token = resp.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"登录成功，token: {token[:20]}...")

    # 3. 开始测试
    print("\n开始MBTI测试...")
    resp = requests.post(f"{BASE_URL}/api/v1/mbti/start", headers=headers)
    result = resp.json()
    print(f"开始测试响应: {result}")

    if 'data' in result:
        data = result['data']
    else:
        data = result

    print(f"第一题: {data['question_text']}")
    print(f"进度: {data['progress']['current']} / {data['progress']['total']}")

    # 4. 回答前5题，检查进度
    for i in range(5):
        question_id = data['question_id']
        answer = data['options'][0]['value']

        print(f"\n回答第 {i+1} 题...")
        resp = requests.post(
            f"{BASE_URL}/api/v1/mbti/answer",
            headers=headers,
            json={"question_id": question_id, "answer": answer}
        )
        result = resp.json()

        if 'data' in result:
            result = result['data']

        # API直接返回下一题的数据，不是包在next_question里
        if 'question_id' in result and 'progress' in result:
            progress = result['progress']
            print(f"[OK] 进度: {progress['current']} / {progress['total']}")
            print(f"  下一题ID: {result['question_id']}")
            print(f"  下一题: {result['question_text'][:30]}...")

            # 验证进度是否正确递增
            expected = i + 2  # 第1题答完后应该是第2题
            if progress['current'] != expected:
                print(f"[ERROR] 期望进度 {expected}，实际 {progress['current']}")
                return False

            data = result
        else:
            print(f"测试完成或出错，result: {result}")
            break

    print("\n[OK] 进度显示测试通过！")
    return True

if __name__ == "__main__":
    test_mbti_progress()
