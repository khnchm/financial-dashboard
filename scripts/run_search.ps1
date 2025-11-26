# UTF-8 인코딩 설정
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

# 인자 받기
if ($args.Count -eq 0) {
    Write-Host "사용법: .\scripts\run_search.ps1 <검색어>"
    Write-Host "예제: .\scripts\run_search.ps1 삼성"
    exit 1
}

$keyword = $args -join " "

# Python 스크립트 실행
python scripts/search_company.py $keyword

