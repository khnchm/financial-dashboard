"""
Open DART API - 회사 검색 스크립트
다운로드된 CORPCODE.xml에서 회사를 검색합니다.
"""

import os
import sys
import json
import xml.etree.ElementTree as ET

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    os.system('chcp 65001 > nul')

def load_companies_from_json():
    """JSON 파일에서 회사 데이터 로드"""
    json_filename = os.path.join('data', 'corpCode.json')
    
    if os.path.exists(json_filename):
        print('[INFO] JSON 파일에서 데이터 로드 중...')
        with open(json_filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data['companies']
    
    # JSON이 없으면 XML 파싱
    xml_filename = os.path.join('data', 'corpCode.xml')
    if os.path.exists(xml_filename):
        print('[INFO] XML 파일에서 데이터 로드 중...')
        tree = ET.parse(xml_filename)
        root = tree.getroot()
        
        companies = []
        for corp in root.findall('list'):
            companies.append({
                'corp_code': corp.findtext('corp_code', ''),
                'corp_name': corp.findtext('corp_name', ''),
                'corp_eng_name': corp.findtext('corp_eng_name', ''),
                'stock_code': corp.findtext('stock_code', '').strip(),
                'modify_date': corp.findtext('modify_date', '')
            })
        return companies
    
    return None

def search_company(keyword):
    """회사명으로 검색"""
    companies = load_companies_from_json()
    
    if companies is None:
        print('[ERROR] 회사 데이터 파일이 없습니다.')
        print('[INFO] 먼저 download_corp_code.py를 실행하세요.')
        return
    
    print(f'\n[INFO] "{keyword}" 검색 중...\n')
    
    try:
        results = []
        for company in companies:
            corp_code = company['corp_code']
            corp_name = company['corp_name']
            corp_eng_name = company['corp_eng_name']
            stock_code = company['stock_code']
            modify_date = company['modify_date']
            
            # 회사명에 키워드가 포함된 경우
            if keyword.lower() in corp_name.lower() or keyword.lower() in corp_eng_name.lower():
                results.append({
                    'corp_code': corp_code,
                    'corp_name': corp_name,
                    'corp_eng_name': corp_eng_name,
                    'stock_code': stock_code if stock_code else '-',
                    'modify_date': modify_date,
                    'is_listed': bool(stock_code)
                })
        
        if not results:
            print(f'[INFO] "{keyword}"에 대한 검색 결과가 없습니다.')
            return
        
        # 결과 출력
        print(f'[SUCCESS] {len(results):,}개의 회사를 찾았습니다.\n')
        print('=' * 110)
        print(f'{"고유번호":^12} {"회사명":^30} {"종목코드":^10} {"상장여부":^10} {"최종변경일자":^12}')
        print('=' * 110)
        
        # 상장사 우선 정렬
        results.sort(key=lambda x: (not x['is_listed'], x['corp_name']))
        
        for result in results[:50]:  # 최대 50개만 표시
            listed = '상장' if result['is_listed'] else '비상장'
            name_display = result['corp_name'][:20] if len(result['corp_name']) > 20 else result['corp_name']
            print(f'{result["corp_code"]:^12} {name_display:<30} {result["stock_code"]:^10} {listed:^10} {result["modify_date"]:^12}')
        
        print('=' * 110)
        
        if len(results) > 50:
            print(f'\n[INFO] 결과가 50개를 초과하여 처음 50개만 표시합니다.')
        
    except ET.ParseError as e:
        print(f'[ERROR] XML 파싱 에러: {e}')
    except Exception as e:
        print(f'[ERROR] 에러: {e}')

def get_company_by_code(corp_code):
    """고유번호로 회사 정보 조회"""
    companies = load_companies_from_json()
    
    if companies is None:
        print('[ERROR] 회사 데이터 파일이 없습니다.')
        print('[INFO] 먼저 download_corp_code.py를 실행하세요.')
        return None
    
    print(f'\n[INFO] 고유번호 {corp_code} 조회 중...\n')
    
    try:
        for company in companies:
            if company['corp_code'] == corp_code:
                corp_name = company['corp_name']
                corp_eng_name = company['corp_eng_name']
                stock_code = company['stock_code']
                modify_date = company['modify_date']
                
                print('=' * 60)
                print('회사 정보')
                print('=' * 60)
                print(f'고유번호:     {corp_code}')
                print(f'회사명:       {corp_name}')
                print(f'영문명:       {corp_eng_name}')
                print(f'종목코드:     {stock_code if stock_code else "-"}')
                print(f'상장여부:     {"상장" if stock_code else "비상장"}')
                print(f'최종변경일자: {modify_date}')
                print('=' * 60)
                return
        
        print(f'[INFO] 고유번호 {corp_code}에 해당하는 회사를 찾을 수 없습니다.')
        
    except ET.ParseError as e:
        print(f'[ERROR] XML 파싱 에러: {e}')
    except Exception as e:
        print(f'[ERROR] 에러: {e}')

if __name__ == '__main__':
    print('=' * 60)
    print('Open DART API - 회사 검색')
    print('=' * 60)
    
    if len(sys.argv) < 2:
        print('\n사용법:')
        print('  PowerShell: .\\scripts\\run_search.ps1 <검색어>')
        print('  Python: python scripts/search_company.py <검색어>')
        print('\n예제:')
        print('  .\\scripts\\run_search.ps1 삼성')
        print('  python scripts/search_company.py 00126380')
        sys.exit(1)
    
    query = ' '.join(sys.argv[1:])
    
    # 8자리 숫자면 고유번호로 간주
    if len(query) == 8 and query.isdigit():
        get_company_by_code(query)
    else:
        search_company(query)

