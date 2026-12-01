# 실행 실패 및 적용 범위 기록

| 모델 | 상태 | 기록 |
|---|---|---|
| SynthEx | 호출 완료 단계까지 실패 | Gemini 3.7 Flash 요청은 `503 UNAVAILABLE` (일시적 고수요)였고, Gemini 3.1 Pro Preview 재시도는 `429 RESOURCE_EXHAUSTED` (무료 티어 할당량 0, 응답상 재시도 대기 약 20시간 48분)이었다. SynthEx 경로 결과는 없다. |
| ASKCOS context_recommender | 실행 성공 | CPU Docker v2 FP endpoint에서 후보 3개를 받았다. 후보 속 `Cl`은 원본 모델 SMILES 그대로 보존하며 염산이라고 재해석하지 않는다. |
| Parrot | 실행 성공 | CPU 체크포인트 추론으로 후보 15개를 얻었다. `Cl` 시약 슬롯도 염산으로 확정할 근거가 없다. 순차 전처리로 Windows 워커 호환 문제를 피했다. |
| Yield-BERT | 실행 성공, 적용 불가 | Buchwald–Hartwig 학습 체크포인트에서 35.16% 원시 출력. 피라졸 고리화 반응에 대한 out-of-domain 진단값이며 수율 예측으로 쓰지 않는다. |

DRFP도 구조만 넣어 실행했으며 출력 29.73% (트리 표준편차 32.16%p)는 용매·염기 정보 부재와 반응 클래스 불일치 때문에 진단값이다. 두 수율 모델 모두 보고 가능한 셀레콕시브 반응 수율을 제공하지 않는다.
