import os
import openpyxl
from openpyxl.drawing.image import Image as ExcelImage
import re

class XlsxProcessor:
    def __init__(self, template_path):
        self.template_path = template_path
        self.wb = openpyxl.load_workbook(template_path)

    def process(self, data_mapping, output_path):
        """
        data_mapping (dict): {'이름': '홍길동', '부서': '개발팀'} 형태의 딕셔너리
        output_path (str): 저장할 파일 경로
        """
        # 모든 시트를 순회
        for sheetname in self.wb.sheetnames:
            ws = self.wb[sheetname]
            
            # 셀 단위로 데이터 순회
            for row in ws.iter_rows():
                for cell in row:
                    # 빈 셀이 아니고 텍스트 형태인지 확인
                    if cell.value and isinstance(cell.value, str):
                        original_text = cell.value
                        modified_text = original_text
                        
                        # 각 마커에 대해 치환 진행 (정규식으로 양옆 공백 무시)
                        for key, value in data_mapping.items():
                            pattern = r"\{\{\s*" + re.escape(key) + r"\s*\}\}"
                            
                            # 만약 치환 대상이 텍스트에 포함되어 있다면
                            if re.search(pattern, modified_text):
                                # value가 이미지 파일 경로로 추정되는 경우 (확장자 검사 및 파일 존재 여부)
                                if isinstance(value, str) and value.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')) and os.path.exists(value):
                                    # 텍스트에서는 마커를 지움 (또는 빈칸으로)
                                    modified_text = re.sub(pattern, "", modified_text)
                                    # 해당 셀 위치에 이미지 삽입 (셀 좌상단 기준)
                                    img = ExcelImage(value)
                                    # 필요시 크기 조절 로직 추가 가능 (우선 원본 비율/적당한 사이즈로 들어감)
                                    img.anchor = cell.coordinate
                                    ws.add_image(img)
                                else:
                                    # 일반 텍스트 데이터일 경우 문자열 치환
                                    modified_text = re.sub(pattern, str(value), modified_text)
                        
                        # 값이 변경되었다면 덮어쓰기 (서식은 그대로 유지됨)
                        if original_text != modified_text:
                            cell.value = modified_text

        # 문서 저장
        self.wb.save(output_path)
        print(f"[XLSX] 처리 완료 및 저장: {output_path}")

# 테스트 실행부
if __name__ == "__main__":
    print("XLSX 프로세서 모듈 로드 완료.")
