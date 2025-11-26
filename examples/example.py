# .env 파일의 환경 변수를 사용하는 예제 (Python)

# 먼저 python-dotenv 패키지를 설치하세요:
# pip install python-dotenv

from dotenv import load_dotenv
import os

# .env 파일 로드
load_dotenv()

# OPEN DART API 키 불러오기
api_key = os.getenv('OPEN_DART_API_KEY')

if not api_key or api_key == 'your_api_key_here':
    print('❌ OPENAI_API_KEY가 설정되지 않았습니다.')
    print('💡 .env 파일에 실제 API 키를 추가하세요.')
    exit(1)

print('✅ API Key가 성공적으로 로드되었습니다!')
print(f'키 길이: {len(api_key)} 자')

# OpenAI API 사용 예제
def call_openai():
    try:
        # OpenAI 라이브러리 설치: pip install openai
        # from openai import OpenAI
        # client = OpenAI(api_key=api_key)
        
        print('OpenAI API를 사용할 준비가 되었습니다!')
    except Exception as e:
        print(f'에러 발생: {e}')

if __name__ == '__main__':
    call_openai()

