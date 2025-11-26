/**
 * Open DART API - 회사 코드 다운로드 스크립트
 * 공시대상회사의 고유번호를 다운로드하여 XML 파일로 저장합니다.
 */

require('dotenv').config();
const fs = require('fs');
const https = require('https');
const unzipper = require('unzipper');
const xml2js = require('xml2js');

// API 설정
const API_KEY = process.env.OPEN_DART_API_KEY;
const API_URL = 'https://opendart.fss.or.kr/api/corpCode.xml';

/**
 * 회사 코드 파일 다운로드
 */
async function downloadCorpCode() {
  // API 키 확인
  if (!API_KEY || API_KEY === 'your_api_key_here') {
    console.error('❌ OPEN_DART_API_KEY가 설정되지 않았습니다.');
    console.log('💡 .env 파일에 실제 API 키를 추가하세요.');
    return false;
  }

  console.log('📥 회사 코드 파일 다운로드 중...');

  return new Promise((resolve) => {
    const url = `${API_URL}?crtfc_key=${API_KEY}`;
    const zipFilename = 'corpCode.zip';
    const file = fs.createWriteStream(zipFilename);

    https.get(url, (response) => {
      if (response.statusCode !== 200) {
        console.error(`❌ HTTP 에러: ${response.statusCode}`);
        resolve(false);
        return;
      }

      response.pipe(file);

      file.on('finish', async () => {
        file.close();
        console.log(`✅ ZIP 파일 다운로드 완료: ${zipFilename}`);

        try {
          // ZIP 파일 압축 해제
          const xmlFilename = 'CORPCODE.xml';
          
          await fs.createReadStream(zipFilename)
            .pipe(unzipper.Extract({ path: '.' }))
            .promise();

          console.log(`✅ XML 파일 압축 해제 완료: ${xmlFilename}`);

          // 파일 크기 확인
          if (fs.existsSync(xmlFilename)) {
            const stats = fs.statSync(xmlFilename);
            const fileSizeMB = stats.size / (1024 * 1024);
            console.log(`📊 파일 크기: ${fileSizeMB.toFixed(2)} MB`);

            // XML 파일 미리보기
            console.log('\n📋 XML 파일 첫 몇 줄 미리보기:');
            const content = fs.readFileSync(xmlFilename, 'utf-8');
            const lines = content.split('\n').slice(0, 10);
            lines.forEach(line => console.log(line));
          }

          resolve(true);
        } catch (err) {
          console.error('❌ ZIP 파일 압축 해제 에러:', err.message);
          console.log('💡 API 키가 올바른지 확인하세요.');
          
          // 에러 메시지 확인
          try {
            const content = fs.readFileSync(zipFilename, 'utf-8');
            if (content.includes('status')) {
              console.log('\nAPI 응답:', content);
            }
          } catch (e) {
            // 무시
          }
          
          resolve(false);
        }
      });
    }).on('error', (err) => {
      console.error('❌ 다운로드 에러:', err.message);
      fs.unlink(zipFilename, () => {}); // 실패한 파일 삭제
      resolve(false);
    });
  });
}

/**
 * 회사 코드 XML 파일 파싱 샘플
 */
async function parseCorpCodeSample() {
  const xmlFilename = 'corpCode.xml';
  
  if (!fs.existsSync(xmlFilename)) {
    console.error('❌ XML 파일이 없습니다. 먼저 다운로드하세요.');
    return;
  }

  console.log('\n🔍 회사 코드 파싱 중...');

  try {
    const xmlData = fs.readFileSync(xmlFilename, 'utf-8');
    const parser = new xml2js.Parser();
    
    parser.parseString(xmlData, (err, result) => {
      if (err) {
        console.error('❌ XML 파싱 에러:', err.message);
        return;
      }

      const corpList = result.result.list;
      console.log(`📊 전체 회사 수: ${corpList.length} 개`);
      
      console.log('\n📋 상장 회사 샘플 (처음 10개):');
      console.log('-'.repeat(100));
      console.log(`${'고유번호'.padEnd(12)} ${'회사명'.padEnd(25)} ${'종목코드'.padEnd(10)} ${'최종변경일자'.padEnd(12)}`);
      console.log('-'.repeat(100));

      let count = 0;
      for (const corp of corpList) {
        const corpCode = corp.corp_code?.[0] || '';
        const corpName = corp.corp_name?.[0] || '';
        const stockCode = corp.stock_code?.[0] || '';
        const modifyDate = corp.modify_date?.[0] || '';

        // 상장 회사만 출력 (종목코드가 있는 경우)
        if (stockCode && stockCode.trim()) {
          console.log(`${corpCode.padEnd(12)} ${corpName.padEnd(25)} ${stockCode.padEnd(10)} ${modifyDate.padEnd(12)}`);
          count++;
          if (count >= 10) break;
        }
      }

      console.log('-'.repeat(100));
    });
  } catch (err) {
    console.error('❌ 에러:', err.message);
  }
}

/**
 * 메인 실행
 */
async function main() {
  console.log('='.repeat(60));
  console.log('Open DART API - 회사 코드 다운로드');
  console.log('='.repeat(60));

  const success = await downloadCorpCode();
  
  if (success) {
    console.log('\n✅ 다운로드가 완료되었습니다!');
    await parseCorpCodeSample();
  } else {
    console.log('\n❌ 다운로드에 실패했습니다.');
  }
}

// 스크립트 실행
if (require.main === module) {
  main();
}

module.exports = { downloadCorpCode, parseCorpCodeSample };

