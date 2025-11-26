"""
corpCodeListed.json을 SQLite 데이터베이스로 변환
빠른 회사 검색을 위한 인덱스 생성
"""

import os
import sys
import json
import sqlite3

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    os.system('chcp 65001 > nul')

def create_database():
    """JSON 파일을 SQLite 데이터베이스로 변환"""
    
    json_file = os.path.join('data', 'corpCodeListed.json')
    db_file = os.path.join('data', 'companies.db')
    
    if not os.path.exists(json_file):
        print('[ERROR] corpCodeListed.json 파일이 없습니다.')
        print('[INFO] 먼저 download_corp_code.py를 실행하세요.')
        return False
    
    print('[INFO] JSON 파일 로드 중...')
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    companies = data.get('companies', [])
    print(f'[INFO] {len(companies):,}개 회사 데이터 로드 완료')
    
    # 기존 데이터베이스 삭제
    if os.path.exists(db_file):
        os.remove(db_file)
        print('[INFO] 기존 데이터베이스 삭제')
    
    # SQLite 데이터베이스 생성
    print('[INFO] SQLite 데이터베이스 생성 중...')
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    # 테이블 생성
    cursor.execute('''
        CREATE TABLE companies (
            corp_code TEXT PRIMARY KEY,
            corp_name TEXT NOT NULL,
            corp_eng_name TEXT,
            stock_code TEXT NOT NULL,
            modify_date TEXT
        )
    ''')
    
    # 검색 성능을 위한 인덱스 생성
    cursor.execute('CREATE INDEX idx_corp_name ON companies(corp_name)')
    cursor.execute('CREATE INDEX idx_stock_code ON companies(stock_code)')
    cursor.execute('CREATE INDEX idx_corp_eng_name ON companies(corp_eng_name)')
    
    # 전체 텍스트 검색을 위한 FTS5 가상 테이블 생성
    cursor.execute('''
        CREATE VIRTUAL TABLE companies_fts USING fts5(
            corp_code,
            corp_name,
            corp_eng_name,
            stock_code,
            content=companies,
            content_rowid=rowid
        )
    ''')
    
    # 데이터 삽입
    print('[INFO] 데이터 삽입 중...')
    insert_query = '''
        INSERT INTO companies (corp_code, corp_name, corp_eng_name, stock_code, modify_date)
        VALUES (?, ?, ?, ?, ?)
    '''
    
    data_to_insert = [
        (
            company['corp_code'],
            company['corp_name'],
            company['corp_eng_name'],
            company['stock_code'],
            company['modify_date']
        )
        for company in companies
    ]
    
    cursor.executemany(insert_query, data_to_insert)
    
    # FTS 테이블에도 데이터 삽입
    cursor.execute('''
        INSERT INTO companies_fts(corp_code, corp_name, corp_eng_name, stock_code)
        SELECT corp_code, corp_name, corp_eng_name, stock_code FROM companies
    ''')
    
    conn.commit()
    
    # 통계 정보
    cursor.execute('SELECT COUNT(*) FROM companies')
    count = cursor.fetchone()[0]
    
    db_size = os.path.getsize(db_file) / (1024 * 1024)
    
    print(f'[SUCCESS] 데이터베이스 생성 완료: {db_file}')
    print(f'[INFO] 총 {count:,}개 회사 정보 저장')
    print(f'[INFO] 데이터베이스 크기: {db_size:.2f} MB')
    
    # 샘플 검색 테스트
    print('\n[INFO] 검색 테스트...')
    cursor.execute('''
        SELECT corp_code, corp_name, stock_code 
        FROM companies 
        WHERE corp_name LIKE ?
        LIMIT 5
    ''', ('%삼성%',))
    
    results = cursor.fetchall()
    print('삼성 검색 결과:')
    for corp_code, corp_name, stock_code in results:
        print(f'  - {corp_name} ({stock_code}): {corp_code}')
    
    conn.close()
    return True

if __name__ == '__main__':
    print('=' * 60)
    print('회사 정보 데이터베이스 생성')
    print('=' * 60)
    
    if create_database():
        print('\n[SUCCESS] 데이터베이스 생성이 완료되었습니다!')
    else:
        print('\n[ERROR] 데이터베이스 생성에 실패했습니다.')

