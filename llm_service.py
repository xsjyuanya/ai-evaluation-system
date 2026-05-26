import asyncio
from openai import AsyncOpenAI
from config import settings
from schemas import EvaluationRequest
from prompts import EVALUATION_PROMPT


async def generate_evaluation_report(request_data: EvaluationRequest) -> str:
    # 🌟 关键修复：把客户端初始化移到函数内部，确保每次都能拿到前端传来的最新 Key！
    client = AsyncOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        timeout=settings.TIMEOUT_SECONDS
    )

    """
    核心业务逻辑：组装前端传来的数据，调用大模型生成 Markdown 报告
    """
    if settings.LLM_API_KEY.startswith("sk-请在") or not settings.LLM_API_KEY:
        raise Exception("🚨 认证失败：前端未传入 API Key！")

    user_prompt = f"""
【⚠️ 强制排版与稳定输出指令 (最高优先级)】
1. 表格防崩警告：在输出 Markdown 表格时，单元格内部 **绝对不允许直接回车换行 (\\n)**！如果引用的原话太长需要换行，请务必使用 HTML标签 `<br>` 代替。一旦在表格内直接回车，将导致系统解析彻底崩溃！
2. 稳定输出警告：请摒弃一切无意义的散发性联想，不要为了凑字数而强行跨学科引用理论。基于给定的实录客观分析，确保对同一个视频必须得出完全相同的结论。
3. 表头规范：表格必须包含标准的 Markdown 分隔符（如 `|---|---|`）。

请严格按照系统设定的模板，结合以下真实数据进行分析。

【前置信息补充】
[基本信息]
课题：{request_data.basic_info.topic}
学段学科：{request_data.basic_info.subject}
主讲教师：{request_data.basic_info.teacher}

[量化数据估算]
总体时长：约 {request_data.quantitative_data.total_duration_minutes} 分钟
教师话语占比：约 {request_data.quantitative_data.teacher_talk_ratio}
学生话语占比：约 {request_data.quantitative_data.student_talk_ratio}
平均语速：约 {request_data.quantitative_data.average_speed} 字/分钟

【核心依据与实录内容】
{request_data.transcript}
"""

    if settings.LLM_API_KEY.startswith("sk-请在"):
        raise Exception("🚨 认证失败：请先在 config.py 中填写真实的 DeepSeek API Key！")

    print("🚀 正在呼叫 DeepSeek 大模型进行推理 (可能会花费数十秒到几分钟，请耐心等待)...")

    for attempt in range(settings.MAX_RETRIES):
        try:
            response = await client.chat.completions.create(
                model=settings.LLM_MODEL_NAME,
                messages=[
                    {"role": "system", "content": EVALUATION_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                # 🌟 核心修改：通过以下三个参数彻底物理锁死大模型的随机性与格式 🌟
                temperature=0.0,  # 降温到绝对的0，剥夺瞎联想的创造力
                top_p=0.01,       # 极度收紧候选词库（比之前的 0.1 更狠）
                seed=42,          # 🌟 启用随机种子！这是让大模型每次输出 100% 完全一模一样的终极杀器
            )

            # 提取 Markdown 文本
            return response.choices[0].message.content

        except Exception as e:
            if attempt < settings.MAX_RETRIES - 1:
                print(f"⚠️ 调用大模型失败，正在重试 ({attempt + 1}/{settings.MAX_RETRIES})... 错误信息: {e}")
                await asyncio.sleep(2)
            else:
                print(f"❌ 连续 {settings.MAX_RETRIES} 次调用大模型均失败，系统放弃。")
                raise e

    return "生成失败，未知错误。"
