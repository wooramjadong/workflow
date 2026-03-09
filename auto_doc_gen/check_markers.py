import openpyxl
import sys

def find_markers(filepath):
    print(f"[{filepath}] 파일 내의 {{마커}} 형태 텍스트를 검색합니다...")
    try:
        wb = openpyxl.load_workbook(filepath, data_only=True)
        markers = set()
        
        for sheetname in wb.sheetnames:
            ws = wb[sheetname]
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value and isinstance(cell.value, str):
                        text = cell.value
                        # 매우 단순한 마커 추출 (정규식 사용)
                        import re
                        found = re.findall(r"\{\{(.*?)\}\}", text)
                        for m in found:
                            markers.add(m)
                            
        if markers:
            print("발견된 마커들:", markers)
        else:
            print("문서 내에서 {{ }} 형태의 마커를 찾지 못했습니다.")
            print("예: {{이름}}, {{발생일자}} 등으로 문서를 수정해야 합니다.")
            
    except Exception as e:
        print(f"엑셀 파일을 읽는 도중 오류 발생: {e}")

if __name__ == "__main__":
    filepath = sys.argv[1]
    find_markers(filepath)
