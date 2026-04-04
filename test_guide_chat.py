import requests
import random
import string

BASE_URL = "http://67.209.191.197:8000"

def random_username():
    return 'test_' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))

def test_guide_chat():
    print("=== 测试对话式引导 ===\n")

    # 1. 注册
    username = random_username()
    password = "Test123456"
    print(f"1. 注册用户: {username}")

    response = requests.post(f"{BASE_URL}/api/v1/auth/register", json={
        "username": username,
        "password": password
    })
    print(f"   状态: {response.status_code}")
    if response.status_code != 200:
        print(f"   错误: {response.text}")
        return

    # 2. 登录
    print("\n2. 登录")
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json={
        "username": username,
        "password": password
    })
    print(f"   状态: {response.status_code}")
    if response.status_code != 200:
        print(f"   错误: {response.text}")
        return

    token = response.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. 启动引导流程
    print("\n3. 启动引导流程")
    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/start",
        headers=headers,
        json={"module": "memory"}
    )
    print(f"   状态: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   响应: {result}")
        if 'data' in result:
            data = result['data']
            print(f"   模块: {data.get('module')}")
            print(f"   消息: {data.get('message')}")
        else:
            print(f"   模块: {result.get('module')}")
            print(f"   消息: {result.get('message')}")
    else:
        print(f"   错误: {response.text}")
        return

    # 4. 测试记忆模块引导
    print("\n4. 测试记忆模块引导")
    print("   用户输入: 我最喜欢的颜色是蓝色，我喜欢在周末去爬山")

    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        headers=headers,
        json={
            "module": "memory",
            "user_input": "我最喜欢的颜色是蓝色，我喜欢在周末去爬山"
        }
    )
    print(f"   状态: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   验证通过: {result['is_valid']}")
        print(f"   AI回复: {result['ai_response']}")
        if result.get('extracted_info'):
            print(f"   提取信息: {result['extracted_info']}")
    else:
        print(f"   错误: {response.text}")

    # 5. 测试不相关输入
    print("\n5. 测试不相关输入")
    print("   用户输入: 今天天气真好")

    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        headers=headers,
        json={
            "module": "memory",
            "user_input": "今天天气真好"
        }
    )
    print(f"   状态: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   验证通过: {result['is_valid']}")
        print(f"   AI回复: {result['ai_response']}")
    else:
        print(f"   错误: {response.text}")

    # 6. 测试知识库模块
    print("\n6. 测试知识库模块")
    print("   用户输入: 我是一名Python开发工程师，擅长FastAPI和Django")

    response = requests.post(
        f"{BASE_URL}/api/v1/onboarding-guide/process",
        headers=headers,
        json={
            "module": "knowledge",
            "user_input": "我是一名Python开发工程师，擅长FastAPI和Django"
        }
    )
    print(f"   状态: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   验证通过: {result['is_valid']}")
        print(f"   AI回复: {result['ai_response']}")
        if result.get('extracted_info'):
            print(f"   提取信息: {result['extracted_info']}")
    else:
        print(f"   错误: {response.text}")

    # 7. 获取引导进度
    print("\n7. 获取引导进度")
    response = requests.get(
        f"{BASE_URL}/api/v1/onboarding-guide/progress",
        headers=headers
    )
    print(f"   状态: {response.status_code}")
    if response.status_code == 200:
        progress = response.json()
        print(f"   当前步骤: {progress['current_step']}")
        print(f"   已完成: {progress['completed_modules']}")
        print(f"   收集的数据: {progress['collected_data']}")
    else:
        print(f"   错误: {response.text}")

if __name__ == "__main__":
    test_guide_chat()
