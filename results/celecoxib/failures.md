# 실행 실패 및 미실행 기록

| 모델 | 상태 | 이유 |
|---|---|---|
| ASKCOS context_recommender | 실행 실패 | Docker Engine에 연결할 수 없어 CPU 서비스를 띄우지 못했다. API 후보 결과가 없다. |
| Parrot | 실행하지 않음 | 준비된 체크포인트는 있으나 사용 가능한 Python 환경에 PyTorch와 Transformers가 없어 추론 환경을 구성하지 못했다. |
| Yield-BERT | 실행하지 않음 | 체크포인트는 있으나 사용 가능한 Python 환경에 PyTorch와 Transformers가 없어 추론 환경을 구성하지 못했다. |
| SynthEx | 실행하지 않음 | 신규 목표물질에 필요한 LLM 호출은 키와 비용이 든다. 오프라인 demo 응답은 시뮬레이션이므로 실제 모델 결과로 쓰지 않았다. |

DRFP는 경로 반응 SMILES만 입력했다. 학습 입력에 필요한 용매·염기가 없고 반응 유형도 학습 범위와 다르므로 출력은 수율로 해석하지 않았다. Yield-BERT는 추론 자체를 실행하지 못했으며, 수율 예측 결과는 없다.
