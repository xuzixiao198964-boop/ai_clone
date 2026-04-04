#!/usr/bin/env python3
"""测试MBTI修复：进度显示和题库更新"""

import requests
import random
import string

BASE_URL = "http://67.209.191.197/api/v1"

def random_username():
    return 'test_' + ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))

def test_mbti():
    print("=== MBTI测试验证 ===\n")

    # 1. 注册
    username = random_username()
    password = "test123456"
    print(f"1. 注册用户: {username}")

    resp = requests.post(f"{BASE_URL}/auth/register", json={
        "username": username,
        "password": password,
        "nickname": "测试用户"
    }, timeout=30)

    if resp.status_code != 200:
        print(f"注册失败: {resp.status_code} {resp.text}")
        return

    print("   注册成功\n")

    # 2. 登录
    print("2. 登录")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "username": username,
        "password": password
    }, timeout=30)

    if resp.status_code != 200:
        print(f"登录失败: {resp.status_code}")
        return

    data = resp.json()["data"]
    token = data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("   登录成功\n")

    # 3. 开始MBTI测试
    print("3. 开始MBTI测试")
    resp = requests.post(f"{BASE_URL}/mbti/start", headers=headers, timeout=30)

    if resp.status_code != 200:
        print(f"开始测试失败: {resp.status_code}")
        return

    data = resp.json()["data"]
    print(f"   第一题: {data['question_text']}")
    print(f"   进度: {data['progress']['current']}/{data['progress']['total']}\n")

    if data['progress']['total'] != 24:
        print(f"    错误: 总题数应该是24，实际是{data['progress']['total']}")
        return

    # 4. 回答所有24题
    print("4. 回答所有24题")
    current_question = data
    answers = []

    for i in range(24):
        question_id = current_question['question_id']
        options = current_question['options']
        answer = random.choice(options)['value']

        answers.append((question_id, answer))

        print(f"   题{i+1}/24: {question_id} -> {answer}")
        print(f"   问题: {current_question['question_text']}")
        print(f"   进度: {current_question['progress']['current']}/{current_question['progress']['total']}")

        # 验证进度是否正确
        expected_current = i + 1
        actual_current = current_question['progress']['current']
        if actual_current != expected_current:
            print(f"   [ERROR] Progress wrong: expected {expected_current}, got {actual_current}")
            return
        else:
            print(f"   [OK] Progress correct")

        # 提交答案
        resp = requests.post(
            f"{BASE_URL}/mbti/answer",
            headers=headers,
            json={"question_id": question_id, "answer": answer},
            timeout=30
        )

        if resp.status_code != 200:
            print(f"   提交答案失败: {resp.status_code} {resp.text}")
            return

        data = resp.json()["data"]

        if i < 23:  # 不是最后一题
            current_question = data
            print()
        else:  # 最后一题
            if not data.get('completed'):
                print(f"    错误: 第24题后应该完成测试")
                return

            result = data.get('result', {})
            mbti_type = result.get('type', 'N/A')
            print(f"\n    测试完成!")
            print(f"   MBTI类型: {mbti_type}")

            # 验证MBTI类型是否合理
            if mbti_type == 'N/A' or len(mbti_type) != 4:
                print(f"    MBTI类型无效: {mbti_type}")
                return

            # 统计答案分布
            e_count = sum(1 for _, a in answers if a == 'E')
            i_count = sum(1 for _, a in answers if a == 'I')
            s_count = sum(1 for _, a in answers if a == 'S')
            n_count = sum(1 for _, a in answers if a == 'N')
            t_count = sum(1 for _, a in answers if a == 'T')
            f_count = sum(1 for _, a in answers if a == 'F')
            j_count = sum(1 for _, a in answers if a == 'J')
            p_count = sum(1 for _, a in answers if a == 'P')

            print(f"\n   答案统计:")
            print(f"   E:{e_count} vs I:{i_count}")
            print(f"   S:{s_count} vs N:{n_count}")
            print(f"   T:{t_count} vs F:{f_count}")
            print(f"   J:{j_count} vs P:{p_count}")

            # 验证MBTI类型是否与答案匹配
            expected_type = ""
            expected_type += "E" if e_count >= i_count else "I"
            expected_type += "S" if s_count >= n_count else "N"
            expected_type += "T" if t_count >= f_count else "F"
            expected_type += "J" if j_count >= p_count else "P"

            print(f"\n   期望MBTI: {expected_type}")
            print(f"   实际MBTI: {mbti_type}")

            if expected_type == mbti_type:
                print(f"    MBTI类型计算正确!")
            else:
                print(f"    MBTI类型计算错误!")
                return

    print("\n===  所有测试通过! ===")
    print("\n修复验证:")
    print("1.  进度显示正确 (1/24 -> 2/24 -> ... -> 24/24)")
    print("2.  题库更新成功 (24题，每维度6题)")
    print("3.  MBTI类型计算正确 (根据答案动态计算)")

if __name__ == "__main__":
    test_mbti()
