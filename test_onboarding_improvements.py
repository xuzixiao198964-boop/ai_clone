"""
测试引导流程改进
"""
import requests
import random
import time

BASE_URL = "http://67.209.191.197"

def test_onboarding_improvements():
    print("=== 测试引导流程改进 ===\n")

    # 1. 注册新用户
    username = f"test_guide_{random.randint(1000, 9999)}"
    print(f"1. 注册用户: {username}")

    response = requests.post(f"{BASE_URL}/api/v1/auth/register", json={
        "username": username,
        "password": "test123",
        "nickname": "测试用户"
    })

    if response.status_code != 200:
        print(f"   注册失败: {response.text}")
        return False

    print("   注册成功")

    # 2. 登录
    print("\n2. 登录")
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json={
        "username": username,
        "password": "test123"
    })

    if response.status_code != 200:
        print(f"   登录失败: {response.text}")
        return False

    result = response.json()
    data = result.get("data", result)
    token = data.get("access_token") or data.get("token")
    if not token:
        print(f"   获取token失败: {result}")
        return False

    headers = {"Authorization": f"Bearer {token}"}
    print("   登录成功")

    # 3. 测试MBTI（验证随机性）
    print("\n3. 测试MBTI随机性")

    # 开始测试
    response = requests.post(f"{BASE_URL}/api/v1/mbti/start", headers=headers)
    if response.status_code != 200:
        print(f"   开始测试失败: {response.text}")
        return False

    result = response.json()
    data = result.get("data", result)
    print("   MBTI测试已开始")

    # 回答24题（使用不同的答案模式）
    answers = []
    for i in range(24):
        question_id = data.get("question_id")
        if not question_id:
            print(f"   获取问题ID失败: {result}")
            return False

        # 使用随机答案
        options = data.get("options", [])
        answer = random.choice([opt["value"] for opt in options])
        answers.append(answer)

        response = requests.post(
            f"{BASE_URL}/api/v1/mbti/answer",
            json={"question_id": question_id, "answer": answer},
            headers=headers
        )

        if response.status_code != 200:
            print(f"   回答问题失败: {response.text}")
            return False

        result = response.json()
        data = result.get("data", result)

        if "completed" in response.json() and response.json()["completed"]:
            mbti_type = response.json()["result"]["type"]
            print(f"   MBTI测试完成: {mbti_type}")
            print(f"   答案分布: {answers}")
            break

    # 4. 测试对话式引导 - 记忆模块
    print("\n4. 测试对话式引导 - 记忆模块")

    # 开始记忆引导
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/start",
        json={"module": "memory"},
        headers=headers
    )

    if response.status_code != 200:
        print(f"   开始引导失败: {response.text}")
        return False

    print(f"   引导消息: {response.json()['message'][:50]}...")

    # 提交一个记忆
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        json={
            "module": "memory",
            "user_input": "我记得小时候第一次去海边，那是在2010年的夏天，我和家人一起去青岛旅游。看到大海的那一刻，我感到非常震撼和兴奋。"
        },
        headers=headers
    )

    if response.status_code != 200:
        print(f"   处理输入失败: {response.text}")
        return False

    result = response.json()
    print(f"   AI回复: {result['message'][:50]}...")
    print(f"   状态: {result['status']}")
    print(f"   已记录条目: {result['entries_count']}")

    # 测试不相关输入
    print("\n5. 测试输入验证（不相关输入）")
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        json={
            "module": "memory",
            "user_input": "今天天气真好啊"
        },
        headers=headers
    )

    if response.status_code != 200:
        print(f"   处理输入失败: {response.text}")
        return False

    result = response.json()
    print(f"   AI回复: {result['message'][:100]}...")
    print(f"   状态: {result['status']}")

    # 完成引导
    print("\n6. 完成记忆引导")
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/complete",
        json={"module": "memory"},
        headers=headers
    )

    if response.status_code != 200:
        print(f"   完成引导失败: {response.text}")
        return False

    print(f"   引导已完成，共记录 {response.json()['entries_count']} 条")

    # 7. 测试知识库引导
    print("\n7. 测试对话式引导 - 知识库模块")

    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/start",
        json={"module": "knowledge"},
        headers=headers
    )

    if response.status_code != 200:
        print(f"   开始引导失败: {response.text}")
        return False

    print(f"   引导消息: {response.json()['message'][:50]}...")

    # 提交知识
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        json={
            "module": "knowledge",
            "user_input": "我的好朋友叫张三，我们是大学同学，他是一个很幽默的人，现在在互联网公司工作。"
        },
        headers=headers
    )

    if response.status_code != 200:
        print(f"   处理输入失败: {response.text}")
        return False

    result = response.json()
    print(f"   AI回复: {result['message'][:50]}...")
    print(f"   已记录条目: {result['entries_count']}")

    print("\n=== 所有测试通过 ===")
    return True

if __name__ == "__main__":
    try:
        success = test_onboarding_improvements()
        if not success:
            print("\n测试失败")
    except Exception as e:
        print(f"\n测试出错: {e}")
        import traceback
        traceback.print_exc()
