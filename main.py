import sys
import os

# 🚀 终极路径修复：强制将当前代码目录加入到 Python 的最高优先级搜索路径中
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import shutil
import hashlib
import json
import traceback
import html
import re
import urllib.parse
from typing import Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import uvicorn

# 为了防止 Docker 容器内路径混乱，加入精准的诊断日志输出
try:
    from schemas import EvaluationRequest, EvaluationResponse, BasicInfo, TeachingDesign, QuantitativeData
    from llm_service import generate_evaluation_report
    from video_processor import process_video_pipeline, my_log, extract_text_from_document
    from word_exporter import process_markdown_to_word_html
    from config import settings
except ModuleNotFoundError as e:
    print("\n" + "="*60)
    print(f"🚨 致命导入错误: {e}")
    print(f"当前工作目录 (getcwd): {os.getcwd()}")
    print(f"代码实际所在目录: {current_dir}")
    print(f"当前系统路径 sys.path: {sys.path}")
    if os.path.exists(current_dir):
        print(f"当前目录下的文件有: {os.listdir(current_dir)}")
    print("="*60 + "\n")
    raise e

app = FastAPI(
    title="AI新世界智能教研评课系统 API",
    description="基于大语言模型的课堂实录专业诊断平台（容器发布版）。",
    version="10.0.0",
    docs_url="/docs"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"]
)

@app.middleware("http")
async def intercept_api_keys(request: Request, call_next):
    if request.method == "OPTIONS":
        return await call_next(request)
    try:
        deepseek_key = request.headers.get("x-deepseek-key")
        aliyun_key = request.headers.get("x-aliyun-key")
        if deepseek_key and deepseek_key.strip():
            settings.LLM_API_KEY = deepseek_key.strip()
        if aliyun_key and aliyun_key.strip():
            settings.ALIYUN_API_KEY = aliyun_key.strip()
            import dashscope
            dashscope.api_key = aliyun_key.strip()
    except Exception as e:
        print(f"中间件解析 API Key 时发生错误: {e}")

    response = await call_next(request)
    return response

# 统一的临时文件夹
TEMP_UPLOAD_DIR = "temp_uploads"
os.makedirs(TEMP_UPLOAD_DIR, exist_ok=True)

# ========================================================
# 自动挂载打包后的 React 前端
# ========================================================
if os.path.exists("frontend_dist/assets"):
    app.mount("/assets", StaticFiles(directory="frontend_dist/assets"), name="assets")

@app.get("/", tags=["0. 网页端"])
async def get_web_ui():
    index_path = "frontend_dist/index.html"
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return HTMLResponse(content="""
        <h1>前端资源未就绪</h1>
        <p>系统已启动，但未检测到前端打包文件。</p>
        <p>请在前端执行 <code>npm run build</code>，并将 <b>dist</b> 文件夹重命名为 <b>frontend_dist</b> 放在后端根目录。</p>
    """)

# ========================================================
# 业务 API 路由
# ========================================================
@app.post("/api/v1/upload_chunk", tags=["1. 视频分片上传"])
async def upload_chunk(
        file: UploadFile = File(...),
        chunk_index: int = Form(...),
        total_chunks: int = Form(...),
        upload_id: str = Form(...)
):
    chunk_dir = os.path.join(TEMP_UPLOAD_DIR, upload_id)
    os.makedirs(chunk_dir, exist_ok=True)
    chunk_path = os.path.join(chunk_dir, f"chunk_{chunk_index}")
    with open(chunk_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"status": "success", "chunk_index": chunk_index}

def fetch_material_from_db(edition: str, subject: str, topic: str) -> str:
    try:
        if not os.path.exists("materials.db"): return "（无本地教材数据）"
        conn = sqlite3.connect("materials.db")
        cursor = conn.cursor()
        cursor.execute("SELECT content FROM textbooks WHERE edition = ? AND subject = ? AND title LIKE ? LIMIT 1",
                       (edition, subject, f"%{topic}%"))
        row = cursor.fetchone()
        conn.close()
        if row: return f"【教材/课标原文】\n{row[0]}"
        return "（未检索到相关教材原文）"
    except Exception as e:
        return f"（读取数据库出错：{str(e)}）"

@app.post("/api/v1/merge_and_evaluate", response_model=EvaluationResponse, tags=["2. 评课核心业务"])
async def merge_and_evaluate(
        upload_id: str = Form(...),
        total_chunks: int = Form(...),
        filename: str = Form(...),
        topic: str = Form(...),
        stage: str = Form(...),
        subject: str = Form(...),
        edition: str = Form("未知版本"),
        teacher: str = Form("未知教师"),
        lesson_plan_file: Optional[UploadFile] = File(None),
        teaching_design_file: Optional[UploadFile] = File(None)
):
    temp_video_path = None
    chunk_dir = os.path.join(TEMP_UPLOAD_DIR, upload_id)
    try:
        temp_video_path = os.path.join(TEMP_UPLOAD_DIR, f"merged_{upload_id}_{filename}")
        with open(temp_video_path, "wb") as outfile:
            for i in range(total_chunks):
                with open(os.path.join(chunk_dir, f"chunk_{i}"), "rb") as infile:
                    shutil.copyfileobj(infile, outfile)

        md5 = hashlib.md5()
        with open(temp_video_path, "rb") as f:
            while chunk := f.read(8192 * 1024): md5.update(chunk)
        file_hash = md5.hexdigest()
        report_hash = hashlib.md5(f"{file_hash}_{topic}_{teacher}".encode('utf-8')).hexdigest()

        cache_dir = "transcripts_cache"
        os.makedirs(cache_dir, exist_ok=True)
        cache_file = os.path.join(cache_dir, f"{file_hash}.json")
        report_cache_file = os.path.join(cache_dir, f"report_{report_hash}.md")

        if os.path.exists(report_cache_file):
            with open(report_cache_file, "r", encoding="utf-8") as f:
                return EvaluationResponse(status="success", report_markdown=f.read())

        if os.path.exists(cache_file):
            with open(cache_file, "r", encoding="utf-8") as f:
                asr_result = json.load(f)
        else:
            asr_result = process_video_pipeline(temp_video_path, topic)
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(asr_result, f, ensure_ascii=False)

        plan_text, design_text = "", ""
        if lesson_plan_file:
            p = os.path.join(TEMP_UPLOAD_DIR, f"plan_{upload_id}_{lesson_plan_file.filename}")
            with open(p, "wb") as b: shutil.copyfileobj(lesson_plan_file.file, b)
            plan_text = f"【教案】\n{extract_text_from_document(p)}\n"
        if teaching_design_file:
            d = os.path.join(TEMP_UPLOAD_DIR, f"design_{upload_id}_{teaching_design_file.filename}")
            with open(d, "wb") as b: shutil.copyfileobj(teaching_design_file.file, b)
            design_text = f"【教学设计】\n{extract_text_from_document(d)}\n"

        req = EvaluationRequest(
            basic_info=BasicInfo(subject=f"{stage}{subject}", topic=topic, teacher=teacher),
            teaching_design=TeachingDesign(goals="详见文档", evaluation_methods="详见实录"),
            quantitative_data=QuantitativeData(**{k: asr_result[k] for k in
                                                  ["total_duration_minutes", "teacher_talk_ratio", "student_talk_ratio",
                                                   "average_speed"]}),
            transcript=f"{fetch_material_from_db(edition, f'{stage}{subject}', topic)}\n{plan_text}\n{design_text}\n【课堂实录】\n{asr_result['transcript']}"
        )

        markdown_report = await generate_evaluation_report(req)
        with open(report_cache_file, "w", encoding="utf-8") as f:
            f.write(markdown_report)
        return EvaluationResponse(status="success", report_markdown=markdown_report)

    except Exception as e:
        return EvaluationResponse(status="error", error_message=str(e))
    finally:
        if os.path.exists(chunk_dir): shutil.rmtree(chunk_dir, ignore_errors=True)

class ExportWordRequest(BaseModel):
    topic: str
    teacher: str
    report_markdown: str

@app.post("/api/export-word", tags=["导出功能"])
async def export_word_endpoint(req: ExportWordRequest):
    try:
        doc_bytes = process_markdown_to_word_html(req.topic, req.teacher, req.report_markdown)
        if not doc_bytes: raise ValueError("文档为空")

        try:
            doc_text = html.unescape(doc_bytes.decode('utf-8'))
            doc_text = re.sub(r'</?(pre|code|p)[^>]*>\s*(<div)', r'\2', doc_text, flags=re.IGNORECASE)
            doc_text = re.sub(r'(</div>)\s*</?(pre|code|p)[^>]*>', r'\1', doc_text, flags=re.IGNORECASE)

            def fix_img_size(match):
                attrs = match.group(1)
                attrs = re.sub(r'\bwidth\s*=\s*["\'][^"\']*["\']', '', attrs, flags=re.IGNORECASE)
                attrs = re.sub(r'\bheight\s*=\s*["\'][^"\']*["\']', '', attrs, flags=re.IGNORECASE)
                return f'<img width="500" {attrs}>'

            doc_text = re.sub(r'<img\b([^>]*)>', fix_img_size, doc_text, flags=re.IGNORECASE)

            mso = "<!--[if gte mso 9]><xml><w:WordDocument><w:View>Print</w:View><w:Zoom>100</w:Zoom><w:DoNotOptimizeForBrowser/></w:WordDocument></xml><![endif]-->"
            if "<html" not in doc_text.lower():
                doc_text = f'<html xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" xmlns="http://www.w3.org/TR/REC-html40"><head><meta charset="utf-8"><title>{req.topic}</title><style>body{{font-family:"Microsoft YaHei";padding:20px;}}img{{width:500px;max-width:100%;}}</style>{mso}</head><body>{doc_text}</body></html>'
            doc_bytes = doc_text.encode('utf-8', errors='ignore')
        except Exception as e:
            print(f"HTML 修复异常 (可忽略): {e}")

        return Response(content=doc_bytes, media_type="application/msword", headers={
            "Content-Disposition": f"attachment; filename*=utf-8''{urllib.parse.quote(f'{req.topic}教研报告.doc')}"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)