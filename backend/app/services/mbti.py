"""
MBTI动态对话式测试服务
基于用户回答动态生成下一个问题，实现个性化测试流程
"""
from datetime import datetime
from sqlalchemy.orm.attributes import flag_modified
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PersonalityProfile
from app.schemas import AppException


class MBTIService:
    # MBTI四个维度及其问题库 - 基于真实心理学研究的问题
    DIMENSIONS = {
        "EI": {  # 外向(E) vs 内向(I)
            "name": "能量来源",
            "questions": [
                {
                    "id": "ei_1",
                    "text": "在周末，你更倾向于：",
                    "options": [
                        {"value": "E", "text": "约朋友出去玩，参加聚会或活动"},
                        {"value": "I", "text": "在家休息，看书、看电影或做自己的事"},
                    ],
                },
                {
                    "id": "ei_2",
                    "text": "在会议或课堂上，你通常：",
                    "options": [
                        {"value": "E", "text": "积极发言，边说边想"},
                        {"value": "I", "text": "先思考再发言，或者会后私下交流"},
                    ],
                },
                {
                    "id": "ei_3",
                    "text": "当你遇到问题时，你的第一反应是：",
                    "options": [
                        {"value": "E", "text": "找人讨论，通过交流理清思路"},
                        {"value": "I", "text": "自己先想清楚，必要时再寻求帮助"},
                    ],
                },
                {
                    "id": "ei_4",
                    "text": "在陌生的社交场合，你会：",
                    "options": [
                        {"value": "E", "text": "主动介绍自己，快速融入"},
                        {"value": "I", "text": "等待别人先开口，或找熟人交流"},
                    ],
                },
                {
                    "id": "ei_5",
                    "text": "长时间独处后，你会感到：",
                    "options": [
                        {"value": "E", "text": "无聊或孤独，渴望社交"},
                        {"value": "I", "text": "平静和充实，享受独处时光"},
                    ],
                },
                {
                    "id": "ei_6",
                    "text": "在团队合作中，你更喜欢：",
                    "options": [
                        {"value": "E", "text": "频繁的面对面讨论和互动"},
                        {"value": "I", "text": "独立完成自己的部分，定期同步进度"},
                    ],
                },
            ],
        },
        "SN": {  # 感觉(S) vs 直觉(N)
            "name": "信息获取",
            "questions": [
                {
                    "id": "sn_1",
                    "text": "在学习新技能时，你更喜欢：",
                    "options": [
                        {"value": "S", "text": "按部就班地学习具体步骤和操作"},
                        {"value": "N", "text": "先理解整体原理，再探索细节"},
                    ],
                },
                {
                    "id": "sn_2",
                    "text": "回忆过去的事情时，你更容易记住：",
                    "options": [
                        {"value": "S", "text": "具体的细节、时间、地点和人物"},
                        {"value": "N", "text": "整体印象、感受和事件的意义"},
                    ],
                },
                {
                    "id": "sn_3",
                    "text": "在做计划时，你更关注：",
                    "options": [
                        {"value": "S", "text": "现实可行性和具体执行步骤"},
                        {"value": "N", "text": "未来可能性和创新方案"},
                    ],
                },
                {
                    "id": "sn_4",
                    "text": "别人说你是一个：",
                    "options": [
                        {"value": "S", "text": "务实、注重细节的人"},
                        {"value": "N", "text": "有想象力、喜欢创新的人"},
                    ],
                },
                {
                    "id": "sn_5",
                    "text": "在解决问题时，你更相信：",
                    "options": [
                        {"value": "S", "text": "经验和已验证的方法"},
                        {"value": "N", "text": "直觉和新颖的思路"},
                    ],
                },
                {
                    "id": "sn_6",
                    "text": "阅读说明书时，你通常：",
                    "options": [
                        {"value": "S", "text": "仔细阅读每一步，按顺序操作"},
                        {"value": "N", "text": "快速浏览，凭感觉尝试"},
                    ],
                },
            ],
        },
        "TF": {  # 思考(T) vs 情感(F)
            "name": "决策方式",
            "questions": [
                {
                    "id": "tf_1",
                    "text": "做重要决定时，你主要依据：",
                    "options": [
                        {"value": "T", "text": "客观分析利弊，理性判断"},
                        {"value": "F", "text": "考虑对自己和他人的影响"},
                    ],
                },
                {
                    "id": "tf_2",
                    "text": "当朋友犯错时，你会：",
                    "options": [
                        {"value": "T", "text": "直接指出问题，帮助改正"},
                        {"value": "F", "text": "先安慰情绪，再委婉提醒"},
                    ],
                },
                {
                    "id": "tf_3",
                    "text": "在争论中，你更看重：",
                    "options": [
                        {"value": "T", "text": "论点是否合理，逻辑是否严密"},
                        {"value": "F", "text": "是否伤害感情，能否达成共识"},
                    ],
                },
                {
                    "id": "tf_4",
                    "text": "别人认为你是一个：",
                    "options": [
                        {"value": "T", "text": "理性、客观、公正的人"},
                        {"value": "F", "text": "善解人意、富有同情心的人"},
                    ],
                },
                {
                    "id": "tf_5",
                    "text": "在团队中，你更关注：",
                    "options": [
                        {"value": "T", "text": "任务完成的效率和质量"},
                        {"value": "F", "text": "团队氛围和成员感受"},
                    ],
                },
                {
                    "id": "tf_6",
                    "text": "面对批评时，你的反应是：",
                    "options": [
                        {"value": "T", "text": "分析批评是否合理，思考如何改进"},
                        {"value": "F", "text": "首先感到受伤，需要时间平复情绪"},
                    ],
                },
            ],
        },
        "JP": {  # 判断(J) vs 知觉(P)
            "name": "生活方式",
            "questions": [
                {
                    "id": "jp_1",
                    "text": "你的工作桌面通常是：",
                    "options": [
                        {"value": "J", "text": "整洁有序，物品摆放固定"},
                        {"value": "P", "text": "略显凌乱，但知道东西在哪"},
                    ],
                },
                {
                    "id": "jp_2",
                    "text": "面对多个任务时，你倾向于：",
                    "options": [
                        {"value": "J", "text": "列清单，按优先级逐个完成"},
                        {"value": "P", "text": "根据兴趣和状态灵活切换"},
                    ],
                },
                {
                    "id": "jp_3",
                    "text": "在项目进行中，你更喜欢：",
                    "options": [
                        {"value": "J", "text": "尽早做决定，按计划推进"},
                        {"value": "P", "text": "保持开放，随时调整方向"},
                    ],
                },
                {
                    "id": "jp_4",
                    "text": "购物时，你通常：",
                    "options": [
                        {"value": "J", "text": "列好清单，目标明确地购买"},
                        {"value": "P", "text": "随意逛逛，看到喜欢的就买"},
                    ],
                },
                {
                    "id": "jp_5",
                    "text": "对于未完成的任务，你会感到：",
                    "options": [
                        {"value": "J", "text": "焦虑不安，急于完成"},
                        {"value": "P", "text": "还好，可以慢慢来"},
                    ],
                },
                {
                    "id": "jp_6",
                    "text": "别人说你是一个：",
                    "options": [
                        {"value": "J", "text": "有条理、守时、可靠的人"},
                        {"value": "P", "text": "灵活、随性、适应力强的人"},
                    ],
                },
            ],
        },
    }

    @staticmethod
    async def start_test(db: AsyncSession, user_id: str) -> dict:
        """开始测试，返回第一个问题"""
        # 获取或创建PersonalityProfile
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            profile = PersonalityProfile(
                user_id=user_id,
                dimensions={
                    "test_answers": {},
                    "test_started": True,
                    "dimension_scores": {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
                }
            )
            db.add(profile)
        else:
            # 重置测试状态
            if not profile.dimensions:
                profile.dimensions = {}
            profile.dimensions["test_answers"] = {}
            profile.dimensions["test_started"] = True
            profile.dimensions["dimension_scores"] = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
            profile.dimensions.pop("mbti_type", None)
            profile.dimensions.pop("mbti_scores", None)

        await db.commit()

        # 返回第一个问题
        first_question = MBTIService.DIMENSIONS["EI"]["questions"][0]
        return {
            "question_id": first_question["id"],
            "dimension": "EI",
            "dimension_name": MBTIService.DIMENSIONS["EI"]["name"],
            "question_text": first_question["text"],
            "options": first_question["options"],
            "progress": {"current": 1, "total": 24},
        }

    @staticmethod
    async def submit_answer(
        db: AsyncSession, user_id: str, question_id: str, answer: str
    ) -> dict:
        """
        提交答案，根据回答动态选择下一个问题
        这里实现简化版：按维度顺序进行，每个维度根据前面答案调整问题
        """
        # 解析当前问题所属维度
        dimension = question_id.split("_")[0].upper()
        question_num = int(question_id.split("_")[1])  # 保持1-based索引

        # 获取或创建测试会话（简化版：存储在PersonalityProfile的metadata中）
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            profile = PersonalityProfile(
                user_id=user_id,
                dimensions={},
                core_tags="",
            )
            db.add(profile)

        # 初始化测试数据
        if not profile.dimensions:
            profile.dimensions = {}

        if "test_answers" not in profile.dimensions:
            profile.dimensions["test_answers"] = {}

        if "dimension_scores" not in profile.dimensions:
            profile.dimensions["dimension_scores"] = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}

        # 记录答案
        profile.dimensions["test_answers"][question_id] = answer
        profile.dimensions["dimension_scores"][answer] = (
            profile.dimensions["dimension_scores"].get(answer, 0) + 1
        )

        # 标记JSON字段已修改（SQLAlchemy需要这个来检测嵌套字典的变化）
        flag_modified(profile, "dimensions")

        # 决定下一个问题（传入当前问题编号，函数内部会判断是否需要进入下一题）
        next_question = MBTIService._get_next_question(
            dimension, question_num, profile.dimensions
        )

        if next_question:
            # 还有问题，继续测试
            await db.commit()
            return {
                "question_id": next_question["id"],
                "dimension": next_question["dimension"],
                "dimension_name": next_question["dimension_name"],
                "question_text": next_question["text"],
                "options": next_question["options"],
                "progress": next_question["progress"],
            }
        else:
            # 测试完成，计算结果
            mbti_result = MBTIService._calculate_mbti(profile.dimensions["dimension_scores"])

            # 更新PersonalityProfile
            profile.dimensions = {
                "mbti_type": mbti_result["type"],
                "mbti_scores": mbti_result["scores"],
                "openness": mbti_result["big_five"]["openness"],
                "conscientiousness": mbti_result["big_five"]["conscientiousness"],
                "extraversion": mbti_result["big_five"]["extraversion"],
                "agreeableness": mbti_result["big_five"]["agreeableness"],
                "neuroticism": mbti_result["big_five"]["neuroticism"],
                "description": mbti_result["description"],
            }
            profile.core_tags = mbti_result["type"]
            profile.version += 1
            profile.updated_at = datetime.utcnow()

            await db.commit()
            await db.refresh(profile)

            # 触发用户模型更新（导入在函数内避免循环依赖）
            try:
                from app.services.user_model import UserModelService
                await UserModelService.update_model_from_mbti(db, user_id, mbti_result)
                # 保存模型快照
                await UserModelService.save_model_snapshot(db, user_id, "mbti_test_completed")
            except Exception as e:
                # 模型更新失败不影响测试结果返回
                print(f"Failed to update user model: {e}")

            return {
                "completed": True,
                "result": mbti_result,
            }

    @staticmethod
    def _get_next_question(
        current_dimension: str, current_question_num: int, test_data: dict
    ) -> Optional[dict]:
        """根据当前进度和答案，动态选择下一个问题

        Args:
            current_dimension: 当前维度 (EI/SN/TF/JP)
            current_question_num: 刚回答的问题编号 (1-based, 如 ei_1 传入 1)
            test_data: 测试数据，包含 test_answers
        """
        dimension_order = ["EI", "SN", "TF", "JP"]
        current_dim_index = dimension_order.index(current_dimension)

        # 当前维度的问题列表
        current_questions = MBTIService.DIMENSIONS[current_dimension]["questions"]

        # 计算已回答的总题数（用于显示进度）
        total_answered = len(test_data.get("test_answers", {}))

        # 检查当前维度是否还有未回答的问题
        # current_question_num 是刚回答的题号(1-based)，下一题是 current_question_num + 1
        next_num_in_dimension = current_question_num + 1

        if next_num_in_dimension <= len(current_questions):
            # 当前维度还有问题，返回下一题（索引是 next_num_in_dimension - 1）
            next_q = current_questions[next_num_in_dimension - 1]
            return {
                "id": next_q["id"],
                "dimension": current_dimension,
                "dimension_name": MBTIService.DIMENSIONS[current_dimension]["name"],
                "text": next_q["text"],
                "options": next_q["options"],
                "progress": {"current": total_answered + 1, "total": 24},
            }

        # 当前维度完成，进入下一个维度
        if current_dim_index < len(dimension_order) - 1:
            next_dimension = dimension_order[current_dim_index + 1]
            next_q = MBTIService.DIMENSIONS[next_dimension]["questions"][0]
            return {
                "id": next_q["id"],
                "dimension": next_dimension,
                "dimension_name": MBTIService.DIMENSIONS[next_dimension]["name"],
                "text": next_q["text"],
                "options": next_q["options"],
                "progress": {"current": total_answered + 1, "total": 24},
            }

        # 所有维度完成
        return None

    @staticmethod
    def _calculate_mbti(scores: dict) -> dict:
        """计算MBTI类型和Big Five映射"""
        # 计算每个维度的倾向（使用严格大于，避免平分时总是选择第一个选项）
        mbti_type = ""
        mbti_type += "E" if scores.get("E", 0) > scores.get("I", 0) else "I"
        mbti_type += "S" if scores.get("S", 0) > scores.get("N", 0) else "N"
        mbti_type += "T" if scores.get("T", 0) > scores.get("F", 0) else "F"
        mbti_type += "J" if scores.get("J", 0) > scores.get("P", 0) else "P"

        # 计算各维度得分（0-1范围）
        total_ei = scores.get("E", 0) + scores.get("I", 0)
        total_sn = scores.get("S", 0) + scores.get("N", 0)
        total_tf = scores.get("T", 0) + scores.get("F", 0)
        total_jp = scores.get("J", 0) + scores.get("P", 0)

        ei_score = scores.get("E", 0) / total_ei if total_ei > 0 else 0.5
        sn_score = scores.get("N", 0) / total_sn if total_sn > 0 else 0.5
        tf_score = scores.get("T", 0) / total_tf if total_tf > 0 else 0.5
        jp_score = scores.get("J", 0) / total_jp if total_jp > 0 else 0.5

        # MBTI到Big Five的映射（基于心理学研究）
        big_five = {
            "extraversion": ei_score,  # E/I直接对应外向性
            "openness": sn_score,  # N倾向对应高开放性
            "conscientiousness": jp_score,  # J倾向对应高尽责性
            "agreeableness": 1 - tf_score,  # F倾向对应高宜人性
            "neuroticism": 0.5,  # MBTI不直接测量神经质，给中间值
        }

        # 根据MBTI类型微调神经质
        if "I" in mbti_type and "F" in mbti_type:
            big_five["neuroticism"] = 0.6  # 内向+情感型可能更敏感
        elif "E" in mbti_type and "T" in mbti_type:
            big_five["neuroticism"] = 0.4  # 外向+思考型可能更稳定

        return {
            "type": mbti_type,
            "scores": {
                "EI": {"E": scores.get("E", 0), "I": scores.get("I", 0), "preference": mbti_type[0]},
                "SN": {"S": scores.get("S", 0), "N": scores.get("N", 0), "preference": mbti_type[1]},
                "TF": {"T": scores.get("T", 0), "F": scores.get("F", 0), "preference": mbti_type[2]},
                "JP": {"J": scores.get("J", 0), "P": scores.get("P", 0), "preference": mbti_type[3]},
            },
            "big_five": big_five,
            "description": MBTIService._get_type_description(mbti_type),
        }

    @staticmethod
    def _get_type_description(mbti_type: str) -> str:
        """获取MBTI类型描述"""
        descriptions = {
            "INTJ": "建筑师 - 富有想象力和战略性的思考者，一切皆在计划之中",
            "INTP": "逻辑学家 - 具有创造力的发明家，对知识有着止不住的渴望",
            "ENTJ": "指挥官 - 大胆、富有想象力且意志强大的领导者",
            "ENTP": "辩论家 - 聪明好奇的思想家，不会放过任何智力挑战",
            "INFJ": "提倡者 - 安静而神秘，鼓舞人心且不知疲倦的理想主义者",
            "INFP": "调停者 - 诗意、善良的利他主义者，总是热情地为正义事业而努力",
            "ENFJ": "主人公 - 富有魅力且鼓舞人心的领导者，有能力让听众着迷",
            "ENFP": "竞选者 - 热情、有创造力且社交能力强的自由精神",
            "ISTJ": "物流师 - 实际且注重事实的个人，可靠性不容怀疑",
            "ISFJ": "守卫者 - 非常专注且温暖的守护者，时刻准备着保护爱着的人们",
            "ESTJ": "总经理 - 出色的管理者，在管理事务或人员方面无与伦比",
            "ESFJ": "执政官 - 极有同情心、受欢迎且乐于助人的人，总是热心地为他人服务",
            "ISTP": "鉴赏家 - 大胆而实际的实验者，擅长使用各种工具",
            "ISFP": "探险家 - 灵活且有魅力的艺术家，时刻准备着探索和体验新事物",
            "ESTP": "企业家 - 聪明、精力充沛且善于感知的人，真正享受生活在边缘",
            "ESFP": "表演者 - 自发的、精力充沛且热情的表演者，生活在他们周围从不无聊",
        }
        return descriptions.get(mbti_type, "独特的人格类型")

    @staticmethod
    async def get_progress(db: AsyncSession, user_id: str) -> dict:
        """获取测试进度"""
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile or not profile.dimensions:
            return {"started": False, "completed": False}

        # 检查是否已完成
        if "mbti_type" in profile.dimensions:
            return {
                "started": True,
                "completed": True,
                "result": {
                    "type": profile.dimensions.get("mbti_type"),
                    "scores": profile.dimensions.get("mbti_scores"),
                },
            }

        # 检查是否已开始
        test_answers = profile.dimensions.get("test_answers", {})
        test_started = profile.dimensions.get("test_started", False)

        if not test_started and not test_answers:
            return {"started": False, "completed": False}

        # 计算当前进度并返回当前问题
        answered_count = len(test_answers)

        # 确定当前维度和问题（每个维度6题）
        if answered_count < 6:
            current_dim = "EI"
            q_num = answered_count
        elif answered_count < 12:
            current_dim = "SN"
            q_num = answered_count - 6
        elif answered_count < 18:
            current_dim = "TF"
            q_num = answered_count - 12
        else:
            current_dim = "JP"
            q_num = answered_count - 18

        current_question = MBTIService.DIMENSIONS[current_dim]["questions"][q_num]

        return {
            "started": True,
            "completed": False,
            "progress": {"current": answered_count + 1, "total": 24},
            "current_question": {
                "question_id": current_question["id"],
                "dimension": current_dim,
                "dimension_name": MBTIService.DIMENSIONS[current_dim]["name"],
                "question_text": current_question["text"],
                "options": current_question["options"],
            }
        }

        return {
            "started": True,
            "completed": False,
            "answered": len(test_answers),
            "total": 24,
        }

    @staticmethod
    async def reset_test(db: AsyncSession, user_id: str) -> None:
        """重置测试"""
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if profile:
            profile.dimensions = {}
            profile.core_tags = ""
            await db.commit()
