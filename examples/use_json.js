/**
 * JSON 파일을 사용한 회사 정보 조회 예제
 */

const fs = require('fs');
const path = require('path');

/**
 * JSON 파일에서 회사 데이터 로드
 */
function loadCompanies() {
  const jsonFile = path.join('data', 'CORPCODE.json');
  
  if (!fs.existsSync(jsonFile)) {
    console.error('[ERROR] CORPCODE.json 파일이 없습니다.');
    console.log('[INFO] 먼저 download_corp_code.py를 실행하세요.');
    return null;
  }
  
  const rawData = fs.readFileSync(jsonFile, 'utf-8');
  return JSON.parse(rawData);
}

/**
 * 예제 1: 기본 정보 조회
 */
function example1BasicInfo() {
  console.log('\n' + '='.repeat(60));
  console.log('예제 1: JSON 파일 기본 정보');
  console.log('='.repeat(60));
  
  const data = loadCompanies();
  if (!data) return;
  
  const fileSize = fs.statSync('data/CORPCODE.json').size / (1024 * 1024);
  
  console.log(`전체 회사 수: ${data.total_count.toLocaleString()}개`);
  console.log(`최종 업데이트: ${data.last_update}`);
  console.log(`파일 크기: ${fileSize.toFixed(2)} MB`);
}

/**
 * 예제 2: 회사명으로 검색
 */
function example2FindByName() {
  console.log('\n' + '='.repeat(60));
  console.log('예제 2: 회사명으로 검색');
  console.log('='.repeat(60));
  
  const data = loadCompanies();
  if (!data) return;
  
  const keyword = '카카오';
  const results = data.companies.filter(c => 
    c.corp_name.includes(keyword) && c.stock_code
  );
  
  console.log(`\n"${keyword}" 검색 결과: ${results.length}개`);
  results.slice(0, 5).forEach(company => {
    console.log(`  - ${company.corp_name} (종목코드: ${company.stock_code})`);
  });
}

/**
 * 예제 3: 상장 회사만 필터링
 */
function example3ListedCompanies() {
  console.log('\n' + '='.repeat(60));
  console.log('예제 3: 상장 회사 통계');
  console.log('='.repeat(60));
  
  const data = loadCompanies();
  if (!data) return;
  
  const listed = data.companies.filter(c => c.stock_code);
  const unlisted = data.companies.filter(c => !c.stock_code);
  
  console.log(`전체 회사: ${data.companies.length.toLocaleString()}개`);
  console.log(`상장 회사: ${listed.length.toLocaleString()}개`);
  console.log(`비상장 회사: ${unlisted.length.toLocaleString()}개`);
  console.log(`상장 비율: ${(listed.length / data.companies.length * 100).toFixed(2)}%`);
}

/**
 * 예제 4: 고유번호로 회사 정보 조회
 */
function example4ByCorpCode() {
  console.log('\n' + '='.repeat(60));
  console.log('예제 4: 고유번호로 조회');
  console.log('='.repeat(60));
  
  const data = loadCompanies();
  if (!data) return;
  
  // 삼성전자 고유번호
  const corpCode = '00126380';
  const company = data.companies.find(c => c.corp_code === corpCode);
  
  if (company) {
    console.log(`\n고유번호: ${company.corp_code}`);
    console.log(`회사명: ${company.corp_name}`);
    console.log(`영문명: ${company.corp_eng_name}`);
    console.log(`종목코드: ${company.stock_code}`);
    console.log(`최종변경일자: ${company.modify_date}`);
  }
}

/**
 * 예제 5: 상장사만 별도 JSON으로 저장
 */
function example5ExportListed() {
  console.log('\n' + '='.repeat(60));
  console.log('예제 5: 상장사 데이터만 추출');
  console.log('='.repeat(60));
  
  const data = loadCompanies();
  if (!data) return;
  
  const listed = data.companies.filter(c => c.stock_code);
  
  const outputFile = 'data/corpCodeListed.json';
  const outputData = {
    total_count: listed.length,
    description: '상장 회사 목록',
    companies: listed
  };
  
  fs.writeFileSync(outputFile, JSON.stringify(outputData, null, 2), 'utf-8');
  
  const fileSize = fs.statSync(outputFile).size / (1024 * 1024);
  console.log(`상장사 ${listed.length.toLocaleString()}개 데이터를 ${outputFile}에 저장했습니다.`);
  console.log(`파일 크기: ${fileSize.toFixed(2)} MB`);
}

/**
 * 메인 실행
 */
function main() {
  console.log('='.repeat(60));
  console.log('JSON 파일 사용 예제');
  console.log('='.repeat(60));
  
  example1BasicInfo();
  example2FindByName();
  example3ListedCompanies();
  example4ByCorpCode();
  example5ExportListed();
  
  console.log('\n' + '='.repeat(60));
  console.log('모든 예제 실행 완료!');
  console.log('='.repeat(60));
}

// 스크립트 실행
if (require.main === module) {
  main();
}

module.exports = {
  loadCompanies,
  example1BasicInfo,
  example2FindByName,
  example3ListedCompanies,
  example4ByCorpCode,
  example5ExportListed
};

