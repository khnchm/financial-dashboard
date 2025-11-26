"""
재무제표 시각화 웹 애플리케이션
Flask 백엔드 API 서버
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sqlite3
import requests
import os
from dotenv import load_dotenv
from openai import OpenAI

# 환경 변수 로드
load_dotenv()

app = Flask(__name__)
CORS(app)

# API 설정
API_KEY = os.getenv('OPEN_DART_API_KEY')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
API_BASE_URL = 'https://opendart.fss.or.kr/api'
DB_PATH = os.path.join('data', 'companies.db')

# OpenAI 클라이언트 초기화
openai_client = None
if OPENAI_API_KEY and OPENAI_API_KEY != 'your_openai_api_key_here':
    openai_client = OpenAI(api_key=OPENAI_API_KEY)

def get_db_connection():
    """데이터베이스 연결"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@app.route('/api/search/company', methods=['GET'])
def search_company():
    """회사명으로 회사 검색"""
    keyword = request.args.get('keyword', '')
    
    if not keyword:
        return jsonify({'error': '검색어를 입력해주세요.'}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # LIKE 검색 (부분 일치)
        cursor.execute('''
            SELECT corp_code, corp_name, corp_eng_name, stock_code
            FROM companies
            WHERE corp_name LIKE ? OR corp_eng_name LIKE ? OR stock_code LIKE ?
            ORDER BY 
                CASE 
                    WHEN corp_name = ? THEN 1
                    WHEN corp_name LIKE ? THEN 2
                    ELSE 3
                END,
                corp_name
            LIMIT 20
        ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', keyword, f'{keyword}%'))
        
        results = cursor.fetchall()
        conn.close()
        
        companies = [
            {
                'corp_code': row['corp_code'],
                'corp_name': row['corp_name'],
                'corp_eng_name': row['corp_eng_name'],
                'stock_code': row['stock_code']
            }
            for row in results
        ]
        
        return jsonify({
            'success': True,
            'count': len(companies),
            'companies': companies
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/company/<corp_code>', methods=['GET'])
def get_company_info(corp_code):
    """고유번호로 회사 정보 조회"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT corp_code, corp_name, corp_eng_name, stock_code, modify_date
            FROM companies
            WHERE corp_code = ?
        ''', (corp_code,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return jsonify({
                'success': True,
                'company': {
                    'corp_code': row['corp_code'],
                    'corp_name': row['corp_name'],
                    'corp_eng_name': row['corp_eng_name'],
                    'stock_code': row['stock_code'],
                    'modify_date': row['modify_date']
                }
            })
        else:
            return jsonify({'error': '회사를 찾을 수 없습니다.'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/financial/<corp_code>', methods=['GET'])
def get_financial_statement(corp_code):
    """재무제표 데이터 조회"""
    bsns_year = request.args.get('bsns_year', '2023')
    reprt_code = request.args.get('reprt_code', '11011')  # 기본값: 사업보고서
    
    if not API_KEY or API_KEY == 'your_api_key_here':
        return jsonify({'error': 'API 키가 설정되지 않았습니다.'}), 500
    
    try:
        # Open DART API 호출
        url = f'{API_BASE_URL}/fnlttSinglAcnt.json'
        params = {
            'crtfc_key': API_KEY,
            'corp_code': corp_code,
            'bsns_year': bsns_year,
            'reprt_code': reprt_code
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get('status') != '000':
            return jsonify({
                'error': data.get('message', '데이터를 가져올 수 없습니다.'),
                'status': data.get('status')
            }), 400
        
        # 데이터 가공
        financial_data = process_financial_data(data.get('list', []))
        
        return jsonify({
            'success': True,
            'bsns_year': bsns_year,
            'reprt_code': reprt_code,
            'data': financial_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def process_financial_data(raw_data):
    """재무제표 데이터 가공"""
    result = {
        'consolidated': {  # 연결재무제표 (CFS)
            'balance_sheet': [],  # 재무상태표 (BS)
            'income_statement': []  # 손익계산서 (IS)
        },
        'separate': {  # 재무제표 (OFS)
            'balance_sheet': [],
            'income_statement': []
        }
    }
    
    for item in raw_data:
        fs_div = item.get('fs_div')  # CFS or OFS
        sj_div = item.get('sj_div')  # BS or IS
        
        processed_item = {
            'account_nm': item.get('account_nm'),
            'thstrm_nm': item.get('thstrm_nm'),
            'thstrm_amount': parse_amount(item.get('thstrm_amount')),
            'frmtrm_nm': item.get('frmtrm_nm'),
            'frmtrm_amount': parse_amount(item.get('frmtrm_amount')),
            'bfefrmtrm_nm': item.get('bfefrmtrm_nm'),
            'bfefrmtrm_amount': parse_amount(item.get('bfefrmtrm_amount')),
            'currency': item.get('currency'),
            'ord': item.get('ord')
        }
        
        # 분류에 따라 저장
        if fs_div == 'CFS':
            if sj_div == 'BS':
                result['consolidated']['balance_sheet'].append(processed_item)
            elif sj_div == 'IS':
                result['consolidated']['income_statement'].append(processed_item)
        elif fs_div == 'OFS':
            if sj_div == 'BS':
                result['separate']['balance_sheet'].append(processed_item)
            elif sj_div == 'IS':
                result['separate']['income_statement'].append(processed_item)
    
    return result

def parse_amount(amount_str):
    """금액 문자열을 숫자로 변환"""
    if not amount_str:
        return 0
    try:
        # 쉼표 제거 후 숫자로 변환
        return int(amount_str.replace(',', ''))
    except:
        return 0

@app.route('/api/reports', methods=['GET'])
def get_report_types():
    """보고서 종류 목록"""
    reports = [
        {'code': '11011', 'name': '사업보고서'},
        {'code': '11012', 'name': '반기보고서'},
        {'code': '11013', 'name': '1분기보고서'},
        {'code': '11014', 'name': '3분기보고서'}
    ]
    return jsonify({'success': True, 'reports': reports})

@app.route('/api/ai/analyze', methods=['POST'])
def analyze_financial():
    """AI를 사용한 재무제표 분석"""
    # API 키 체크
    if not OPENAI_API_KEY or OPENAI_API_KEY == 'your_openai_api_key_here':
        return jsonify({
            'error': 'OpenAI API 키가 설정되지 않았습니다. .env 파일에 OPENAI_API_KEY를 입력해주세요.'
        }), 500
    
    if not openai_client:
        return jsonify({
            'error': 'OpenAI 클라이언트 초기화에 실패했습니다. API 키를 확인해주세요.'
        }), 500
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '요청 데이터가 없습니다.'}), 400
            
        company_name = data.get('company_name', '')
        financial_data = data.get('financial_data', {})
        fs_type = data.get('fs_type', 'consolidated')
        
        if not company_name:
            return jsonify({'error': '회사명이 없습니다.'}), 400
        
        # 재무 데이터 요약 생성
        fs_data = financial_data.get(fs_type, {})
        balance_sheet = fs_data.get('balance_sheet', [])
        income_statement = fs_data.get('income_statement', [])
        
        if not balance_sheet and not income_statement:
            return jsonify({'error': '분석할 재무 데이터가 없습니다.'}), 400
        
        # 주요 계정 추출
        summary = create_financial_summary(company_name, balance_sheet, income_statement)
        
        print(f"[INFO] AI 분석 요청: {company_name}")
        
        # OpenAI API 호출
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": """당신은 친절한 재무 분석 전문가입니다. 
                    일반인도 쉽게 이해할 수 있도록 재무제표를 설명해주세요.
                    다음 가이드라인을 따라주세요:
                    1. 어려운 전문 용어는 쉬운 말로 풀어서 설명
                    2. 숫자는 조원/억원 단위로 읽기 쉽게 표현
                    3. 회사의 재무 상태가 좋은지 나쁜지 명확하게 평가
                    4. 전년 대비 변화가 있다면 그 의미를 설명
                    5. 이모지를 적절히 사용하여 가독성 향상
                    6. 마지막에 한줄 요약 제공"""
                },
                {
                    "role": "user",
                    "content": f"""다음은 {company_name}의 재무제표 요약입니다. 
                    일반인도 쉽게 이해할 수 있도록 분석해주세요.
                    
{summary}

위 내용을 바탕으로:
1. 이 회사의 재무 상태는 어떤가요?
2. 돈을 잘 벌고 있나요?
3. 빚은 많은 편인가요?
4. 투자자 입장에서 어떻게 봐야 할까요?

친절하고 이해하기 쉽게 설명해주세요."""
                }
            ],
            max_tokens=1500,
            temperature=0.7
        )
        
        analysis = response.choices[0].message.content
        print(f"[SUCCESS] AI 분석 완료: {company_name}")
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'company_name': company_name
        })
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        print(f"[ERROR] AI 분석 실패: {error_msg}")
        print(traceback.format_exc())
        
        # 사용자 친화적 에러 메시지
        if "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
            return jsonify({
                'error': '🔑 OpenAI API 키가 유효하지 않습니다.\n.env 파일의 OPENAI_API_KEY를 확인해주세요.'
            }), 500
        elif "insufficient_quota" in error_msg.lower() or "quota" in error_msg.lower():
            return jsonify({
                'error': '💳 OpenAI API 사용 한도를 초과했습니다.\n\n해결 방법:\n1. https://platform.openai.com/account/billing 접속\n2. 결제 수단 추가 또는 크레딧 충전\n3. 새 API 키 발급 후 .env 파일 업데이트'
            }), 500
        elif "rate_limit" in error_msg.lower():
            return jsonify({
                'error': '⏱️ API 요청이 너무 많습니다.\n잠시 후 (약 1분) 다시 시도해주세요.'
            }), 500
        else:
            return jsonify({'error': f'❌ AI 분석 중 오류 발생:\n{error_msg}'}), 500

def create_financial_summary(company_name, balance_sheet, income_statement):
    """재무 데이터 요약 생성"""
    summary_lines = [f"회사명: {company_name}", ""]
    
    # 재무상태표 주요 항목
    summary_lines.append("【재무상태표 주요 항목】")
    key_bs_accounts = ['자산총계', '부채총계', '자본총계', '유동자산', '비유동자산', '유동부채', '비유동부채']
    for item in balance_sheet:
        if item.get('account_nm') in key_bs_accounts:
            thstrm = format_amount_for_ai(item.get('thstrm_amount', 0))
            frmtrm = format_amount_for_ai(item.get('frmtrm_amount', 0))
            summary_lines.append(f"- {item['account_nm']}: 당기 {thstrm}, 전기 {frmtrm}")
    
    summary_lines.append("")
    
    # 손익계산서 주요 항목
    summary_lines.append("【손익계산서 주요 항목】")
    key_is_accounts = ['매출액', '영업이익', '당기순이익(손실)', '법인세차감전 순이익']
    for item in income_statement:
        if item.get('account_nm') in key_is_accounts:
            thstrm = format_amount_for_ai(item.get('thstrm_amount', 0))
            frmtrm = format_amount_for_ai(item.get('frmtrm_amount', 0))
            summary_lines.append(f"- {item['account_nm']}: 당기 {thstrm}, 전기 {frmtrm}")
    
    return "\n".join(summary_lines)

def format_amount_for_ai(amount):
    """AI 분석용 금액 포맷팅"""
    if amount == 0:
        return "0원"
    
    abs_amount = abs(amount)
    sign = "-" if amount < 0 else ""
    
    if abs_amount >= 1000000000000:  # 조 단위
        return f"{sign}{abs_amount / 1000000000000:.1f}조원"
    elif abs_amount >= 100000000:  # 억 단위
        return f"{sign}{abs_amount / 100000000:.0f}억원"
    elif abs_amount >= 10000:  # 만 단위
        return f"{sign}{abs_amount / 10000:.0f}만원"
    else:
        return f"{sign}{abs_amount:,}원"

if __name__ == '__main__':
    # 데이터베이스 존재 확인
    if not os.path.exists(DB_PATH):
        print('[ERROR] 데이터베이스가 없습니다.')
        print('[INFO] python scripts/create_database.py를 먼저 실행하세요.')
    else:
        # 환경 변수에서 포트 가져오기 (배포 환경 지원)
        port = int(os.environ.get('PORT', 5000))
        debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
        
        print('[INFO] 재무제표 시각화 서버 시작...')
        print(f'[INFO] http://localhost:{port} 에서 접속 가능합니다.')
        app.run(debug=debug, host='0.0.0.0', port=port)

