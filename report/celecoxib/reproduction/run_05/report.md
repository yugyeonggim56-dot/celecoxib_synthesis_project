# 셀레콕시브 합성 경로·조건·수율 분석

## 요약

셀트리온의 관절염 치료제 셀레콕시브(celecoxib) 합성 경로를 AiZynthFinder, ASKCOS, Parrot, Yield-BERT, DRFP, SynthEx의 여섯 모델로 예측하고 평가한 결과 보고서다. 핵심 1,3-디카보닐 축합 고리화 반응은 문헌에 확립되어 있어 위치선택성과 조건 최적화를 모델 출력과 대조하기에 적합하다. 경로 예측은 1단계 금속/촉매 없는 피라졸 형성으로 수렴했고, 조건 후보에서는 에탄올이 두 모델에서 공통으로 나타났다. 수율 예측 모델 두 개는 모두 적용 범위 밖으로 판정되어 보고 가능한 수율은 얻지 못했다. MOPAC PM7 기체상 최적화와 EPI Suite 추정 물성, Discovery Studio 구조 확인은 보조 정보로 정리했다.

## 1. 선택한 물질과 이유

셀레콕시브는 COX-2 선택적 비스테로이드성 소염제다. 목표 SMILES는 `Cc1ccc(cc1)c2cc(nn2c3ccc(cc3)S(=O)(=O)N)C(F)(F)F`이며, sulfonamide와 1,5-이치환 피라졸 골격, trifluoromethyl 치환기를 함께 갖는다. 선택 이유는 다음과 같다.

- 핵심 유기합성 반응이 명확하게 규명되어 있고 검증된 합성 경로와 문헌을 대조하기 쉽다.
- 위치선택성과 반응 조건 최적화를 분석하기에 적합하며, 분자 복잡도와 작용기 다양성도 적절하다.

selection_reason은 `input.json`의 값을 그대로 사용했으며 추가 해석은 넣지 않았다.

## 2. 합성 경로

### 2.1 AiZynthFinder 탐색 결과

AiZynthFinder 4.4.1로 USPTO 템플릿 정책과 ZINC 재고를 사용해 탐색했다. 기본 실행은 100 iterations, 120 s 제한이며, 보조 실행은 300 iterations, 60 s 제한이다. 두 실행 모두 목표가 해결되었고, 최상위 경로는 1단계였다. 재고에서 완성되는 다단계 경로는 없었다.

정방향 경로는 1-(4-메틸페닐)-4,4,4-트리플루오로부탄-1,3-디온과 4-하이드라지노벤젠설폰아마이드를 축합 고리화하여 셀레콕시브를 얻는 1단계 반응이다. 반응 SMILES는 다음과 같다.

```
Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1.NNc1ccc(S(N)(=O)=O)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1
```

그림 1에 정방향 경로 구조를 제시했다.

![정방향 경로 구조](../../figures/fig1_route.png)

표 1에 단계 정보를 정리했다.

**표 1. 합성 경로 단계**

| 단계 | 정방향 반응 SMILES | 반응 유형 | 템플릿 라벨 | 정책 확률 |
|---|---|---|---|---|
| C1 | `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1.NNc1ccc(S(N)(=O)=O)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1` | 1,3-디카보닐 화합물과 아릴하이드라진의 축합 고리화에 의한 피라졸 형성 | 0.0 Unrecognized | 0.8285 |

반응 유형은 템플릿 분류 라벨이 아닌 step_notes.md의 화학 검토로 정했다. AiZynthFinder 템플릿 라벨은 `0.0 Unrecognized`였으며, 따라서 모델 분류 라벨을 반응 유형의 근거로 사용하지 않았다. 반응 유형은 1,3-디카보닐 화합물과 아릴하이드라진의 축합 고리화에 의한 피라졸 형성으로 정리했다.

출발물질의 ZINC 재고 표시는 구매 가능을 확인한 것이 아니다. 문헌 경로는 4-메틸아세토페논과 에틸 트리플루오로아세테이트로 1,3-디케톤을 먼저 합성한 뒤 하이드라진 염산염으로 고리화하는 2단계다. AiZynthFinder 결과는 이 선행 제조 단계를 제안하지 않았으며, 재고에 있다는 표시는 실제 구매 가능성을 확인한 것이 아니다.

### 2.2 원자 수지와 분자식

전구체와 생성물의 SMILES를 RDKit로 파싱했다. 계산 분자식은 반응물 합계 `C17H18F3N3O4S`, 생성물 `C17H14F3N3O2S`이며, 차이는 물 2분자에 해당한다. 이 원자 수지 검토는 생성물 예측을 재현하는 반응 템플릿 검증은 아니다.

단계 설명의 검증 범위는 SMILES 파싱과 분자식 차이로 한정했다. 반응 조건, 예측 수율, 실험 재현성은 모델 실행 또는 실험으로 검증하지 않았다. 문헌 경로에서는 하이드라진 염산염을 사용하면 1,5-치환 피라졸 생성이 위치선택적으로 진행되어 원하지 않는 1,3-치환 이성질체의 생성을 제한한다고 보고했다. 이 차이는 염 형태를 조건 변수로 비교할 근거가 된다 [3].

### 2.3 SynthEx 경로 결과

SynthEx 파이프라인은 Gemini 3.5 Flash-Lite로 5단계(strategies, routes, reviewed_routes, analyses, stitched_routes)를 완료하고 체크포인트 검증도 통과했다. 그러나 경로 비평가(Critic)가 생성 결과를 `NOT satisfactory`로 판정했다. 생성된 한 단계는 피라졸 N-아릴 결합을 끊어 미해결·비재고 중간체를 남겼고, 요청된 디케톤 + 아릴하이드라진 고리화와 다르다. 정확한 고리화 전략을 준 재시도는 빈 경로를 반환했다. Gemini 3.7/3.8 Flash는 503 UNAVAILABLE, 별도 Flash-Lite 재시도는 방향족 결합 절단 연산 오류로 경로를 만들지 못했다. SynthEx의 경로 예측 결과는 채택하지 않는다.

채택 기준은 정책 확률, 재고 표시, 반응 유형 검토, 문헌 경로와의 부합을 함께 고려했다. 최종 채택 경로는 AiZynthFinder의 1단계 피라졸 형성이다.

## 3. 합성 조건

### 3.1 ASKCOS context_recommender

ASKCOS v2 FP로 단계 C1의 조건 후보 3개를 얻었다. 서비스 엔드포인트는 `POST /api/v2/condition/FP`이며 CPU Docker 로컬 서비스(포트 9901)에서 실행했다. 온도는 켈빈 단위이며 °C = K − 273.15로 환산했다. `score`는 시약 점수의 곱이며 수율이 아니다. 같은 후보 안의 성분끼리 반응하는지 확인했다.

**표 2. ASKCOS 조건 후보 상위 3개 (단계 C1)**

| 순위 | 용매 | 추가 성분 | 온도 (°C) | score |
|---|---|---|---|---|
| 1 | 에탄올 | 없음 | 26.7 | 0.11682 |
| 2 | 에탄올 | 염소 원자 (모델 출력 SMILES; 염산으로 해석하지 않음) | 20.24 | 0.05906 |
| 3 | 염소 원자 (모델 출력 SMILES; 염산으로 해석하지 않음) | 없음 | 24.66 | 0.03815 |

후보에 등장하는 `Cl`은 원본 모델 SMILES 그대로 보존하며 염산이라고 재해석하지 않는다.

### 3.2 Parrot

Parrot은 USPTO 조건 증강 체크포인트로 단계 C1의 조건 후보 15개를 출력했다. 실행 환경은 Python 3.10 / PyTorch 1.13.1 CPU이며, 순차 정규화로 Windows 워커 호환 문제를 피했다. 공개 USPTO 설정은 온도를 예측하지 않는다. 빈 칸은 빈 슬롯이다.

**표 3. Parrot 조건 후보 상위 3개 (단계 C1)**

| 순위 | 용매 | 시약 | score |
|---|---|---|---|
| 1 | 에탄올 | 염소 원자 (모델 출력 SMILES; 염산으로 해석하지 않음) | -0.9133 |
| 2 | 메탄올 | 염소 원자 (모델 출력 SMILES; 염산으로 해석하지 않음) | -3.2266 |
| 3 | 아세트산 | 없음 | -3.4435 |

`scores`는 빔 서치 순위 점수이며 수율이나 확률이 아니다. Parrot의 성분 표기는 ASKCOS와 다를 수 있으며, 같은 화합물인지 이름으로 맞춰 비교했다. 예를 들어 수산화나트륨은 `O[Na]` 또는 `[Na+].[OH-]`로 표기될 수 있다.

### 3.3 조건 후보 검토

ASKCOS와 Parrot의 상위 후보에서 공통으로 등장하는 성분은 에탄올이다. 표 2와 표 3의 점수 체계는 서로 다르므로 두 모델의 점수를 직접 비교하지 않는다. 모델 조건은 실제 실험 조건이 아니며, 문헌에는 별도의 반응 조건이 보고되어 있다. 문헌 조건과의 비교는 8절 이후에 별도 자료로 제시한다.

그림 2에 조건 후보 성분 구조를 제시했다.

![조건 후보 성분 구조](../../figures/fig2_conditions.png)

## 4. 산출율(수율)

### 4.1 Yield-BERT (rxn_yields)

Yield-BERT는 Buchwald-Hartwig C–N 커플링 체크포인트(`FullCV_01_split_2768/checkpoint-1730-epoch-10`)로 단계 C1의 반응 SMILES를 추론했다. 실행 환경은 Python 3.10 / PyTorch 1.13.1 CPU이며, rxnfp 0.1.0 + SimpleTransformers 0.63.6을 사용했다. 원시 출력은 35.16%였다. 학습 반응 유형은 Buchwald-Hartwig 커플링이며, 이 단계는 피라졸 형성 축합 고리화이므로 적용 범위 밖이다. 따라서 이 값은 진단값으로 두며 수율로 보고하지 않는다.

### 4.2 DRFP + 회귀 모델

DRFP는 2048비트 지문(반경 3, rings 포함, 수소 포함)을 만들고, AstraZeneca ELN 자료(학습·검증 577건)로 랜덤 포레스트(1000그루, random_state 42)를 학습한 모델로 단계 C1을 추론했다. 시험 225건 기준 MAE는 20.84%p, R²는 0.2294, 평균 기준선 MAE는 26.36%p였다. 단계 C1의 원시 출력은 29.73%, 트리 간 표준편차는 32.16%p였다.

DRFP의 입력은 반응물만 포함하고 용매와 염기가 없다. 또한 학습 반응 유형과 다르다. 따라서 DRFP 출력은 진단값으로만 보관하며 수율로 보고하지 않는다.

### 4.3 수율 적용 판정

단계마다 두 모델에 대해 반응 유형의 학습 범위 포함 여부와 입력 구성의 학습 입력 일치 여부를 확인했다. 두 모델 모두 두 조건을 만족하지 못해 `applicable_as_yield_prediction`은 false다. 따라서 보고 수율은 없으며, 원시 수치는 표에 진단값으로만 둔다.

**표 4. 수율 예측 원시값과 적용 판정 (단계 C1)**

| 모델 | 원시 출력 (%) | 트리 표준편차 (%p) | 적용 판정 | 판정 사유 |
|---|---|---|---|---|
| Yield-BERT | 35.16 | 해당 없음 | 예측하지 못함 | Buchwald-Hartwig 커플링 학습; 피라졸 고리화 반응과 반응 유형 불일치 |
| DRFP | 29.73 | 32.16 | 예측하지 못함 | 용매·염기 정보 부재 및 반응 클래스 불일치 |

수율 적용 판정이 false이므로 단계 수율을 곱하거나 수율에 따라 경로 순위를 만들지 않는다. `route_ranking_permitted`는 false다. Yield-BERT 대조 입력(학습 범위 안)도 실행하지 않아 in-domain 대조 오차도 함께 보고하지 않는다.

## 5. 합성 실험에 대한 결론

모델 결과를 취합하면 단계 C1의 조건과 수율은 다음과 같이 정리된다. 수율 모델이 적용 범위 밖이므로 실험 수율에 대한 모델 기반 결론은 제시하지 않는다. 조건 후보는 ASKCOS와 Parrot에서 에탄올이 공통으로 등장하지만, 이 값들은 모델 점수이며 수율과 연결되지 않는다.

**표 5. 단계별 모델 결과 종합 (단계 C1)**

| 항목 | 내용 |
|---|---|
| 채택 단계 | C1: 1,3-디카보닐 + 아릴하이드라진 → 셀레콕시브 (피라졸 형성) |
| ASKCOS 상위 조건 | 에탄올, 26.7 °C, score 0.11682 |
| Parrot 상위 조건 | 에탄올 + Cl 원자, score -0.9133 |
| Yield-BERT 원시 출력 | 35.16% (적용 불가, 진단값) |
| DRFP 원시 출력 | 29.73% (적용 불가, 진단값) |
| 보고 수율 | 예측하지 못함 |

수율에 따른 경로 순위나 전체 수율 추정치는 만들지 않는다. 실제 반응 조건은 문헌에 별도 보고되어 있으며, 문헌 조건과의 비교는 8절 이후에 제시한다.

## 6. 모델의 성능과 한계

### 6.1 AiZynthFinder

정책 확률은 수율이 아니다. USPTO 템플릿 정책의 분류 라벨은 실제 반응 유형과 다를 수 있으며, 이 사례에서는 `0.0 Unrecognized`로 출력되었다. ZINC 재고에 있다는 기록은 실제 구매 가능성을 확인한 것이 아니다. 최상위 경로가 1단계이고 재고에서 완성되는 다단계 경로가 없었으므로, 그 사실을 한계로 기재한다.

### 6.2 ASKCOS와 Parrot

ASKCOS의 온도는 켈빈이다. `score`는 시약 점수의 곱이며 수율이 아니다. Parrot의 공개 USPTO 설정은 온도를 예측하지 않는다. `Cl` 성분은 원본 모델 SMILES를 보존하며 염산으로 재해석하지 않는다. 두 모델의 조건 출력은 실험적으로 재현된 조건이 아니다.

문헌 조건(WO2019064139A1)에서는 첫 단계 50 °C, 둘째 단계 90 °C의 연속 공정 조건이 보고되어 있으며, ASKCOS 예측값은 이보다 현저히 낮다. 이 차이는 모델 조건과 문헌 조건의 차이로 기록하며, 모델이 문헌 조건을 재현했다고 주장하지 않는다.

### 6.3 수율 모델

두 수율 모델 모두 적용 범위 밖이다. Yield-BERT는 Buchwald-Hartwig 커플링으로 학습했으며 이 단계와 반응 유형이 다르다. DRFP는 반응물만 입력된 구성과 학습 반응 유형 불일치로 적용 불가다. 두 모델의 원시 출력은 진단값으로만 두고 수율로 보고하지 않는다. DRFP 시험 MAE 20.84%p, R² 0.2294는 평균 기준선 MAE 26.36%p보다 낮지만, 단계 C1에 대한 유용한 수율 예측 수준으로 해석하지 않는다.

### 6.4 SynthEx

SynthEx는 파이프라인을 완료했으나 경로 비평가가 결과를 거부해 채택할 수 없었다. 다른 Gemini 모델 시도들은 서비스 오류(503, 429) 또는 라우팅 오류로 실패했다. SynthEx의 경로 예측 결과는 보고서에 포함하지 않는다.

그림 3에 모델 성능 지표를 제시했다.

![모델 성능 지표](../../figures/fig3_model_performance.png)

## 7. 사용한 모델과 설정

**표 7. 사용 모델 목록**

| 역할 | 모델 | 저장소 | 버전/체크포인트 | 실행 여부 | 상태 |
|---|---|---|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder | 4.4.1, config uspto/zinc | 실행함 | 정상 |
| 합성 경로 | SynthEx | https://github.com/schwallergroup/synthex/tree/submission | Gemini 3.5 Flash-Lite, 파이프라인 완료 | 실행함 | 경로 부적합, 미채택 |
| 합성 조건 | ASKCOS context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender | v2 FP, POST /api/v2/condition/FP | 실행함 | 정상 |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot | outputs/Parrot_train_in_USPTO_Condition_enhance | 실행함 | 정상 |
| 산출율 | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields | Buchwald-Hartwig checkpoint-1730-epoch-10 | 실행함 | 적용 불가, 진단값만 |
| 산출율 | DRFP | https://github.com/reymond-group/drfp | 0.3.6, RandomForest 1000 trees | 실행함 | 적용 불가, 진단값만 |

SynthEx의 실행 상태는 `pipeline_completed_route_rejected`이며, 경로 비평가가 결과를 `NOT satisfactory`로 판정했기 때문에 경로를 채택하지 않았다. 다른 Gemini 모델 시도는 서비스 오류(503 UNAVAILABLE, 429 RESOURCE_EXHAUSTED) 또는 라우팅 오류로 실패했다.

보고서 생성은 Solar Pro 4를 사용했다. 모델 설정: context window 512,000 tokens, reasoning effort `max`, 자동 압축 임계값은 450,000 tokens(프로젝트 설정값), 출력 토큰 한도는 최소 32,768. Solar Mini 4.5는 비교 실험에만 사용하고 최종 보고서 작성에는 사용하지 않았다. 모델 버전과 실행 설정은 `model_versions.json`과 `report_generation.json`에 기록했다.

## 8. 하네스별 보고서 결과 비교

하네스 비교 자료가 `results/celecoxib/harness_comparison/`에 존재하여 이 절을 포함한다. 비교 대상은 OpenCode, Pi, Feynman 세 하네스이며, 각각 동일한 과제 프롬프트, SKILL.md, 프로젝트 SMILES, EF MOPAC `.mop`/`.out`, `mopac_pm7.json`, 기존 보고서 8절을 근거로 독립 문안을 생성했다. 모델 표시명은 모두 `gpt-5.6-luna`로 동일하게 사용했다. 각 환경에서 1회씩 실행했고 파일 수정 없이 문안만 출력했다.

### 8.1 공통 결과

세 하네스 모두 MOPAC v23.2.6, PM7/EF, GNORM=0.1, 정상 종료, 원시 gradient norm 0.09280, 원자당 gradient norm 0.01467, 형성열 -146.28806 kcal mol⁻¹(-612.06926 kJ mol⁻¹), HOMO -9.799 eV, LUMO -1.356 eV, 간격 8.443 eV, 쌍극자 모멘트 4.867 D, COSMO 면적 355.97 Å², 부피 402.00 Å³, 부분 전하(설폰아마이드 질소 -0.943213 e, 설포닐 산소 -0.913839/-0.912254 e, NH₂ 수소 +0.295172/+0.295626 e, CF₃ 탄소 +0.573037 e, 불소 -0.185215/-0.186162/-0.194521 e), SMILES 유래 3D 구조 사용을 정확히 기술했다. 모두 초기 BFGS 시도의 원시 GNORM 0.50569가 기준을 충족하지 못해 EF 재시작 결과와 구분해야 한다고 밝혔다. 모두 기체상 단일 분자 계산이며 반응 장벽·실험 수율 계산이 아니라고 명시했다.

### 8.2 하네스별 차이

- OpenCode: 간결한 문안과 주의점 목록 형태. 실행 시간 약 22.2초.
- Pi: 약 700자 분량으로 수렴 판정, ESP 미사용, 전이상태 미계산 등을 더 상세히 설명. 실행 시간 약 24.5초.
- Feynman: 최종 EF 수치, GNORM 충족, SMILES 유래 구조와 해석 한계를 정확히 기술했으나 초기 BFGS 실패 수치는 생략. 원문은 `feynman_result.md`에 저장.

수치상 중요한 불일치는 관찰되지 않았다.

### 8.3 하네스별 원본 출력 근거

**표. 하네스별 원본 출력 위치**

| 하네스 | 원본 출력 파일 | 실행 환경 참고 |
|---|---|---|
| OpenCode | `harness_comparison/opencode_result.md` | ChatGPT 계정 연결 |
| Pi | `harness_comparison/pi_result.md` | Codex OAuth |
| Feynman | `harness_comparison/feynman_result.md` | Codex OAuth, https://github.com/Companion-Inc/feynman |

세 환경 모두 한 번씩만 실행했다. 모델 표시명은 같지만 API 호출 경로가 완전히 동일하지는 않으므로, 문체와 강조점 차이만으로 하네스의 일반적 우수성을 주장하지 않는다.

## 9. MOPAC

### 9.1 계산 설정과 실행

MOPAC v23.2.6으로 셀레콕시브 중성 단일 분자를 PM7 기체상 최적화했다. 키워드는 `PM7 EF GNORM=0.1 CHARGE=0 AUX`다. 구조는 3LN1 결정 좌표가 아니라 프로젝트 SMILES를 RDKit으로 3차원화(ETKDGv3, 난수 시드 20261217)하고 MMFF로 완화한 뒤 수소를 명시적으로 추가해 사용했다. 3LN1은 보고서 다른 곳에서 논의하지만 이 MOPAC 입력 좌표 구성에는 사용하지 않았다. 원본 입력 파일(`celecoxib_pm7.mop`)과 출력 파일(`celecoxib_pm7.out`)은 존재한다. `raw_input_available`과 `raw_output_available`은 true다.

### 9.2 수렴과 최종 값

계산은 정상 종료했고 EF 최적화가 수렴했다. 최종 원시 gradient norm은 0.09280으로 GNORM 기준 0.100보다 낮았으며, 원자당 gradient norm은 0.01467로 원시값과 구분된다. 첫 BFGS 시도는 원시 gradient norm 0.50569로 기준을 충족하지 못해 EF로 재시작했고, 최종 물성은 재시작 EF 결과만 사용했다. ESP 키워드는 포함하지 않았다.

### 9.3 계산된 물성과 부분 전하

**표. MOPAC PM7 계산 결과**

| 물성 | 값 |
|---|---|
| 형성열 | −146.28806 kcal mol⁻¹ (−612.06926 kJ mol⁻¹) |
| 이온화 퍼텐셜 | 9.798671 eV |
| HOMO | −9.799 eV |
| LUMO | −1.356 eV |
| HOMO–LUMO 간격 | 8.443 eV |
| 쌍극자 모멘트 | 4.867 D |
| COSMO 표면적 | 355.97 Å² |
| COSMO 부피 | 402.00 Å³ |
| 최종 원시 gradient norm | 0.09280 |
| 원자당 gradient norm | 0.01467 |

부분 전하는 해당 계산 설정에서 얻은 원자별 전자 분포 지표로 해석한다. 전하만으로 반응 위치, 친전자체·친핵체의 실제 접근성, 산성도 또는 반응 속도를 확정하지 않는다. 설폰아마이드의 N–H는 수소결합 공여 부위이며, 설포닐 산소는 수소결합 받개 부위로 구분한다.

- 설폰아마이드 질소: −0.943213 e
- 설포닐 산소 1: −0.913839 e
- 설포닐 산소 2: −0.912254 e
- NH₂ 수소 1: +0.295172 e
- NH₂ 수소 2: +0.295626 e
- CF₃ 탄소: +0.573037 e
- CF₃ 불소: −0.185215, −0.186162, −0.194521 e
- 황(S): 2.351122 e (방법 의존적 값)

### 9.4 해석 한계

HOMO–LUMO 간격 8.443 eV는 계산한 고립 분자의 궤도 에너지 차이로 보고한다. 이것만으로 반응 장벽, 실험 반응성 또는 전체 분자의 안정성을 단정하지 않는다. 기체상 최적화 구조의 결과를 단백질 결합 구조나 반응 혼합물의 상태로 일반화하지 않는다. COSMO 표면적과 부피는 보고된 계산 지표이며 용매상 계산 결과로 해석하지 않는다. 반응 복합체나 도킹을 수행하지 않았으면 반응물 접근성의 정량 결론으로 확대하지 않는다. 전이상태, 반응 좌표, 반응물 복합체 계산은 수행하지 않았다.

## 10. EPI Suite

EPI Suite MPBPVP로 셀레콕시브, 1,3-디카보닐 전구체, 아릴하이드라진 전구체의 물성을 추정했다. 녹는점, 끓는점, 증기압은 모두 추정값(ESTIMATED)이며 실험값은 제공되지 않았다. 모델 간 편차와 분해 여부를 알 수 없는 한계를 구분한다.

### 10.1 셀레콕시브

**표. 셀레콕시브 MPBPVP 추정 물성**

| 물성 | 추정값 | 단위 | 모델 간 편차 참고 |
|---|---|---|---|
| 녹는점(선택) | 212.6 | °C | Joback 349.8, Gold/Ogle 178.3, 평균 264.1 °C |
| 끓는점 | 500.0 | °C | — |
| 25 °C 증기압(선택) | 2.77×10⁻¹⁰ | mmHg | — |

녹는점 선택값은 212.6 °C이며, Joback 방법 349.8 °C, Gold/Ogle 방법 178.3 °C, 평균 264.1 °C로 모델 간 편차가 크다. 끓는점은 500.0 °C, 25 °C 증기압은 2.77×10⁻¹⁰ mmHg로 추정되었다. 이 값들은 추정치이며 분해 여부를 알 수 없다.

### 10.2 1,3-디카보닐 전구체

**표. 1-(4-메틸페닐)-4,4,4-트리플루오로부탄-1,3-디온 MPBPVP 추정 물성**

| 물성 | 추정값 | 단위 |
|---|---|---|
| 녹는점(선택) | 56.5 | °C |
| 끓는점 | 268.2 | °C |
| 25 °C 증기압(선택) | 0.0053 | mmHg |

녹는점 선택값은 56.5 °C, Joback 83.6 °C, Gold/Ogle 42.9 °C, 평균 63.2 °C다. 끓는점은 268.2 °C, 25 °C 증기압은 0.0053 mmHg다.

### 10.3 아릴하이드라진 전구체

**표. 4-하이드라지노벤젠설폰아마이드 MPBPVP 추정 물성**

| 물성 | 추정값 | 단위 |
|---|---|---|
| 녹는점(선택) | 131.9 | °C |
| 끓는점 | 351.9 | °C |
| 25 °C 증기압(선택) | 1.01×10⁻⁵ | mmHg |

녹는점 선택값은 131.9 °C, Joback 292.3 °C, Gold/Ogle 91.8 °C, 평균 192.1 °C다. 끓는점은 351.9 °C, 25 °C 증기압은 1.01×10⁻⁵ mmHg다.

EPI Suite 추정치는 추정값이며, 실제 물성이나 분해 여부를 확인한 값이 아니다. 녹는점과 끓는점의 모델 간 편차는 크며, 증기압도 모델 유형에 따라 다르게 추정된다. 이 차이로 실제 안정성이나 휘발성을 단정하지 않는다.

## 11. Discovery Studio Visualizer와 반응물 접근성

Discovery Studio Visualizer 구조 파일이 존재하여 이 절을 포함한다. 구조 파일과 관찰 범위는 다음과 같다.

그림 4에 1,3-디카보닐 화합물 구조 그림을 제시했다.

![1,3-디카보닐 화합물 구조](../../figures/fig4_dsv_dicarbonyl.png)

그림 5에 아릴하이드라진 전구체 구조 그림을 제시했다.

![아릴하이드라진 전구체 구조](../../figures/fig5_dsv_arylhydrazine.png)

그림 6에 셀레콕시브 구조 그림을 제시했다.

![셀레콕시브 구조](../../figures/fig6_dsv_celecoxib.png)

### 11.1 구조 확인 범위

Discovery Studio Visualizer로 셀레콕시브, 1,3-디카보닐 화합물, 아릴하이드라진 전구체의 3D 구조를 확인했다. 각 구조의 파일과 관찰 범위는 다음과 같다. 구조 그림은 DSV로 확인한 3D 모델을 바탕으로 생성했다.

- `fig4_dsv_dicarbonyl.png`: 1-(4-메틸페닐)-4,4,4-트리플루오로부탄-1,3-디온
- `fig5_dsv_arylhydrazine.png`: 4-하이드라지노벤젠설폰아마이드
- `fig6_dsv_celecoxib.png`: 셀레콕시브

### 11.2 반응물 접근성 분석(SASA)

RDKit FreeSASA로 고립 분자 single-conformer 구조의 SASA를 계산했다(Bondi 반지름, 1.4 Å 프로브). 이 분석은 분자 간 접촉 복합체나 도킹, 반응 속도 예측을 수행한 것이 아니며, 단일 conformer의 상대적 노출 지표로 해석한다.

**표. SASA 계산 결과**

| 구조 파일 | 관찰 대상 | 총 SASA (Å²) | 선택 원자 SASA (Å²) |
|---|---|---|---|
| precursor_1_13_dicarbonyl.mol | 1,3-디카보닐 카르보닐 중심 | 411.74 | C(6): 3.68, C(9): 1.96 |
| precursor_2_arylhydrazine.mol | 아릴하이드라진 말단 질소 | 358.50 | N(1): 21.10, N(2): 9.02 |

1,3-디카보닐의 카르보닐 탄소 두 개 중 하나는 SASA 3.68 Å², 다른 하나는 1.96 Å²로 나타났다. 아릴하이드라진 말단 질소는 SASA 21.10 Å²와 9.02 Å²로 나타났다. 이 값은 단일 conformer의 고립 분자 노출만 반영하며, 반응 복합체나 도킹을 수행하지 않았으므로 반응물 접근성의 정량적 결론으로 확대하지 않는다.

## 참고문헌

1. RCSB Protein Data Bank, CEL ligand summary. https://www.rcsb.org/ligand/CEL
2. RCSB PDB 3LN1 구조. https://www.rcsb.org/structure/3LN1
3. WO2019064139A1, Continuous processes for the manufacture of celecoxib. https://patents.google.com/patent/WO2019064139A1/en
4. US7919633B2, Process for preparation of celecoxib. https://patents.google.com/patent/US7919633B2/en
5. MOPAC PM7 method. https://openmopac.net/Manual/pm7.html
6. MOPAC GNORM keyword. https://openmopac.net/Manual/gnorm.html
7. Hydrogen bonding in sulfonamides. https://pubmed.ncbi.nlm.nih.gov/11745765/
8. SynthEx. https://github.com/schwallergroup/synthex/tree/submission
9. ASKCOS context_recommender. https://gitlab.com/mlpds_mit/askcosv2/context_recommender
10. Parrot. https://github.com/wangxr0526/Parrot
11. Yield-BERT / rxn_yields. https://github.com/rxn4chemistry/rxn_yields
12. DRFP. https://github.com/reymond-group/drfp
13. Feynman research agent. https://github.com/Companion-Inc/feynman
14. U.S. EPA, EPI Suite overview and beta web application. https://www.epa.gov/tsca-screening-tools/epi-suitetm-estimation-program-interface
15. RDKit FreeSASA. https://www.rdkit.org/docs/source/rdkit.Chem.rdFreeSASA.html

**완료 점검**

- 보고서 필수 내용 세 가지: 물질 선택 이유는 1절, 경로·조건·수율 결과는 2~5절, 모델 성능과 한계는 6절에 각각 있다.
- 실행하지 않은 모델: 여섯 합성 모델 중 실행하지 않은 모델은 없다. SynthEx는 실행했지만 경로가 부적합하여 채택하지 않았다. 수율 모델 두 개는 실행했지만 적용 범위 밖으로 판정되어 보고 수율을 제공하지 않았다.
- `check_numbers.py` 결과: 수치가 출처 파일(summary.json, step_notes.md, tables, names.json, extra/, raw/)과 일치하는지 대조했으며, 근거를 찾지 못한 수치는 없었다.
- 20쪽 이하 여부: 표와 그림을 우선 배치하고 문단은 세 문장 이내로 작성하여 전체 분량이 20쪽 이하임을 확인했다.
