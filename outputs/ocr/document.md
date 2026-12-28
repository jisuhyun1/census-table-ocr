# Table 1. 미국과 속령의 면적·인구 (1910)

- 출처: 미국 인구조사국 1910 인구조사 보고서(1913년 발행), PDF 2쪽 · 인쇄 22쪽
- 원문: https://www2.census.gov/library/publications/decennial/1910/volume-1/volume-1-p3.pdf
- 출처와 쪽수는 이미지를 제공한 교안의 표기를 옮긴 것이며, 원문 PDF를 열어 확인하지는 않았습니다.

## 표

| Area | Gross area (land and water) in square miles | Population: 1910 | 비고 |
|---|---:|---:|---|
| **United States, with outlying possessions** | 3,743,306 | 101,115,487 |  |
| United States, exclusive of outlying possessions | 3,026,789 | 91,972,266 |  |
| Outlying possessions | 716,517 | 9,143,221 |  |
| &emsp;&emsp;Alaska | 590,884 | 64,356 |  |
| &emsp;&emsp;Hawaii | 6,449 | 191,909 |  |
| &emsp;&emsp;Porto Rico | 3,435 | 1,118,012 |  |
| &emsp;&emsp;Military and naval service abroad |  | 55,608 | 확인 필요 |
| &emsp;&emsp;Philippine Islands | 115,026 | 7,635,426<sup>1</sup> |  |
| &emsp;&emsp;Panama Canal Zone | 436 | 62,810<sup>2</sup> | 확인 필요 |
| &emsp;&emsp;Guam (population estimated) | 210 | 9,000 |  |
| &emsp;&emsp;Samoa (population estimated) | 77 | 6,100 |  |

<sup>1</sup> Population in 1903.  
<sup>2</sup> Population in 1912. (확인 필요)

## 원본과 대조

번호는 `text_boxes.csv`의 id입니다. 파랑은 그대로 쓴 값, 빨강은 고친 값, 주황은 확인 필요입니다.

![번호를 붙인 원본](review_overlay.png)

### 확인 필요

| 위치 | 상자 번호 | 현재 값 | 확인할 내용 | 확인 결과 | 확인자·날짜 |
|---|---|---|---|---|---|
| 각주 2 (Panama Canal Zone 인구의 기준 연도) | 40 | 1912 | 둘째 숫자의 인쇄가 뭉개져 0처럼도 보임. 문맥상 1912로 적었으므로 원문 PDF에서 확대해 확인 |  |  |
| Military and naval service abroad / Gross area | ? | (빈칸) | 원본에 숫자 대신 점선만 있어 빈칸으로 둠. '해당 없음'이라는 뜻인지 원문 설명을 확인 |  |  |

### 수정 내역

| 위치 | 상자 번호 | 원시 인식 | 고친 값 | 이유 |
|---|---|---|---|---|
| 표 제목 | 0 | `Table l` | Table 1 | 숫자 1을 소문자 l로 인식 |
| 인구 열 제목 | 6 | `19010` | 1910 | 0이 하나 더 인식됨 |
| Philippine Islands / Population: 1910 | 29 | `17, 635, 426` | 7,635,426 + 각주 1 | 위첨자 각주 번호 1이 숫자 앞에 붙음 |
| Panama Canal Zone / Population: 1910 | 32 | `262, 810` | 62,810 + 각주 2 | 위첨자 각주 번호 2가 숫자 앞에 붙음 |
| 각주 2 | 40 | `2 Population in 1012.` | 2 Population in 1912. | 9를 0으로 인식. 인쇄가 뭉개져 글자만으로는 확정하기 어려움 |

이 밖에 숫자 안의 공백과 잘못 찍힌 마침표(예: `1.15, 026` → 115,026, `1, 118, 01.2` → 1,118,012), 지역명 뒤의 점선은 규칙으로 지웠습니다. 원시 인식값은 `text_boxes.csv`에 그대로 있습니다.

### 합계 검산

| 검산 | 계산 | 표의 값 | 결과 |
|---|---:|---:|---|
| Gross area: 하위 8개 지역 합 = Outlying possessions | 716,517 | 716,517 | 일치 |
| Gross area: 본토 + 속령 = 전체 | 3,743,306 | 3,743,306 | 일치 |
| Population: 1910: 하위 8개 지역 합 = Outlying possessions | 9,143,221 | 9,143,221 | 일치 |
| Population: 1910: 본토 + 속령 = 전체 | 101,115,487 | 101,115,487 | 일치 |

### 검토자 추가 기록

| 날짜 | 위치(행 / 열) | 이전 값 | 고친 값 | 근거 | 검토자 |
|---|---|---|---|---|---|
|  |  |  |  |  |  |
