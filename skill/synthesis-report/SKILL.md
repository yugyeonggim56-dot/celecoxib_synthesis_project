---
name: synthesis-report
description: 물질 이름과 SMILES가 주어지면 합성 경로·반응 조건·수율 예측 모델을 실행하고, 그 결과만 근거로 구조 이미지가 들어간 합성 보고서(한국어, 20쪽 이하)를 작성한다. 약물의 합성 경로 예측, 조건·수율 모델 결과 정리, 합성 보고서 작성이 필요할 때 사용한다.
---

# 입력

사용자가 주는 물질 정보:

| 항목 | 필수 | 예 |
|---|---|---|
| 물질 이름 | 필수 | 프로프라놀롤 (propranolol) |
| SMILES | 필수 | `CC(C)NCC(O)COc1cccc2ccccc12` |
| 선택 이유 메모 | 선택 | 있으면 보고서 1절에 쓴다 |

메모는 `selection_reason` 키에 문자열로 기록한다.

SMILES를 RDKit로 읽지 못하거나 이름과 구조가 맞지 않으면 작업을 멈추고 사용자에게 알린다.

# 작업 폴더

```
results/<영문 소문자 이름>/
  input.json            입력 (name, name_ko, smiles)
  raw/                  모델 원본 출력. 만든 뒤에는 고치지 않는다
  names.json            화합물·반응 유형 이름. 검증된 이름만 넣는다
  step_notes.md         단계별 반응 설명. 코드로 검증한 내용만 쓴다
  summary.json, tables/ scripts/collect_results.py 가 만든다
report/
  <이름>/
    report.md, report.docx, report.pdf, figures/
```

`raw/`에 둘 파일과 이름은 이 저장소의 `results/propranolol/raw/`를 따른다.

# 절차

단계마다 결과를 파일로 저장한다. 어느 단계든 실패하면 아래 "실패했을 때"를 따른다.

1. **입력 점검** 위 입력 규칙을 확인하고 `input.json`을 만든다.
2. **경로 예측** `python skill/synthesis-report/scripts/run_aizynth.py --input results/<이름>/input.json --config <config.yml> --out results/<이름>/raw`로 AiZynthFinder를 실행한다. 기본 설정(USPTO 정책, ZINC 재고)의 결과는 `aizynth_plain_summary.json`에, 제한 실행과 경로 트리는 `aizynth_summary.json`, `aizynth_route.json`에 저장된다. 목표 분자가 재고에 있는지 `target_in_original_stock`으로 기록한다. 재고를 보충했으면 `aizynth_catalog_stock.json`에 출처와 조회일을 적는다. 채택한 경로의 단계를 정방향 순서로 `route_reactions.json`에 적고, 반응 분류 라벨을 그대로 화학 유형으로 간주하지 않는다.
3. **단계 설명** 채택한 단계마다 결합 변화와 반응 유형을 `step_notes.md`에 쓴다. 구조 파싱, 원자 보존, 템플릿 재현을 코드로 확인한 내용만 쓰고, 확인하지 못한 부분은 "미확인"으로 둔다.
4. **반응 조건** 단계마다 ASKCOS와 Parrot을 실행하고 원본을 `askcos_raw.json`, `parrot_raw.csv`로 저장한다.
5. **수율** 단계마다 실행 가능한 Yield-BERT와 DRFP 회귀를 실행한다. DRFP 기준 명령은 `python skill/synthesis-report/scripts/run_drfp.py --route results/<이름>/raw/route_reactions.json --dataset <drfp 저장소>/data/az/az-2048-3-true.pkl.gz --raw results/<이름>/raw`이다. 아래 "수율 적용 판정"을 함께 기록한다. 평가 성능은 `drfp_heldout_metrics.json`에 둔다.
6. **버전 기록** 모델마다 저장소, 버전 또는 커밋, 체크포인트, 실행 여부를 `model_versions.json`에 쓴다.
7. **취합** `python skill/synthesis-report/scripts/collect_results.py --dir results/<이름>`. `names_missing`에 나온 화합물은 `names.json`에 이름을 추가한다. 이름을 새로 지어내지 않는다.
8. **그림** `python skill/synthesis-report/scripts/make_figures.py --dir results/<이름> --out report/<이름>/figures` (RDKit, Pillow, matplotlib 필요). 조건 후보나 Yield-BERT 대조 결과가 없으면 해당 그림은 만들지 않는다.
9. **보고서 작성** Solar Pro4가 이 SKILL을 읽고 아래 "보고서 구성"과 "문체와 근거"를 따라 `report/<이름>/report.md`를 쓴다. 조건 모델이 실패하면 문헌 조건은 출처를 표시한 별도 비교 자료로만 제시하고 모델 결과인 것처럼 쓰지 않는다. 생성 설정은 아래 "보고서 생성 모델 설정"을 따른다.
10. **구조 정규화** `python skill/synthesis-report/scripts/finalize_report_structure.py --report report/<이름>/report.md --title "<물질명> 합성 경로·조건·수율 분석"`을 실행한다. 이 스크립트는 제목 H1과 `## 요약`만 보장하며 본문 문장을 바꾸지 않는다.\n11. **점검과 변환** `python skill/synthesis-report/scripts/check_numbers.py --report report/<이름>/report.md --dir results/<이름>`에서 근거를 찾지 못한 수치가 없어야 한다. 그 뒤 `python skill/synthesis-report/scripts/md_to_docx.py report/<이름>/report.md report/<이름>/report.docx`로 DOCX를 만든다. PDF는 Word 또는 LibreOffice의 PDF 내보내기로 만들고 쪽수를 확인한다.

한 모델 실행이 실패해도 그 모델의 오류를 `results/<이름>/failures.md`와 `raw/` 상태 파일에 남긴 뒤 독립된 후속 작업을 계속한다. 실패한 출력을 대신 만들어 넣지 않는다. `collect_results.py`는 빠진 모델 파일과 `not_run` 상태를 허용하며, 결과가 없는 조건·수율 표에는 "실행하지 않음" 또는 "예측하지 못함"을 쓴다.

# 보고서 생성 모델 설정

보고서 재현 시 모델명, API 스냅샷(알 수 있으면), reasoning effort, context window, 자동 압축 임계값, 출력 토큰 한도를 `results/<이름>/report_generation.json`에 기록하고 보고서 7절에도 모델명·effort·context window를 쓴다. 컨텍스트 창은 모델이 지원하는 입력 최대치이고, 자동 압축 임계값은 Codex가 대화 기록을 줄이기 시작하는 기준이므로 서로 다른 설정이다.

| 모델 | 공식 context window | reasoning effort | 최종 보고서 작성 역할 |
|---|---:|---|---|
| Solar Pro 4 | 512,000 tokens | `max` | 필수 작성자 |
| Solar Mini 4.5 | 512,000 tokens | 비교 실험에 쓴 값을 기록한다. 기본값은 reasoning off이므로 생략하지 않는다. | 선택 비교용이며 Pro 4 대체 작성자로 쓰지 않는다. |

Codex의 Solar Pro 4 프로필은 `model_context_window = 512000`, `model_auto_compact_token_limit = 450000`, `model_reasoning_effort = "max"`로 맞춘다. 450,000은 자동 압축 여유를 둔 프로젝트 설정값이며 모델의 공식 한도가 아니다. Mini 4.5 프로필이나 직접 API를 쓴 비교 실행에서는 지원 모델 ID와 `reasoning.effort`를 실행 기록에 남긴다. 보고서 생성 요청의 `max_output_tokens`는 최소 32,768로 두어 추론과 최종 보고서가 같은 출력 한도를 두고 잘리지 않게 한다. 실행 결과의 `status`가 `incomplete`이면 완료된 보고서로 취급하지 않고 충분한 출력 한도로 다시 생성한다. Responses API에서는 최종 본문(`output_text` 또는 message content)만 보고서 작성에 사용한다. 별도 reasoning 항목은 출력·로그·원본 결과 파일에 복사하지 않는다. reasoning 토큰 수 같은 집계 메타데이터만 기록할 수 있다.

테스트에서 Solar Pro 4와 Mini 4.5의 `medium`·`max` 설정을 같은 짧은 결론 작성 프롬프트로 각각 한 번 실행했다. 네 요청 모두 16,384 출력 토큰 한도에서 완료됐다. Pro 4의 두 답변은 사실과 문장 수가 비슷했고 `max` 답변이 더 간결했지만, 단회 비교로 일반적인 정확도나 품질 우위를 단정할 수 없다. 재현 가능한 상세 보고서의 기본값은 사용자 선호와 다단계 종합 작업을 고려해 `max`로 정한다. 출력에 작업 중 추론 또는 자기검토 문장이 포함되면 원문을 보고서나 저장소에 복사하지 않고, 검증된 결론만 남긴다. 테스트 원문은 보관하지 않으며 요약 메타데이터만 `results/celecoxib/extra/solar_reasoning_tests.json`에 둔다.
# 사용하는 모델

| 역할 | 모델 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로 | SynthEx | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | ASKCOS context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 산출율(수율) | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율(수율) | DRFP | https://github.com/reymond-group/drfp |

보고서 7절의 표에는 여섯 모델을 모두 쓰고, 실행하지 않은 모델은 "실행하지 않음"과 이유를 적는다.

# 모델별 입력·실행·출력·해석 주의

## AiZynthFinder

- **입력** 목표 SMILES와 설정 파일(`config.yml`: 확장 정책 `uspto` 템플릿 모델, 재고 `zinc`)
- **실행** 수업에서 확인한 Python API 호출 순서: `AiZynthFinder(configfile=...)` → `expansion_policy.select("uspto")` → `stock.select("zinc")` → `target_smiles = ...` → `tree_search()` → `build_routes()` → `extract_statistics()`, `routes.dicts`
- **출력** 탐색 통계(`aizynth_summary.json`), 채택 경로 트리(`aizynth_route.json`)
- **해석 주의** 경로 점수와 정책 확률은 수율이 아니다. 템플릿 분류 라벨은 실제 반응과 다를 수 있다(예: 말단 에폭사이드의 아민 개환이 "Reductive amination"으로 분류됨). 재고에 있다는 기록은 구매 가능을 뜻하지 않는다. 최상위 경로가 1단계이거나 재고에서 완성되는 다단계 경로가 없으면 그 사실을 한계로 쓰고, 탐색 설정을 바꿨다면 바꾼 내용을 쓴다.

## SynthEx

- **입력** ReactionJSON, RouteJSON. 새 목표 물질에는 LLM 호출(예: Gemini)이 필요해 키와 비용이 든다.
- **실행** 오프라인 데모는 키 없이 실행되지만 LLM 응답이 시뮬레이션이다.
- **해석 주의** 자동 실행이 끝까지 완료되지 않을 수 있다(수업 준비 때 아스피린은 경로 생성 단계에서 실패했다). 실행했다면 완료한 단계와 실패한 지점을 쓰고, 실행하지 않았다면 사용하지 않았다고 쓴다.

## ASKCOS context_recommender

- **입력** JSON `{"smiles": "<반응 SMILES>", "reagents": [], "n_conditions": 3}`
- **실행** 서비스(CPU Docker 이미지)를 띄우고 `POST http://localhost:<포트>/api/v2/condition/FP`. 수업 준비 때 포트는 9901이었다.
- **출력** 후보 목록. 후보마다 `agents`(성분), `temperature`(K), `score`
- **해석 주의** 온도는 켈빈이다(°C = K − 273.15). `amt`는 단위가 정의되지 않아 쓰지 않는다. 반응물만 `role`이 `REACTANT`이고 추가된 성분에는 역할이 없다. `score`는 시약 점수의 곱이며 수율이 아니다. 같은 후보 안의 성분끼리 반응하는지 확인한다(수소화물과 물 등).

## Parrot

- **입력** 반응 SMILES를 한 줄씩 적은 텍스트 파일
- **실행** `python inference.py --config_path configs/config_inference_use_uspto.yaml --input_path <입력.txt> --output_path <출력.csv> --num_workers 1 --inference_batch_size 1 --gpu -1`
- **출력** CSV(`rxn_smiles, top-k, catalyst1, solvent1, solvent2, reagent1, reagent2, scores`)
- **해석 주의** 공개 USPTO 설정은 온도를 예측하지 않는다. 빈 칸은 빈 슬롯이다. 성분은 칸 이름 그대로 역할(용매, 시약, 촉매)로 쓴다. `scores`는 빔 서치 순위 점수이며 수율이나 확률이 아니다. ASKCOS와 표기가 다를 수 있다(수산화나트륨: `O[Na]`, `[Na+].[OH-]`). 같은 화합물인지 이름으로 맞춰 비교한다.

## Yield-BERT (rxn_yields)

- **입력** 성분을 모두 넣은 반응 SMILES(반응물, 촉매, 리간드, 염기, 첨가제 >> 생성물)
- **실행** 저장소의 `trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`을 불러 CPU로 추론하고 학습 평균·표준편차로 역변환한다. 전처리와 역변환은 저장소의 평가 노트북을 따른다.
- **출력** 반응마다 예측 수율(%) 한 개(`raw_model_output_percent`)
- **해석 주의** Buchwald–Hartwig 커플링으로 학습했다. 학습 범위 밖 반응에도 숫자는 나온다. 범위 안 대조 입력으로 오차를 함께 보고한다.

## DRFP + 회귀 모델

- **입력** 반응 SMILES(반응물, 용매, 염기 >> 생성물)
- **실행** `DrfpEncoder.encode(...)`로 2048비트 지문(반경 3, rings, 수소 포함)을 만들고, 저장소의 AstraZeneca ELN 자료(학습·검증 577건)로 랜덤 포레스트(1000그루)를 학습한다. 시험 225건으로 성능을 잰다.
- **출력** 예측 수율(%), 나무 간 표준편차, 시험 MAE와 R²
- **해석 주의** DRFP 자체는 지문이며 수율은 회귀 모델이 낸다. 입력 구성이 학습 입력과 다르면 숫자를 수율로 쓰지 않는다.

# 수율 적용 판정

단계마다 두 모델에 대해 다음 둘을 확인하고 `applicable_as_yield_prediction`과 이유를 기록한다.

1. 반응 유형이 모델의 학습 범위 안에 있는가
2. 입력 구성(조건 성분 포함 여부)이 학습 입력과 같은가

둘 다 "예"일 때만 그 값을 수율로 보고한다. 하나라도 "아니오"이면 원시 수치는 표에 진단값으로만 두고 보고 수율은 "예측하지 못함"으로 쓴다. 단계 수율을 곱한 전체 수율이나 수율에 따른 경로 순위를 만들지 않는다.

# 보고서 구성

필수 내용은 선택한 물질과 이유, 경로·조건·수율 결과, 모델의 성능과 한계(예측이 실패한 경우)다. 20쪽 이하로 쓰고, 표와 그림을 먼저 두고 문장은 해석만 쓴다. 보고서 본문을 생성한 뒤 제목과 요약 제목만 `finalize_report_structure.py`로 정규화하고, 본문 문체·사실은 모델이 작성한다.

| 절 | 내용 | 표·그림 |
|---|---|---|
| 요약 | 경로, 조건, 수율 결과 한 줄씩 | |
| 1. 선택한 물질과 이유 | 구조나 results의 사실에 근거한 이유 | |
| 2. 합성 경로 | 단계별 반응과 반응 유형, 채택 기준, 재고 기록 | 그림 1 정방향 경로 구조, 표 1 단계 정리 |
| 3. 합성 조건 | 단계마다 두 모델의 상위 3개 후보와 검토 | 표 2~3, 그림 2 성분 구조 |
| 4. 산출율(수율) | 두 모델의 원시 출력, 적용 판정, 보고 수율 | 표 4 |
| 5. 합성 실험에 대한 결론 | 모델 결과를 취합한 단계별 조건과 수율 | 표 5 |
| 6. 모델의 성능과 한계 | 예측이 실패하거나 쓸 수 없던 경우, 평가 성능 | 표 6, 그림 3 (Yield-BERT 학습 범위 안 대조가 없으면 DRFP 시험 MAE와 평균 기준을 그림으로 비교) |
| 7. 사용한 모델과 설정 | 여섯 모델의 저장소, 버전, 설정, 실행 여부 | 표 7 |

`results/<이름>/harness_comparison/` 또는 `results/<이름>/extra/`에 결과가 존재하거나 과제에서 요구한 추가 분석은 보고서에 반드시 포함한다. 추가 분석 절은 다음 순서로 쓴다: 8. 하네스별 보고서 결과 비교(하네스 비교 자료가 있을 때), 9. MOPAC, 10. EPI Suite, 11. Discovery Studio Visualizer와 반응물 접근성. 해당 분석 자료가 없으면 절을 만들지 않고 실행하지 않았다고 완료 점검에 쓴다.

하네스 비교 절은 비교한 하네스 이름, 같은 모델/프롬프트 입력 여부, 결과물 차이와 공통 한계, 각 하네스의 원본 출력 근거를 표로 정리한다. MOPAC 분석은 추가 지침을 따른다. EPI Suite는 MPBPVP의 녹는점·끓는점·증기압을 추정값으로 기록하고, 모델 간 편차와 분해 여부를 알 수 없는 한계를 구분한다. Discovery Studio Visualizer 구조 파일이 있으면 각 구조 그림을 삽입하고 파일과 관찰 범위를 기록한다. SASA 자료가 있으면 정량값을 별도로 제시한다. 반응 복합체나 도킹을 수행하지 않았으면 반응물 접근성의 정량 결론으로 확대하지 않는다. 추가 분석의 수치는 `results/<이름>/extra/`에서 가져와 `check_numbers.py`가 확인하게 한다.

절 번호는 정수로만 쓴다. 보고서의 첫 줄은 반드시 Markdown H1 제목(`# ...`)이어야 한다. 주요 절은 `## 1.`, `## 2.` 형식의 H2로 표기한다. 절 안의 하위 제목은 번호를 붙이지 않는다. 하위 제목의 번호가 수치 검사에 잡히지 않도록 이름만 쓴다.
절 번호는 정수로만 쓴다. 절 안의 하위 제목에는 `8.1` 같은 소수점 번호를 붙이지 않는다. 수치 점검기가 이를 계산값으로 잘못 읽을 수 있으므로 하위 제목은 이름만 쓴다.

### MOPAC 분석 지침

- 결과 파일에 화합물 구조 출처와 사슬, 방법(PM7 등), 기체상/용매상, 수소 추가 여부, 최적화 기준과 최종 gradient norm, 사용한 출력 키워드, 프로그램 버전, 보고한 물성·전하를 기록한다. 원본 입력·출력 파일을 받지 못했다면 `raw_input_available`과 `raw_output_available`을 `false`로 두고, 사용자 제공 요약을 독립적으로 재현했다고 쓰지 않는다.
- 부분 전하는 해당 계산 설정에서 얻은 원자별 전자 분포 지표로 해석한다. 전하만으로 반응 위치, 친전자체·친핵체의 실제 접근성, 산성도 또는 반응 속도를 확정하지 않는다. 설폰아마이드의 N–H는 수소결합 공여 부위이며, 설포닐 산소는 수소결합 받개 부위로 구분한다.
- HOMO–LUMO 간격은 계산한 고립 분자의 궤도 에너지 차이로 보고한다. 이것만으로 반응 장벽, 실험 반응성 또는 전체 분자의 안정성을 단정하지 않는다. 기체상 최적화 구조의 결과를 단백질 결합 구조나 반응 혼합물의 상태로 일반화하지 않는다.
- GNORM 키워드와 계산된 최종 gradient norm은 구분한다. 최종 값은 지정한 종료 기준보다 낮았는지 함께 기록하고, 키워드 충돌 등 실패 후 수정이 있었다면 최종 계산에 사용한 설정만 결과로 쓰고 수정 내역을 기록한다.

# 문체와 근거

- 한국어 평서문(~다)으로 쓴다. 한 문단은 세 문장 이하다.
- `gas phase`는 "기체상", `vapor phase`는 "증기상"으로 구분해 쓴다. 제목은 Markdown H1로 표시한다. 보고서의 첫 번째 비어 있지 않은 줄은 반드시 `# 셀레콕시브 합성 경로·조건·수율 분석`과 같은 H1 제목이어야 하며, 요약 문단을 제목보다 먼저 출력하지 않는다. 제출 전에 어색한 문장·오탈자·단위 표기를 교정한다.
- 모델 수치·반응 SMILES·화합물 이름은 `summary.json`, `tables/`, `names.json`에서 가져온다. 문헌과 비교하는 수치·조건은 `extra/`에 출처와 함께 저장하고 해당 문헌을 인용한다. 값이나 근거가 없으면 "예측하지 못했다"고 쓴다.
- 화학 설명(결합 변화, 반응 유형)은 `step_notes.md`에 있는 내용만 쓴다. 명칭, 원자 번호, 아민 차수를 새로 설명하지 않는다.
- "참고용입니다", "정확하지 않을 수 있습니다" 같은 면책 문구를 쓰지 않는다. 한계는 어떤 값이 어떤 조건에서 맞지 않았는지로 한 번만 쓴다.
- 작업 과정("요청에 따라", "스크립트를 실행하여"), 파일 경로, 파일 이름을 본문에 쓰지 않는다.
- 같은 설명을 반복하지 않는다. 표에 있는 수치를 문장으로 다시 나열하지 않고, 표가 말하지 않는 판단만 쓴다.
- 표에 제시한 수치는 해석 문장에서 다시 반복하지 않는다.
- 한 개념에는 한 이름을 쓴다. 산출율은 처음에 "산출율(수율)"로 쓰고 이후 "수율"로 쓴다.
- 모델 점수(정책 확률, ASKCOS 점수, Parrot 점수)는 수율이 아님을 처음 나올 때 한 번 쓰고, 서로 다른 모델의 점수를 비교하지 않는다.

# 실패했을 때

모델 한 개의 실행이 실패하면 해당 모델만 중단하고, 오류와 원인을 `results/<이름>/failures.md` 및 해당 `raw/` 상태 파일에 쓴다. 다른 모델과 보고서 작성은 계속한다. 대체 값을 만들지 않는다. 모델이 숫자를 냈더라도 적용 판정이 "아니오"이면 그 수치는 진단값으로만 두고 6절에 이유를 쓴다.

# 재현성 평가

재현성은 설정을 적어 두는 것만으로 판정하지 않는다. 제출 전에 새 대화에서 동일한 입력, `results/<이름>/`의 동결된 결과 자료, 이 SKILL, Solar Pro 4의 고정 모델 스냅샷과 `max` 설정으로 보고서를 최소 한 번 독립 재생성한다. 원본을 덮어쓰지 말고 `report/<이름>/reproduction/run_01/report.md`에 저장한다. `report_generation.json`에 입력 파일 목록과 SHA-256, 모델 ID·스냅샷, reasoning effort, context window, 출력 토큰 한도, 생성 시각을 기록한다.

재현본과 기준 보고서는 문장 일치율이 아니라 결론의 사실 일치로 비교한다. 필수 절과 여섯 합성 모델, 경로 단계·출발물질, 조건 후보와 점수, 수율 원시값과 적용 판정, 실패 모델의 상태, 문헌 조건·수율 출처, MOPAC/EPI Suite/Discovery Studio 결과와 한계를 대조한다. 사용자가 하네스 비교를 요구했거나 해당 결과가 제공된 경우에는 각 하네스의 차이와 공통점을 반드시 별도 절에 포함한다. SMILES 파싱·원자 수지·분자식은 `step_notes.md`의 코드 검증 결과를 그대로 반영하며, 같은 문단에서 상충하는 식이나 해석을 쓰지 않는다. 구조 그림 링크가 존재하는지, `check_numbers.py`의 미근거 수치가 0인지, PDF가 20쪽 이하인지도 다시 확인한다. 표현·문장 순서 차이는 허용하지만, 근거 없는 수치·조건 추가, 적용 판정 변경, 필수 내용 누락, 상충하는 결론이 하나라도 있으면 재현 실패로 기록하고 스킬 규칙을 고친 뒤 다시 생성한다.

완료 점검의 수치 검사 결과는 모델이 추정해 보고서 본문에 쓰지 않는다. 재생성본 저장 후 실행기가 `check_numbers.py`를 실제 실행하고, 콘솔 결과를 `results/<이름>/report_generation.json`과 최종 작업 요약에 기록한다. 비교표와 판정은 `report/<이름>/reproduction/comparison.md`에 남긴다. 각 항목은 `일치`, `표현 차이`, `불일치`, `평가 불가` 중 하나로 표시하고 증거 위치를 적는다. `step_notes.md`에 코드로 검증된 분자식·원자 수지 결과는 식과 차이를 대조하고, 수치를 반복 서술할 경우 서로 일치하는지 확인한다. `불일치`가 있으면 재현 통과로 보고하지 않는다. API 응답에서는 최종 본문만 재현본으로 저장하고 별도 reasoning 항목은 저장하지 않는다.
# 완료 점검

최종 답변에 다음을 쓴다.

- 보고서 필수 내용 세 가지(물질 선택 이유, 경로·조건·수율 결과, 모델 성능과 한계)가 각각 몇 절에 있는지
- 실행하지 않은 모델과 이유
- `check_numbers.py` 결과(확인한 수치 수, 근거를 찾지 못한 수치 수)
- 20쪽 이하인지

# 재현과 개선

같은 입력으로 다시 작성해도 채택 경로, 조건 후보, 수율 판정, 결론이 같아야 한다. 문체가 어색하거나 결과가 달라지면 `report.md`를 직접 고치지 않고 이 파일의 규칙(문체와 근거, 보고서 구성, 판정 규칙)을 고쳐서 다시 생성한다.










