import openpyxl

def debug_replace():
    template_path = r"templates\2-1. 사고 원인분석 및 재발 방지대책.xlsx의 사본.xlsx"
    wb = openpyxl.load_workbook(template_path)
    
    data_mapping = {
        '공종': '철근 콘크리트 공사',
        '작업내용': '2층 슬래브 철근 배근 작업',
        '발생장소': 'A동 2층 남측 슬래브',
        '재해자': '김철수 (철근공, 45세)',
        '재해형태': '추락(떨어짐)',
        '사고원인': '안전난간대 미설치 상태에서 작업 중 발을 헛디딤.',
        '재발방지대책': '작업 전 난간 설치',
        '발생일자': '2026-03-07' # 키 수정
    }
    
    print("디버깅 시작...")
    replaced_count = 0
    for sheetname in wb.sheetnames:
        ws = wb[sheetname]
        for row in ws.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    original_text = cell.value
                    modified_text = original_text
                    
                    for key, value in data_mapping.items():
                        marker = f"{{{{{key}}}}}"
                        if marker in modified_text:
                            print(f"[{cell.coordinate}] 발견: '{marker}' -> '{value}'")
                            modified_text = modified_text.replace(marker, str(value))
                    
                    if original_text != modified_text:
                        print(f"[{cell.coordinate}] 값 변경됨: {original_text} -> {modified_text}")
                        cell.value = modified_text
                        replaced_count += 1
                        
    print(f"총 {replaced_count}개 셀 변경됨.")
    wb.save(r"outputs\디버깅_결과.xlsx")

if __name__ == "__main__":
    debug_replace()
