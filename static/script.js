// 전역 변수
let selectedCompany = null;
let financialData = null;
let charts = {};

// Chart.js 기본 설정 - datalabels 플러그인 등록
Chart.register(ChartDataLabels);

// DOM 요소
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const searchResults = document.getElementById('searchResults');
const companyInfo = document.getElementById('companyInfo');
const companyName = document.getElementById('companyName');
const stockCode = document.getElementById('stockCode');
const corpCode = document.getElementById('corpCode');
const filterSection = document.getElementById('filterSection');
const yearSelect = document.getElementById('yearSelect');
const loadDataBtn = document.getElementById('loadDataBtn');
const loading = document.getElementById('loading');
const financialDataSection = document.getElementById('financialData');

// 이벤트 리스너
searchBtn.addEventListener('click', searchCompany);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') searchCompany();
});
loadDataBtn.addEventListener('click', loadFinancialData);

// 탭 버튼
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        switchTab(tabName);
    });
});

// 년도 선택 초기화
function initYearSelect() {
    const currentYear = new Date().getFullYear();
    yearSelect.innerHTML = '';
    for (let year = currentYear - 1; year >= 2015; year--) {
        const option = document.createElement('option');
        option.value = year;
        option.textContent = year + '년';
        yearSelect.appendChild(option);
    }
}
initYearSelect();

// 회사 검색
async function searchCompany() {
    const keyword = searchInput.value.trim();
    
    if (!keyword) {
        alert('검색어를 입력해주세요.');
        return;
    }
    
    try {
        const response = await fetch(`/api/search/company?keyword=${encodeURIComponent(keyword)}`);
        const data = await response.json();
        
        if (data.success) {
            displaySearchResults(data.companies);
        } else {
            alert('검색 중 오류가 발생했습니다.');
        }
    } catch (error) {
        console.error('검색 오류:', error);
        alert('검색 중 오류가 발생했습니다.');
    }
}

// 검색 결과 표시
function displaySearchResults(companies) {
    searchResults.innerHTML = '';
    
    if (companies.length === 0) {
        searchResults.innerHTML = '<div style="padding: 20px; text-align: center; color: #666;">검색 결과가 없습니다.</div>';
        return;
    }
    
    companies.forEach(company => {
        const item = document.createElement('div');
        item.className = 'company-item';
        item.innerHTML = `
            <div>
                <div class="company-name">${company.corp_name}</div>
                <div class="company-code">${company.corp_eng_name || ''}</div>
            </div>
            <div>
                <span class="stock-code">${company.stock_code}</span>
            </div>
        `;
        item.addEventListener('click', () => selectCompany(company));
        searchResults.appendChild(item);
    });
}

// 회사 선택
function selectCompany(company) {
    selectedCompany = company;
    
    // 회사 정보 표시
    companyName.textContent = company.corp_name;
    stockCode.textContent = `종목코드: ${company.stock_code}`;
    corpCode.textContent = `고유번호: ${company.corp_code}`;
    
    // UI 업데이트
    companyInfo.classList.remove('hidden');
    filterSection.classList.remove('hidden');
    searchResults.innerHTML = '';
    
    // 기존 재무제표 숨기기
    financialDataSection.classList.add('hidden');
}

// 재무제표 데이터 불러오기
async function loadFinancialData() {
    if (!selectedCompany) {
        alert('회사를 먼저 선택해주세요.');
        return;
    }
    
    const bsnsYear = yearSelect.value;
    const reprtCode = document.getElementById('reportSelect').value;
    
    // 로딩 표시
    loading.classList.remove('hidden');
    financialDataSection.classList.add('hidden');
    
    try {
        const response = await fetch(
            `/api/financial/${selectedCompany.corp_code}?bsns_year=${bsnsYear}&reprt_code=${reprtCode}`
        );
        const data = await response.json();
        
        if (data.success) {
            financialData = data.data;
            displayFinancialData();
        } else {
            alert(`데이터를 불러올 수 없습니다.\n${data.error}`);
        }
    } catch (error) {
        console.error('데이터 로드 오류:', error);
        alert('데이터를 불러오는 중 오류가 발생했습니다.');
    } finally {
        loading.classList.add('hidden');
    }
}

// 재무제표 데이터 표시
function displayFinancialData() {
    const fsType = document.getElementById('fsTypeSelect').value;
    const data = financialData[fsType];
    
    // 재무상태표
    displayBalanceSheet(data.balance_sheet);
    
    // 손익계산서
    displayIncomeStatement(data.income_statement);
    
    // 차트
    displayCharts(data);
    
    // 섹션 표시
    financialDataSection.classList.remove('hidden');
}

// 재무상태표 표시
function displayBalanceSheet(data) {
    const container = document.getElementById('balanceSheet');
    
    if (!data || data.length === 0) {
        container.innerHTML = '<p>데이터가 없습니다.</p>';
        return;
    }
    
    const table = createFinancialTable(data);
    container.innerHTML = '';
    container.appendChild(table);
}

// 손익계산서 표시
function displayIncomeStatement(data) {
    const container = document.getElementById('incomeStatement');
    
    if (!data || data.length === 0) {
        container.innerHTML = '<p>데이터가 없습니다.</p>';
        return;
    }
    
    const table = createFinancialTable(data);
    container.innerHTML = '';
    container.appendChild(table);
}

// 재무제표 테이블 생성
function createFinancialTable(data) {
    const table = document.createElement('table');
    
    // 헤더
    const thead = document.createElement('thead');
    const headerRow = document.createElement('tr');
    headerRow.innerHTML = `
        <th>계정명</th>
        <th>${data[0].thstrm_nm}<br><span style="font-size:0.85em;color:#888;">(단위: 억원)</span></th>
        <th>${data[0].frmtrm_nm}<br><span style="font-size:0.85em;color:#888;">(단위: 억원)</span></th>
        ${data[0].bfefrmtrm_nm ? `<th>${data[0].bfefrmtrm_nm}<br><span style="font-size:0.85em;color:#888;">(단위: 억원)</span></th>` : ''}
    `;
    thead.appendChild(headerRow);
    table.appendChild(thead);
    
    // 바디
    const tbody = document.createElement('tbody');
    data.forEach(item => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><strong>${item.account_nm}</strong></td>
            <td class="amount">${formatNumberInBillions(item.thstrm_amount)}</td>
            <td class="amount">${formatNumberInBillions(item.frmtrm_amount)}</td>
            ${item.bfefrmtrm_amount ? `<td class="amount">${formatNumberInBillions(item.bfefrmtrm_amount)}</td>` : ''}
        `;
        tbody.appendChild(row);
    });
    table.appendChild(tbody);
    
    return table;
}

// 차트 표시
function displayCharts(data) {
    // 기존 차트 제거
    Object.values(charts).forEach(chart => chart.destroy());
    charts = {};
    
    const bs = data.balance_sheet;
    const is = data.income_statement;
    
    // 자산 구성 차트 (도넛)
    const assetData = extractChartData(bs, ['유동자산', '비유동자산']);
    if (assetData) {
        charts.asset = new Chart(document.getElementById('assetChart'), {
            type: 'doughnut',
            data: {
                labels: assetData.labels,
                datasets: [{
                    data: assetData.values,
                    backgroundColor: ['#667eea', '#764ba2']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                const billions = (context.raw / 1000000000000).toFixed(1);
                                return context.label + ': ' + billions + '조원';
                            }
                        }
                    },
                    datalabels: {
                        color: '#fff',
                        font: {
                            weight: 'bold',
                            size: 14
                        },
                        formatter: (value) => {
                            const billions = (value / 1000000000000).toFixed(1);
                            return billions + '조';
                        }
                    }
                }
            }
        });
    }
    
    // 부채 및 자본 차트 (도넛)
    const liabilityData = extractChartData(bs, ['부채총계', '자본총계']);
    if (liabilityData) {
        charts.liability = new Chart(document.getElementById('liabilityChart'), {
            type: 'doughnut',
            data: {
                labels: liabilityData.labels,
                datasets: [{
                    data: liabilityData.values,
                    backgroundColor: ['#f39c12', '#27ae60']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                const billions = (context.raw / 1000000000000).toFixed(1);
                                return context.label + ': ' + billions + '조원';
                            }
                        }
                    },
                    datalabels: {
                        color: '#fff',
                        font: {
                            weight: 'bold',
                            size: 14
                        },
                        formatter: (value) => {
                            const billions = (value / 1000000000000).toFixed(1);
                            return billions + '조';
                        }
                    }
                }
            }
        });
    }
    
    // 매출액 및 영업이익 차트 (막대)
    const revenueData = extractYearlyData(is, ['매출액', '영업이익']);
    if (revenueData) {
        charts.revenue = new Chart(document.getElementById('revenueChart'), {
            type: 'bar',
            data: {
                labels: revenueData.periods,
                datasets: [
                    {
                        label: '매출액',
                        data: revenueData.data['매출액'] || [],
                        backgroundColor: '#667eea'
                    },
                    {
                        label: '영업이익',
                        data: revenueData.data['영업이익'] || [],
                        backgroundColor: '#28a745'
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'top' },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                const billions = (context.raw / 1000000000000).toFixed(1);
                                return context.dataset.label + ': ' + billions + '조원';
                            }
                        }
                    },
                    datalabels: {
                        color: '#fff',
                        font: {
                            weight: 'bold',
                            size: 12
                        },
                        formatter: (value) => {
                            const billions = (value / 1000000000000).toFixed(1);
                            return billions + '조';
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: (value) => {
                                return (value / 1000000000000).toFixed(0) + '조';
                            }
                        }
                    }
                }
            }
        });
    }
    
    // 당기순이익 추이 (선)
    const profitData = extractYearlyData(is, ['당기순이익(손실)']);
    if (profitData) {
        charts.profit = new Chart(document.getElementById('profitChart'), {
            type: 'line',
            data: {
                labels: profitData.periods,
                datasets: [{
                    label: '당기순이익',
                    data: profitData.data['당기순이익(손실)'] || [],
                    borderColor: '#764ba2',
                    backgroundColor: 'rgba(118, 75, 162, 0.1)',
                    tension: 0.4,
                    fill: true,
                    pointRadius: 5,
                    pointHoverRadius: 7
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'top' },
                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                const billions = (context.raw / 1000000000000).toFixed(1);
                                return context.dataset.label + ': ' + billions + '조원';
                            }
                        }
                    },
                    datalabels: {
                        color: '#764ba2',
                        font: {
                            weight: 'bold',
                            size: 12
                        },
                        align: 'top',
                        formatter: (value) => {
                            const billions = (value / 1000000000000).toFixed(1);
                            return billions + '조';
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: (value) => {
                                return (value / 1000000000000).toFixed(0) + '조';
                            }
                        }
                    }
                }
            }
        });
    }
}

// 차트 데이터 추출 (도넛/파이용)
function extractChartData(items, accountNames) {
    const labels = [];
    const values = [];
    
    accountNames.forEach(name => {
        const item = items.find(i => i.account_nm === name);
        if (item && item.thstrm_amount) {
            labels.push(name);
            values.push(item.thstrm_amount);
        }
    });
    
    return values.length > 0 ? { labels, values } : null;
}

// 연도별 데이터 추출 (선/막대용)
function extractYearlyData(items, accountNames) {
    const data = {};
    const periods = [];
    
    accountNames.forEach(name => {
        const item = items.find(i => i.account_nm === name);
        if (item) {
            if (!data[name]) data[name] = [];
            
            // 전전기, 전기, 당기 순서로
            if (item.bfefrmtrm_amount) {
                data[name].push(item.bfefrmtrm_amount);
                if (periods.length === 0) periods.push(item.bfefrmtrm_nm);
            }
            if (item.frmtrm_amount) {
                data[name].push(item.frmtrm_amount);
                if (periods.length === 1) periods.push(item.frmtrm_nm);
            }
            if (item.thstrm_amount) {
                data[name].push(item.thstrm_amount);
                if (periods.length === 2) periods.push(item.thstrm_nm);
            }
        }
    });
    
    return Object.keys(data).length > 0 ? { periods, data } : null;
}

// 탭 전환
function switchTab(tabName) {
    // 버튼 활성화
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    
    // 컨텐츠 표시
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(tabName + 'Tab').classList.add('active');
}

// 숫자 포맷팅 (원본)
function formatNumber(num) {
    if (num === 0 || num === null || num === undefined) return '-';
    return new Intl.NumberFormat('ko-KR').format(num);
}

// 숫자 포맷팅 (천원 단위)
function formatNumberInThousands(num) {
    if (num === 0 || num === null || num === undefined) return '-';
    const thousands = Math.round(num / 1000);
    return new Intl.NumberFormat('ko-KR').format(thousands);
}

// 숫자 포맷팅 (억원 단위)
function formatNumberInBillions(num) {
    if (num === 0 || num === null || num === undefined) return '-';
    const billions = Math.round(num / 100000000);  // 1억 = 100,000,000
    return new Intl.NumberFormat('ko-KR').format(billions);
}

// fs_div 변경 시 재표시
document.getElementById('fsTypeSelect').addEventListener('change', () => {
    if (financialData) {
        displayFinancialData();
    }
});

// AI 분석 버튼
document.getElementById('aiAnalyzeBtn').addEventListener('click', analyzeWithAI);

// AI 결과 닫기 버튼
document.getElementById('closeAiResult').addEventListener('click', () => {
    document.getElementById('aiResult').classList.add('hidden');
});

// AI 분석 요청
async function analyzeWithAI() {
    if (!selectedCompany || !financialData) {
        alert('먼저 회사를 선택하고 재무제표를 불러와주세요.');
        return;
    }
    
    const aiBtn = document.getElementById('aiAnalyzeBtn');
    const aiResult = document.getElementById('aiResult');
    const aiContent = document.getElementById('aiContent');
    const fsType = document.getElementById('fsTypeSelect').value;
    
    // 로딩 표시
    aiBtn.disabled = true;
    aiBtn.textContent = '🤖 분석 중...';
    aiResult.classList.remove('hidden');
    aiContent.innerHTML = `
        <div class="ai-loading">
            <div class="spinner"></div>
            <span>AI가 재무제표를 분석하고 있습니다...</span>
        </div>
    `;
    
    try {
        const response = await fetch('/api/ai/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                company_name: selectedCompany.corp_name,
                financial_data: financialData,
                fs_type: fsType
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // 마크다운 스타일로 렌더링
            aiContent.innerHTML = formatAIResponse(data.analysis);
        } else {
            aiContent.innerHTML = `
                <div style="color: #dc3545; padding: 20px;">
                    ⚠️ 분석 중 오류가 발생했습니다.<br>
                    ${data.error || '다시 시도해주세요.'}
                </div>
            `;
        }
    } catch (error) {
        console.error('AI 분석 오류:', error);
        aiContent.innerHTML = `
            <div style="color: #dc3545; padding: 20px;">
                ⚠️ AI 분석 요청 중 오류가 발생했습니다.<br>
                OpenAI API 키를 확인해주세요.
            </div>
        `;
    } finally {
        aiBtn.disabled = false;
        aiBtn.textContent = '🤖 AI 재무 분석';
    }
}

// AI 응답 포맷팅
function formatAIResponse(text) {
    // 줄바꿈 유지
    let formatted = text
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/### (.*?)(<br>|<\/p>)/g, '<h4 style="margin: 15px 0 10px; color: #667eea;">$1</h4>')
        .replace(/## (.*?)(<br>|<\/p>)/g, '<h3 style="margin: 20px 0 10px; color: #333;">$1</h3>')
        .replace(/# (.*?)(<br>|<\/p>)/g, '<h2 style="margin: 20px 0 15px; color: #333;">$1</h2>');
    
    return `<p>${formatted}</p>`;
}

