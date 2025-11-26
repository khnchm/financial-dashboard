"""
Open DART API - 회사 코드 다운로드 스크립트
공시대상회사의 고유번호를 다운로드하여 XML 파일로 저장합니다.
"""

import os
import sys
import json
import requests
import zipfile
from dotenv import load_dotenv

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    # PowerShell 인코딩을 UTF-8로 설정
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    
    # 콘솔 코드 페이지를 UTF-8로 변경
    os.system('chcp 65001 > nul')

# .env 파일 로드
load_dotenv()

# API 설정
API_KEY = os.getenv('OPEN_DART_API_KEY')
API_URL = 'https://opendart.fss.or.kr/api/corpCode.xml'

def download_corp_code():
    """회사 코드 파일 다운로드"""
    
    # API 키 확인
    if not API_KEY or API_KEY == 'your_api_key_here':
        print('[ERROR] OPEN_DART_API_KEY가 설정되지 않았습니다.')
        print('[INFO] .env 파일에 실제 API 키를 추가하세요.')
        return False
    
    print('[INFO] 회사 코드 파일 다운로드 중...')
    
    try:
        # API 요청
        params = {
            'crtfc_key': API_KEY
        }
        
        response = requests.get(API_URL, params=params, stream=True)
        
        # 에러 확인
        if response.status_code != 200:
            print(f'[ERROR] HTTP 에러: {response.status_code}')
            return False
        
        # data 디렉토리 생성
        data_dir = 'data'
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # ZIP 파일 저장
        zip_filename = os.path.join(data_dir, 'corpCode.zip')
        with open(zip_filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f'[SUCCESS] ZIP 파일 다운로드 완료: {zip_filename}')
        
        # ZIP 파일 압축 해제
        xml_filename = os.path.join(data_dir, 'corpCode.xml')
        try:
            with zipfile.ZipFile(zip_filename, 'r') as zip_ref:
                zip_ref.extractall(data_dir)
            print(f'[SUCCESS] XML 파일 압축 해제 완료: {xml_filename}')
            
            # XML 파일 크기 확인
            if os.path.exists(xml_filename):
                file_size = os.path.getsize(xml_filename) / (1024 * 1024)  # MB
                print(f'[INFO] XML 파일 크기: {file_size:.2f} MB')
                
                # XML 파싱 예제
                print('\n[INFO] XML 파일 첫 몇 줄 미리보기:')
                with open(xml_filename, 'r', encoding='utf-8') as f:
                    for i, line in enumerate(f):
                        if i >= 10:  # 처음 10줄만 출력
                            break
                        print(line.rstrip())
                
                # XML을 JSON으로 변환
                print('\n[INFO] JSON 파일로 변환 중...')
                convert_xml_to_json(xml_filename)
            
            return True
            
        except zipfile.BadZipFile:
            print('[ERROR] 올바르지 않은 ZIP 파일입니다.')
            print('[INFO] API 키가 올바른지 확인하세요.')
            
            # 에러 메시지 확인
            with open(zip_filename, 'r', encoding='utf-8') as f:
                content = f.read()
                if 'status' in content:
                    print(f'\nAPI 응답: {content}')
            return False
            
    except requests.exceptions.RequestException as e:
        print(f'[ERROR] 요청 에러: {e}')
        return False
    except Exception as e:
        print(f'[ERROR] 알 수 없는 에러: {e}')
        return False

def convert_xml_to_json(xml_filename):
    """XML 파일을 JSON 파일로 변환"""
    import xml.etree.ElementTree as ET
    
    try:
        print('[INFO] XML 파싱 중...')
        tree = ET.parse(xml_filename)
        root = tree.getroot()
        
        # 회사 리스트 생성
        companies = []
        for corp in root.findall('list'):
            company = {
                'corp_code': corp.findtext('corp_code', ''),
                'corp_name': corp.findtext('corp_name', ''),
                'corp_eng_name': corp.findtext('corp_eng_name', ''),
                'stock_code': corp.findtext('stock_code', '').strip(),
                'modify_date': corp.findtext('modify_date', '')
            }
            companies.append(company)
        
        # JSON 파일로 저장
        json_filename = os.path.join('data', 'CORPCODE.json')
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump({
                'total_count': len(companies),
                'last_update': companies[0]['modify_date'] if companies else '',
                'companies': companies
            }, f, ensure_ascii=False, indent=2)
        
        json_size = os.path.getsize(json_filename) / (1024 * 1024)
        print(f'[SUCCESS] JSON 파일 생성 완료: {json_filename}')
        print(f'[INFO] JSON 파일 크기: {json_size:.2f} MB')
        print(f'[INFO] 총 {len(companies):,}개 회사 정보 저장됨')
        
        return json_filename
        
    except ET.ParseError as e:
        print(f'[ERROR] XML 파싱 에러: {e}')
        return None
    except Exception as e:
        print(f'[ERROR] 변환 에러: {e}')
        return None

def parse_corp_code_sample():
    """회사 코드 XML 파일 파싱 샘플"""
    import xml.etree.ElementTree as ET
    
    xml_filename = os.path.join('data', 'CORPCODE.xml')
    if not os.path.exists(xml_filename):
        print('[ERROR] XML 파일이 없습니다. 먼저 다운로드하세요.')
        return
    
    print('\n[INFO] 회사 코드 파싱 중...')
    
    try:
        tree = ET.parse(xml_filename)
        root = tree.getroot()
        
        print(f'[INFO] 전체 회사 수: {len(root.findall("list")):,} 개')
        print('\n[INFO] 상장 회사 샘플 (처음 10개):')
        print('-' * 90)
        print(f'{"고유번호":^12} {"회사명":^30} {"종목코드":^10} {"최종변경일자":^12}')
        print('-' * 90)
        
        count = 0
        for corp in root.findall('list'):
            corp_code = corp.findtext('corp_code', '')
            corp_name = corp.findtext('corp_name', '')
            stock_code = corp.findtext('stock_code', '')
            modify_date = corp.findtext('modify_date', '')
            
            # 상장 회사만 출력 (종목코드가 있는 경우)
            if stock_code and stock_code.strip():
                # 한글 정렬을 위한 공백 계산
                name_display = corp_name[:20] if len(corp_name) > 20 else corp_name
                print(f'{corp_code:^12} {name_display:<30} {stock_code:^10} {modify_date:^12}')
                count += 1
                if count >= 10:
                    break
        
        print('-' * 90)
        
    except ET.ParseError as e:
        print(f'[ERROR] XML 파싱 에러: {e}')
    except Exception as e:
        print(f'[ERROR] 에러: {e}')

if __name__ == '__main__':
    print('=' * 60)
    print('Open DART API - 회사 코드 다운로드')
    print('=' * 60)
    
    if download_corp_code():
        print('\n[SUCCESS] 다운로드가 완료되었습니다!')
        
        # XML 파싱 샘플 실행
        parse_corp_code_sample()
    else:
        print('\n[ERROR] 다운로드에 실패했습니다.')

