# 🗂️ Workflow - 자동 문서 생성 도구

자동 문서 생성 도구 (Auto Document Generation Tool)

## 📌 개요

기존 문서 템플릿(DOCX, XLSX, HWPX)을 기반으로 사용자가 입력한 내용을 구조화하여 문서를 자동 생성하는 도구입니다.

## ✨ 주요 기능

- **DOCX** 템플릿 텍스트 치환 및 이미지 삽입
- **XLSX** 템플릿 셀 데이터 치환
- **HWPX** 템플릿 텍스트 치환 및 이미지 삽입
- `{{변수명}}` 형식의 마커를 통한 동적 콘텐츠 삽입
- `{{사진}}` 마커를 통한 이미지 자동 삽입
- FastAPI 기반 웹 인터페이스

## 🚀 시작하기

### 요구사항

```bash
pip install -r requirements.txt
```

### 실행

```bash
cd auto_doc_gen
uvicorn main:app --reload
```

브라우저에서 `http://localhost:8000` 접속

## 📁 프로젝트 구조

```
workflow/
├── auto_doc_gen/
│   ├── main.py              # FastAPI 앱 진입점
│   ├── hwpx_processor.py    # HWPX 처리 모듈
│   ├── docx_processor.py    # DOCX 처리 모듈
│   ├── debug_marker.py      # 디버그 마커 유틸리티
│   ├── test_run.py          # 테스트 스크립트
│   └── static/
│       └── style.css        # 웹 UI 스타일
└── README.md
```

## 📝 사용 방법

1. 문서 템플릿에 `{{변수명}}` 형식으로 마커 삽입
2. 웹 인터페이스에서 템플릿 업로드
3. 각 변수에 값 입력
4. 문서 생성 버튼 클릭 → 완성된 문서 다운로드

## 📄 라이선스

MIT License
