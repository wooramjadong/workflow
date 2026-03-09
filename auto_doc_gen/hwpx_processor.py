import os
import zipfile
import shutil
import tempfile
import re

class HwpxProcessor:
    def __init__(self, template_path):
        self.template_path = template_path

    def process(self, data_mapping, output_path):
        """
        data_mapping (dict): {'이름': '홍길동', '부서': '개발팀'} 형태의 딕셔너리
        output_path (str): 저장할 파일 경로
        """
        # 임시 디렉토리 생성
        temp_dir = tempfile.mkdtemp()
        
        try:
            # 1. HWPX(zip) 압축 해제
            with zipfile.ZipFile(self.template_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # 2. 본문 내용이 담긴 XML 파일들 찾기 (보통 Contents 폴더 밑에 section0.xml 등 존재)
            contents_dir = os.path.join(temp_dir, "Contents")
            if os.path.exists(contents_dir):
                for filename in os.listdir(contents_dir):
                    if filename.startswith("section") and filename.endswith(".xml"):
                        xml_path = os.path.join(contents_dir, filename)
                        
                        # 인코딩 문제 방지를 위해 utf-8로 읽고 쓰기
                        with open(xml_path, 'r', encoding='utf-8') as f:
                            xml_content = f.read()
                        
                        # 3. 마커 텍스트 치환 (정규식 이용하여 키 주변 공백 무시)
                        for key, value in data_mapping.items():
                            pattern = r"\{\{\s*" + re.escape(key) + r"\s*\}\}"
                            xml_content = re.sub(pattern, str(value), xml_content)
                            
                        # 변경된 내용 다시 쓰기
                        with open(xml_path, 'w', encoding='utf-8') as f:
                            f.write(xml_content)
                            
            # 4. 압축하여 새로운 HWPX 파일 생성
            # 기존 zipfile과 동일한 구조로 압축
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as new_zip:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        # 아카이브 내 상대 경로 지정
                        arcname = os.path.relpath(file_path, temp_dir)
                        new_zip.write(file_path, arcname)
                        
            print(f"[HWPX] 처리 완료 및 저장: {output_path}")

        finally:
            # 임시 디렉토리 정리
            shutil.rmtree(temp_dir, ignore_errors=True)

# 테스트 실행부
if __name__ == "__main__":
    print("HWPX 프로세서 모듈 로드 완료.")
