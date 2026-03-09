import os
from docx import Document
import re

class DocxProcessor:
    def __init__(self, template_path):
        self.template_path = template_path
        self.doc = Document(template_path)

    def replace_text_in_runs(self, paragraph, mapping):
        """
        단락(paragraph) 내의 런(run)들을 순회하며 매핑된 데이터를 치환합니다.
        가장 세밀한 단위인 run에서 치환해야 굵기, 색상 등 서식이 유지됩니다.
        주의: {{마커}} 텍스트가 여러 run에 걸쳐 쪼개져 있으면 인식이 어려울 수 있으나,
        템플릿 작성 시 마커를 한 번에 입력하면 보통 하나의 run으로 취급됩니다.
        """
        for run in paragraph.runs:
            for key, value in mapping.items():
                pattern = r"\{\{\s*" + re.escape(key) + r"\s*\}\}"
                run.text = re.sub(pattern, str(value), run.text)

    def process(self, data_mapping, output_path):
        """
        data_mapping (dict): {'이름': '홍길동', '부서': '개발팀'} 형태의 딕셔너리
        output_path (str): 저장할 파일 경로
        """
        # 1. 일반 문단 치환
        for paragraph in self.doc.paragraphs:
            self.replace_text_in_runs(paragraph, data_mapping)

        # 2. 표(Table) 내부 텍스트 치환
        for table in self.doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        self.replace_text_in_runs(paragraph, data_mapping)

        # 문서 저장
        self.doc.save(output_path)
        print(f"[DOCX] 처리 완료 및 저장: {output_path}")

# 테스트 실행부
if __name__ == "__main__":
    # 이 부분은 테스트를 위한 임시 코드입니다.
    print("DOCX 프로세서 모듈 로드 완료.")
