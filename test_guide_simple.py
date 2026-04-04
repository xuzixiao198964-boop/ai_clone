#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import random
import string
import json

BASE_URL = "http://67.209.191.197:8000"

def test_guide():
    # 1. 注册
    username = "test_" + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/register",
        json={
            "username": username,
            "password": "test123456",
            "email": f"{username}@test.com"
        }
    )
    print(f"1. Register: {response.status_code}")

    # 2. 登录
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        json={"username": username, "password": "test123456"}
    )
    print(f"2. Login: {response.status_code}")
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
    if 'message' in data:
        print(f"   Message length: {len(data['message'])} chars")

    # 4. 处理输入
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        headers=headers,
        json={
            "module": "memory",
            "user_input": "I remember my first day at school when I was 6 years old"
        }
    )
    print(f"4. Process input: {response.status_code}")
    if response.status_code != 200:
        print(f"   Error: {response.text}")
    else:
        data = response.json()
        print(f"   Module: {data.get('module')}")
        print(f"   Status: {data.get('status')}")
        if 'message' in data:
            print(f"   Message length: {len(data['message'])} chars")
        print(f"   Entries count: {data.get('entries_count')}")

if __name__ == "__main__":
    test_guide()
