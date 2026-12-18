# 셀레콕시브 합성 프로젝트

이 저장소는 물질 정보를 받아 합성 경로와 조건·수율 모델을 실행하고, 근거 자료를 모아 보고서를 만드는 `synthesis-report` skill과 셀레콕시브 사례를 담는다. 제출 보고서는 Solar Pro4가 `skill/synthesis-report/SKILL.md`와 입력·원본 결과를 바탕으로 작성했다. `report/celecoxib/`에는 최종 Markdown, DOCX, PDF와 구조 경로 그림이 있다.

## 구성

| 위치 | 내용 |
|---|---|
| `skill/synthesis-report/SKILL.md` | 입력 형식, 여섯 모델의 저장소와 실행 지침, 적용 판정, 보고서 규칙 |
| `skill/synthesis-report/scripts/` | AiZynthFinder·DRFP 실행 코드, 결과 취합, 그림·수치 검사·DOCX 생성 코드 |
| `results/celecoxib/` | 입력과 선정 이유, 원본 모델 출력, 단계 설명, 실패 기록, 취합 표, MOPAC 원본 계산 파일과 하네스 비교 |
| `report/celecoxib/` | Solar Pro4가 작성한 한국어 최종 보고서(Markdown, DOCX, PDF), 구조 경로 그림 |

모델 체크포인트와 AiZynthFinder 정책·재고 데이터는 크기 및 별도 설치가 필요해 저장소에 포함하지 않는다. 모델별 상태와 실행 제한은 `results/celecoxib/failures.md`와 `raw/model_versions.json`에 기록했다.

## 재현

AiZynthFinder 실행 환경에서 USPTO 정책과 ZINC 재고가 있는 설정 파일을 준비한 다음 저장소 루트에서 실행한다.

```text
python skill/synthesis-report/scripts/run_aizynth.py --input results/celecoxib/input.json --config <config.yml> --out results/celecoxib/raw
```

DRFP와 scikit-learn 환경, DRFP 저장소의 AstraZeneca 데이터 파일이 필요하다.

```text
python skill/synthesis-report/scripts/run_drfp.py --route results/celecoxib/raw/route_reactions.json --dataset <drfp-repository>/data/az/az-2048-3-true.pkl.gz --raw results/celecoxib/raw
```

ASKCOS, Parrot, Yield-BERT는 `SKILL.md`의 실행 절차에 따라 수행한다. 실행되지 않은 모델은 출력값을 채워 넣지 말고 상태와 오류를 기록한다. 이후 결과를 취합하고 보고서 자산을 갱신한다.

```text
python skill/synthesis-report/scripts/collect_results.py --dir results/celecoxib
python skill/synthesis-report/scripts/make_figures.py --dir results/celecoxib --out report/celecoxib/figures
python skill/synthesis-report/scripts/check_numbers.py --report report/celecoxib/report.md --dir results/celecoxib
python skill/synthesis-report/scripts/md_to_docx.py report/celecoxib/report.md report/celecoxib/report.docx
```

DOCX를 Word 또는 LibreOffice에서 PDF로 내보내고 쪽수를 확인한다.

## 모델 저장소

- 경로: [AiZynthFinder](https://github.com/MolecularAI/aizynthfinder), [SynthEx](https://github.com/schwallergroup/synthex/tree/submission)
- 조건: [ASKCOS context_recommender](https://gitlab.com/mlpds_mit/askcosv2/context_recommender), [Parrot](https://github.com/wangxr0526/Parrot)
- 수율: [rxn_yields / Yield-BERT](https://github.com/rxn4chemistry/rxn_yields), [DRFP](https://github.com/reymond-group/drfp)
