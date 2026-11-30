# Roles

1단계(라이브러리 저장소)의 역할 분담입니다. 완벽히 나눈 역할이 아니라 각자 주로 책임지는 범위입니다.

## 운영 방식
- 유경험자 2명(최유민, 천지명)이 설계, 테스트, 문서, 리뷰를 책임집니다.
- 구현 담당 3명(권민우, 조연수, 이상진)은 주로 자기 담당 파일에서 기능을 구현합니다. 코딩 에이전트의 도움을 받아도 됩니다.
- 주 담당은 책임 범위일 뿐, 누구나 어떤 파일이든 PR을 올릴 수 있습니다. 다른 사람의 주 담당 파일을 고치면 PR 본문에 적고 담당자에게 알려 충돌을 피합니다.

## 담당
| 이름 | GitHub | 역할 | 주 담당 파일 |
|---|---|---|---|
| 최유민 (PM) | `umin36` | 설계와 문서 | `src/ttak_pul/__init__.py`, 공통 데이터 형식, `README.md`, `docs/`, `mkdocs.yml`, `pyproject.toml` |
| 천지명 | `saramimni` | 테스트와 품질 | `tests/`, 테스트 이미지, `.github/workflows/` |
| 권민우 | `rnjsalsdn2007` | 구현: 입력 검사, 이미지 합성 | `src/ttak_pul/validate.py` (`validate_images`), `src/ttak_pul/stitch.py` (`stitch_images`) |
| 조연수 | `joyeonsu-p` | 구현: 고정 영역 탐지 | `src/ttak_pul/regions.py` (`detect_fixed_regions`) |
| 이상진 | `Sjlee-hash` | 구현: 겹침 탐색과 판단 | `src/ttak_pul/overlap.py` (`find_overlap_candidates`, `assess_overlap`) |

### 최유민: 설계와 문서
- 함수별 이슈 작성과 배정 (요구사항, 입력과 출력, 완료 조건)
- 함수 시그니처, docstring, 공통 데이터 형식을 담은 뼈대 PR
- README, MkDocs, API 페이지를 구현과 맞게 관리
- 공개 API 통합과 TestPyPI 배포

### 천지명: 테스트와 품질
- 테스트 데이터 수집: 정답이 있는 합성 조각, 실제 강의 공지 캡처
- 구현 전에 함수별 테스트 작성
- PR마다 pytest를 실행하는 CI 구성
- 구현 PR을 직접 실행하고 결과 기록

## 기능 하나의 진행 순서
1. 최유민: 이슈와 함수 뼈대 PR
2. 천지명: 해당 함수의 테스트 PR
3. 구현 담당: 테스트를 통과시키는 구현 PR (100줄 상한에 맞춰 나눠서 올리기)
4. 최유민, 천지명: 주로 리뷰와 승인 (다른 팀원도 자율 참여)
5. 머지 후 필요한 문서 수정과 전체 테스트 확인 (주로 최유민, 천지명)
