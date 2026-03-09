import os
from main import generate_document

def test_excel():
    template_path = r"templates\2-1. 사고 원인분석 및 재발 방지대책.xlsx의 사본.xlsx"
    output_path = r"outputs\완성본_사고 원인분석 및 재발 방지대책.xlsx"
    
    # 템플릿에서 확인된 마커에 맞게 데이터 준비 (정규식 업데이트로 키에 있는 공백은 무시되므로 기본 키 이름만 맞춰 주면 됩니다)
    sample_data = {
        '현장명': 'A동 2층 건설현장',
        '날짜': '2026-03-07',
        '사고발생일': '2026-03-07 14:30',
        '장소': 'A동 2층 남측 슬래브',
        '협력사명': '(주)제일건설',
        '공종': '철근 콘크리트 공사',
        '재해형태': '추락(떨어짐)',
        '기인물': '안전난간',
        '가해물': '콘크리트 바닥',
        '작성자 이름': '박기사',
        '서명': '(서명)',
        '발생원인 기술적 분석': '안전난간대 미설치',
        '발생원인 관리적 분석': '작업 전 안전교육 미흡',
        '재발방지 기술적 대책': '작업 전 난간 필수 설치 확인',
        '재발방지 관리적 대책': 'TBM 시간 안전수칙 교육 강화',
        '안전관리자 이름': '이안전',
        '안전보건총괄책임자이름': '김총괄'
    }
    
    print("문서 생성을 시작합니다...")
    success = generate_document(template_path, output_path, sample_data)
    
    if success:
        print(f"테스트 완료! '{output_path}' 파일을 열어 서식과 내용을 확인해보세요.")

if __name__ == "__main__":
    test_excel()
