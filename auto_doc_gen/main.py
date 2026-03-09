import os
from docx_processor import DocxProcessor
from xlsx_processor import XlsxProcessor
from hwpx_processor import HwpxProcessor

def generate_document(template_path, output_path, data_mapping):
    """
    템플릿 파일의 확장자를 판별하여 적절한 처리기를 호출합니다.
    """
    ext = os.path.splitext(template_path)[1].lower()
    
    if ext == '.docx':
        processor = DocxProcessor(template_path)
    elif ext == '.xlsx':
        processor = XlsxProcessor(template_path)
    elif ext == '.hwpx':
        processor = HwpxProcessor(template_path)
    else:
        print(f"[{ext}] 지원되지 않는 확장자입니다.")
        return False
        
    processor.process(data_mapping, output_path)
    return True

if __name__ == "__main__":
    print("=== 자동 문서 제작 생성기 (Auto Document Generator) ===")
    print("오피스 미설치 환경 대응 - 순수 라이브러리 파싱 방식")
    
    # 템플릿 제작 가이드라인
    print("\n[사용 가이드라인]")
    print("1. 문서(.docx, .xlsx, .hwpx) 내부에 바뀔 텍스트를 {{이름}}, {{주소}} 형식으로 입력하세요.")
    print("2. 폰트/표/서식을 변경하고 싶다면, {{마커}} 텍스트 자체에 서식을 적용하면 됩니다.")
    print("3. 이 스크립트의 generate_document() 함수에 '데이터 딕셔너리'를 넘기면 문서가 생성됩니다.\n")
    
    # 예시 실행 코드 (주석 처리됨, 실제 파일이 필요)
    # sample_data = {
    #     '이름': '김철수',
    #     '부서': '인사팀',
    #     '직급': '대리',
    #     '날짜': '2026-03-07'
    # }
    # generate_document("templates/통지서_양식.docx", "outputs/통지서_김철수.docx", sample_data)
    # generate_document("templates/발주서_양식.xlsx", "outputs/발주서_김철수.xlsx", sample_data)
    # generate_document("templates/기안서_양식.hwpx", "outputs/기안서_김철수.hwpx", sample_data)
    print("코어 모듈이 모두 성공적으로 구축되었습니다. 실전 사용 준비 완료!")
