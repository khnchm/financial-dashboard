// .env 파일의 환경 변수를 사용하는 예제 (Node.js)

// 먼저 dotenv 패키지를 설치하세요:
// npm install dotenv

require('dotenv').config();

// OpenAI API 키 불러오기
const apiKey = process.env.OPEN_DART_API_KEY;

if (!apiKey) {
  console.error('❌ OPEN_DART_API_KEY 설정되지 않았습니다.');
  console.log('💡 .env 파일에 API 키를 추가하세요.');
  process.exit(1);
}

console.log('✅ API Key가 성공적으로 로드되었습니다!');
console.log('키 길이:', apiKey.length, '자');

// OpenAI API 사용 예제
async function callOpenAI() {
  try {
    // OpenAI 라이브러리 설치: npm install openai
    // const OpenAI = require('openai');
    // const openai = new OpenAI({ apiKey: apiKey });
    
    console.log('Open DART API를 사용할 준비가 되었습니다!');
  } catch (error) {
    console.error('에러 발생:', error.message);
  }
}

callOpenAI();

