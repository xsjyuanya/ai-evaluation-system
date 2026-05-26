from pydantic import BaseModel, Field


# 1. 基础信息
class BasicInfo(BaseModel):
    # 用 model_config 定义 Swagger 中显示的 Schema 名称
    model_config = {"title": "1. 基础信息 (BasicInfo)"}

    subject: str = Field(..., title="学科", description="例如：高一数学")
    topic: str = Field(..., title="课题", description="例如：平面向量复习课")
    teacher: str = Field(..., title="主讲教师", description="例如：杨鑫")


# 2. 教学设计
class TeachingDesign(BaseModel):
    model_config = {"title": "2. 教学设计 (TeachingDesign)"}

    goals: str = Field(..., title="教学目标", description="教学目标简述")
    evaluation_methods: str = Field(..., title="评价方式", description="评价方式简述")


# 3. 量化数据
class QuantitativeData(BaseModel):
    model_config = {"title": "3. 量化数据 (QuantitativeData)"}

    total_duration_minutes: int = Field(..., title="总时长(分钟)", description="例如：40")
    teacher_talk_ratio: str = Field(..., title="教师话语占比", description="例如：85%")
    student_talk_ratio: str = Field(..., title="学生话语占比", description="例如：15%")
    average_speed: int = Field(..., title="平均语速(字/分钟)", description="例如：160")


# 4. 完整的评课请求体 (前端传给后端的完整 JSON)
class EvaluationRequest(BaseModel):
    model_config = {"title": "▶ 请求参数：完整课堂数据"}

    basic_info: BasicInfo = Field(..., title="基础信息")
    teaching_design: TeachingDesign = Field(..., title="教学设计")
    quantitative_data: QuantitativeData = Field(..., title="量化数据")
    transcript: str = Field(..., title="课堂实录文本", description="带时间戳的完整课堂对话记录")


# 5. 接口响应体 (后端返回给前端的数据)
class EvaluationResponse(BaseModel):
    model_config = {"title": "◀ 响应结果：AI评课报告"}

    status: str = Field(default="success", title="请求状态", description="成功返回 success，失败返回 error")
    report_markdown: str = Field(default="", title="Markdown报告", description="大模型生成的完整 Markdown 评课报告文本")
    error_message: str = Field(default=None, title="错误信息", description="调用失败时的错误详情")