import os
import re
import shutil
import tempfile
import zipfile
from urllib.parse import quote
from fastapi import FastAPI, File, UploadFile, BackgroundTasks, Request, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from docx import Document
import openpyxl

app = FastAPI(title="Auto Document API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # 개발 목적상 모든 접근 임시 허용
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static file mount for UI
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_index():
    return FileResponse("static/index.html")

def extract_markers_from_docx(filepath):
    doc = Document(filepath)
    markers = set()
    pattern = r"\{\{\s*(.*?)\s*\}\}"
    
    for p in doc.paragraphs:
        found = re.findall(pattern, p.text)
        markers.update(found)
        
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    found = re.findall(pattern, p.text)
                    markers.update(found)
    return list(markers)

def extract_markers_from_xlsx(filepath):
    wb = openpyxl.load_workbook(filepath, data_only=True)
    markers = set()
    pattern = r"\{\{\s*(.*?)\s*\}\}"
    
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        for row in ws.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    found = re.findall(pattern, cell.value)
                    markers.update(found)
    return list(markers)

def extract_markers_from_hwpx(filepath):
    markers = set()
    pattern = r"\{\{\s*(.*?)\s*\}\}"
    temp_dir = tempfile.mkdtemp()
    
    try:
        with zipfile.ZipFile(filepath, 'r') as zf:
            zf.extractall(temp_dir)
            
        contents_dir = os.path.join(temp_dir, "Contents")
        if os.path.exists(contents_dir):
            for file in os.listdir(contents_dir):
                if file.startswith("section") and file.endswith(".xml"):
                    with open(os.path.join(contents_dir, file), 'r', encoding='utf-8') as f:
                        xml_data = f.read()
                        found = re.findall(pattern, xml_data)
                        markers.update(found)
    except Exception as e:
        print(f"HWPX 분석 에러: {e}")
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
        
    return list(markers)

@app.post("/api/analyze")
async def analyze_template(file: UploadFile = File(...)):
    """
    업로드된 템플릿(docx, xlsx, hwpx) 내의 {{마커}} 키워드들을 추출하여 반환합니다.
    임시 경로에 파일을 저장하고 분석 후 삭제됩니다.
    """
    # 저장할 임시 경로
    temp_path = os.path.join(tempfile.gettempdir(), file.filename)
    
    with open(temp_path, "wb") as f:
        f.write(await file.read())
        
    ext = os.path.splitext(file.filename)[1].lower()
    markers = []
    
    try:
        if ext == '.docx':
            markers = extract_markers_from_docx(temp_path)
        elif ext == '.xlsx':
            markers = extract_markers_from_xlsx(temp_path)
        elif ext == '.hwpx':
            markers = extract_markers_from_hwpx(temp_path)
        else:
            return JSONResponse(status_code=400, content={"error": "지원하지 않는 파싱 형식입니다."})
            
    finally:
        # 분석이 끝났다면 임시 파일 삭제
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
    # 보통 마커에 '사진'이나 '이미지' 라는 단어가 있으면 파일 업로드 대상(is_image)으로 별도 분류할 수 있음
    fields = []
    # 중복 제거 및 리스트 정렬
    for m in list(set(markers)):
        fields.append({
            "key": m,
            "is_image": True if ("사진" in m or "이미지" in m) else False
        })
        
    return {"filename": file.filename, "fields": fields}

from fastapi import Form, BackgroundTasks, Request
from fastapi.responses import FileResponse
from typing import Optional

# 메모리/디스크 정리를 위한 Background task 추가
def remove_file(path: str):
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        print(f"파일 삭제 오류: {e}")

@app.post("/api/generate")
async def generate_filled_doc(
    request: Request,
    background_tasks: BackgroundTasks
):
    try:
        request_data = await request.form()
        template = request_data.get("template")
        
        if not hasattr(template, "filename") or not template.filename:
            return JSONResponse(status_code=400, content={"error": f"템플릿 파일이 누락되었습니다. (type: {type(template)})"})
        
        # 임시 디렉토리 세팅 (템플릿 저장, 이미지 저장, 결과 저장용)
        temp_dir = tempfile.mkdtemp()
        template_path = os.path.join(temp_dir, template.filename)
        output_filename = f"완성본_{template.filename}"
        output_path = os.path.join(temp_dir, output_filename)
    
        with open(template_path, "wb") as f:
            f.write(await template.read())
            
        data_mapping = {}
        
        # 텍스트와 파일(이미지) 모두 뽑아내기
        for key, value in request_data.items():
            if key == "template":
                continue
                
            # value가 파일 형태(이미지)인 경우
            if hasattr(value, "filename") and value.filename:
                img_path = os.path.join(temp_dir, value.filename)
                with open(img_path, "wb") as img_file:
                    img_file.write(await value.read())
                data_mapping[key] = img_path
            else:
                # 일반 텍스트의 경우
                data_mapping[key] = str(value)
                
        # 생성기 코어 함수 실행
        from main import generate_document
        success = generate_document(template_path, output_path, data_mapping)
        
        if not success:
            return JSONResponse(status_code=500, content={"error": "문서 생성 중 알 수 없는 에러가 발생했습니다."})
            
        # 결과 문서를 반환한 후, temp_dir 폴더 전체를 백그라운드 태스크로 삭제 예약
        background_tasks.add_task(shutil.rmtree, temp_dir, ignore_errors=True)
        
        # ---- 한글 파일명 인코딩 오류 수정 ----
        # HTTP 헤더(latin-1)는 한글을 직접 지원하지 않으므로 RFC 5987 방식으로 URL 인코딩
        encoded_filename = quote(output_filename, encoding='utf-8')
        content_disposition = f"attachment; filename*=UTF-8''{encoded_filename}"
        
        return FileResponse(
            path=output_path, 
            media_type='application/octet-stream',
            headers={"Content-Disposition": content_disposition}
        )
    except Exception as e:
        import traceback
        return JSONResponse(status_code=500, content={"error": f"서버 내부 오류: {str(e)}", "trace": traceback.format_exc()})

if __name__ == "__main__":
    import uvicorn
    # 터미널에서 python api.py 로 구동 테스트 가능
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
