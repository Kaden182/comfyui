# app.py
import os
import time
import uuid
import json
import requests
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Dict, Any

# ================== 配置 ==================
COMFYUI_URL = "http://127.0.0.1:8188"
OUTPUT_DIR = "./ComfyUI/output"  # 默认 ComfyUI 输出目录
CLIENT_ID = str(uuid.uuid4())   # 客户端 ID，用于标识请求

app = FastAPI(title="ComfyUI Image Generator API")

# 存储任务状态（生产环境建议用 Redis）
task_status = {}

# ================== 工具函数 ==================
def queue_prompt(prompt):
    """向 ComfyUI 提交工作流"""
    data = {
        "prompt": prompt,
        "client_id": CLIENT_ID,
        "prompt_id": str(uuid.uuid4())
    }
    try:
        resp = requests.post(f"{COMFYUI_URL}/prompt", json=data)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"提交任务失败: {str(e)}")

def get_history(prompt_id):
    """轮询获取生成结果"""
    for _ in range(300):  # 最多等待 150 秒（300 * 0.5s）
        try:
            resp = requests.get(f"{COMFYUI_URL}/history/{prompt_id}")
            if resp.status_code == 200:
                history = resp.json()
                if prompt_id in history and len(history[prompt_id]["outputs"]) > 0:
                    return history
        except:
            pass
        time.sleep(0.5)
    raise HTTPException(status_code=504, detail="生成超时")

def find_latest_image(directory):
    """查找最新生成的图片（按修改时间）"""
    image_exts = (".png", ".jpg", ".jpeg", ".webp")
    files = [os.path.join(directory, f) for f in os.listdir(directory) if f.lower().endswith(image_exts)]
    if not files:
        return None
    return max(files, key=os.path.getmtime)

# ================== API 接口 ==================
@app.post("/generate")
async def generate_image(data: Dict[Any, Any]):
    """
    接收 ComfyUI 工作流 JSON，生成图片并返回
    """
    prompt = data.get("prompt", data)
    if not prompt:
        raise HTTPException(status_code=400, detail="缺少 'prompt' 字段")

    # 提交任务
    result = queue_prompt(prompt)
    prompt_id = result.get("prompt_id")
    
    if not prompt_id:
        raise HTTPException(status_code=500, detail="未获取到任务 ID")

    # 等待并获取结果
    history = get_history(prompt_id)

    # 查找最新生成的图片
    image_path = find_latest_image(OUTPUT_DIR)
    if not image_path:
        raise HTTPException(status_code=500, detail="未生成图片")

    # 返回图片文件
    return FileResponse(image_path, media_type="image/png", filename=os.path.basename(image_path))

@app.get("/")
async def info():
    return {"message": "ComfyUI API 服务已启动", "client_id": CLIENT_ID}