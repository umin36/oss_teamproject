# API

대부분은 `merge_screenshots()` 하나로 충분합니다. 나머지 함수는 처리 과정의 각 단계를 따로 쓰고 싶을 때 사용합니다.

## 전체 흐름

::: ttak_pul.pipeline

## 1. 입력 검사

::: ttak_pul.validate

## 2. 고정 영역 탐지

::: ttak_pul.regions

## 3~4. 겹침 탐색과 판단

::: ttak_pul.overlap

## 5. 이미지 합성

::: ttak_pul.stitch
