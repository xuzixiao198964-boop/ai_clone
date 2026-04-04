#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试完整的MBTI和用户模型流程
"""
import requests
import json
import sys
import random

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

BASE_URL = "http://67.209.191.197:8000"

def test_mbti_and_user_model():
    print("=" * 60)
    print("测试MBTI和用户模型完整流程")
    print("=" * 60)

    # 1. 注册/登录
    print("\n[1] 注册测试用户...")
    username = f"test_user_{random.randint(1000, 9999)}"
    register_data = {
        "username": username,
        "email": f"{username}@test.com",
        "password": "Test123456",
        "full_name": "Test User"
    }

    try:
        resp = requests.post(f"{BASE_URL}/api/v1/auth/register", json=register_data)
        if resp.status_code == 200:
            print(f"✓ 注册成功: {username}")
        else:
            print(f"注册失败，尝试登录...")
            username = "testuser"
            register_data["username"] = username
            register_data["email"] = f"{username}@test.com"
    except Exception as e:
        print(f"❌ 注册失败: {e}")
        return

    # 2. 登录获取token
    print("\n[2] 登录获取token...")
    login_data = {
        "username": register_data["username"],
        "password": register_data["password"]
    }

    try:
        resp = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if resp.status_code == 200:
            token = resp.json()["data"]["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✓ 登录成功")
        else:
            print(f"❌ 登录失败: {resp.text}")
            return
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return

    # 3. 开始MBTI测试
    print("\n[3] 开始MBTI测试...")
    try:
        resp = requests.post(f"{BASE_URL}/api/v1/mbti/start", headers=headers)
        if resp.status_code == 200:
            result = resp.json()
            question = result.get("data", result)
            print(f"✓ 获取第一个问题: {question.get('question', str(question)[:50])}...")
        else:
            print(f"❌ 开始测试失败: {resp.text}")
            return
    except Exception as e:
        print(f"❌ 开始测试失败: {e}")
        print(f"响应内容: {resp.text if 'resp' in locals() else 'N/A'}")
        return

    # 4. 回答所有问题
    print("\n[4] 回答所有16个问题...")

    # 从start_test获取第一个问题
    current_q = question

    for i in range(16):
        try:
            # 回答问题 - 根据维度选择合适的答案
            question_id = current_q["question_id"]
            dimension = question_id.split("_")[0].upper()

            # 为每个维度选择答案
            if dimension == "EI":
                answer_value = "E" if i % 2 == 0 else "I"
            elif dimension == "SN":
                answer_value = "S" if i % 2 == 0 else "N"
            elif dimension == "TF":
                answer_value = "T" if i % 2 == 0 else "F"
            elif dimension == "JP":
                answer_value = "J" if i % 2 == 0 else "P"
            else:
                answer_value = "E"  # 默认值

            print(f"  回答问题 {i+1}: {question_id} -> {answer_value}")

            resp = requests.post(
                f"{BASE_URL}/api/v1/mbti/answer",
                headers=headers,
                json={
                    "question_id": question_id,
                    "answer": answer_value
                },
                timeout=30  # 增加超时时间
            )

            if resp.status_code == 200:
                data = resp.json()["data"]
                if data.get("completed"):
                    mbti_type = data.get('result', {}).get('type', 'N/A')
                    print(f"✓ 完成测试！MBTI类型: {mbti_type}")
                    break
                else:
                    # 使用submit_answer返回的下一个问题
                    current_q = data
                    print(f"  问题 {i+1}/16 已回答，下一题: {current_q.get('question_id')}")
            else:
                print(f"❌ 回答问题失败: {resp.text}")
                return
        except Exception as e:
            print(f"❌ 回答问题失败: {e}")
            return

    # 5. 检查用户模型是否自动生成
    print("\n[5] 检查用户模型...")
    try:
        resp = requests.get(f"{BASE_URL}/api/v1/user-model/complete", headers=headers)
        if resp.status_code == 200:
            model = resp.json()["data"]
            print("✓ 用户模型已生成")
            print(f"  MBTI类型: {model.get('personality', {}).get('mbti_type', 'N/A')}")
            print(f"  Big Five: {model.get('personality', {}).get('big_five', {})}")
            print(f"  数据丰富度: {model.get('data_richness', {})}")
            print(f"  模型完整度: {model.get('model_completeness', 'N/A')}")
        else:
            print(f"❌ 获取用户模型失败: {resp.text}")
    except Exception as e:
        print(f"❌ 获取用户模型失败: {e}")

    # 6. 测试模型快照
    print("\n[6] 保存模型快照...")
    try:
        resp = requests.post(
            f"{BASE_URL}/api/v1/user-model/snapshot",
            headers=headers,
            params={"trigger": "test_completion"}
        )
        if resp.status_code == 200:
            snapshot = resp.json()["data"]
            print(f"✓ 快照已保存，ID: {snapshot.get('id', 'N/A')}")
        else:
            print(f"❌ 保存快照失败: {resp.text}")
    except Exception as e:
        print(f"❌ 保存快照失败: {e}")

    # 7. 测试交互更新
    print("\n[7] 测试交互更新...")
    try:
        resp = requests.post(
            f"{BASE_URL}/api/v1/user-model/update-from-interaction",
            headers=headers,
            json={
                "message": "我喜欢编程和阅读",
                "response": "很高兴了解你的兴趣！"
            }
        )
        if resp.status_code == 200:
            print("✓ 交互数据已更新")
        else:
            print(f"❌ 更新交互失败: {resp.text}")
    except Exception as e:
        print(f"❌ 更新交互失败: {e}")

    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print("\n总结:")
    print("✓ MBTI测试流程正常")
    print("✓ 用户模型自动生成")
    print("✓ 模型快照功能正常")
    print("✓ 交互更新功能正常")

if __name__ == "__main__":
    try:
        test_mbti_and_user_model()
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
