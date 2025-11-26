"""
JSON 파일을 사용한 회사 정보 조회 예제
"""

import json
import os
import sys

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    os.system('chcp 65001 > nul')

def load_companies():
    """JSON 파일에서 회사 데이터 로드"""
    json_file = os.path.join('data', 'CORPCODE.json')
    
    if not os.path.exists(json_file):
        print('[ERROR] CORPCODE.json 파일이 없습니다.')
        print('[INFO] 먼저 download_corp_code.py를 실행하세요.')
        return None
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data

def example_1_basic_info():
    """예제 1: 기본 정보 조회"""
    print('\n' + '=' * 60)
    print('예제 1: JSON 파일 기본 정보')
    print('=' * 60)
    
    data = load_companies()
    if not data:
        return
    
    print(f"전체 회사 수: {data['total_count']:,}개")
    print(f"최종 업데이트: {data['last_update']}")
    print(f"파일 크기: {os.path.getsize('data/CORPCODE.json') / (1024*1024):.2f} MB")

def example_2_find_by_name():
    """예제 2: 회사명으로 검색"""
    print('\n' + '=' * 60)
    print('예제 2: 회사명으로 검색')
    print('=' * 60)
    
    data = load_companies()
    if not data:
        return
    
    keyword = "카카오"
    results = [c for c in data['companies'] 
               if keyword in c['corp_name'] and c['stock_code']]
    
    print(f'\n"{keyword}" 검색 결과: {len(results)}개')
    for company in results[:5]:
        print(f"  - {company['corp_name']} (종목코드: {company['stock_code']})")

def example_3_listed_companies():
    """예제 3: 상장 회사만 필터링"""
    print('\n' + '=' * 60)
    print('예제 3: 상장 회사 통계')
    print('=' * 60)
    
    data = load_companies()
    if not data:
        return
    
    listed = [c for c in data['companies'] if c['stock_code']]
    unlisted = [c for c in data['companies'] if not c['stock_code']]
    
    print(f"전체 회사: {len(data['companies']):,}개")
    print(f"상장 회사: {len(listed):,}개")
    print(f"비상장 회사: {len(unlisted):,}개")
    print(f"상장 비율: {len(listed)/len(data['companies'])*100:.2f}%")

def example_4_by_corp_code():
    """예제 4: 고유번호로 회사 정보 조회"""
    print('\n' + '=' * 60)
    print('예제 4: 고유번호로 조회')
    print('=' * 60)
    
    data = load_companies()
    if not data:
        return
    
    # 삼성전자 고유번호
    corp_code = "00126380"
    
    company = next((c for c in data['companies'] 
                   if c['corp_code'] == corp_code), None)
    
    if company:
        print(f"\n고유번호: {company['corp_code']}")
        print(f"회사명: {company['corp_name']}")
        print(f"영문명: {company['corp_eng_name']}")
        print(f"종목코드: {company['stock_code']}")
        print(f"최종변경일자: {company['modify_date']}")

def example_5_export_listed():
    """예제 5: 상장사만 별도 JSON으로 저장"""
    print('\n' + '=' * 60)
    print('예제 5: 상장사 데이터만 추출')
    print('=' * 60)
    
    data = load_companies()
    if not data:
        return
    
    listed = [c for c in data['companies'] if c['stock_code']]
    
    output_file = 'data/corpCodeListed.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'total_count': len(listed),
            'description': '상장 회사 목록',
            'companies': listed
        }, f, ensure_ascii=False, indent=2)
    
    print(f"상장사 {len(listed):,}개 데이터를 {output_file}에 저장했습니다.")
    print(f"파일 크기: {os.path.getsize(output_file) / (1024*1024):.2f} MB")

if __name__ == '__main__':
    print('=' * 60)
    print('JSON 파일 사용 예제')
    print('=' * 60)
    
    example_1_basic_info()
    example_2_find_by_name()
    example_3_listed_companies()
    example_4_by_corp_code()
    example_5_export_listed()
    
    print('\n' + '=' * 60)
    print('모든 예제 실행 완료!')
    print('=' * 60)

