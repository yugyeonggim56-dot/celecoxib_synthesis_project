# 하네스 비교: 셀레콕시브 MOPAC 보고 문안

## 방법

- 공통 과제: `task_prompt.md`
- 동일한 지침: `skill/synthesis-report/SKILL.md`
- 공통 근거: 프로젝트 SMILES, EF MOPAC `.mop`/`.out`, `mopac_pm7.json`, 기존 보고서 8절
- 동일한 모델 표시명: `gpt-5.6-luna`
- 실행 범위: 각 환경에서 1회, 파일 수정 없이 독립 문안 출력

## 관찰 결과

두 문안 모두 MOPAC v23.2.6, PM7/EF, GNORM=0.1, 정상 종료, 원시 gradient 0.09280, 원자당 gradient 0.01467, 물성·부분 전하 및 SMILES 유래 3D 구조를 정확히 기술했다. 둘 다 초기 BFGS 시도의 원시 GNORM 0.50569가 기준을 충족하지 못해 EF 재시작 결과와 구분해야 한다고 밝혔다. 모두 기체상 단일 분자 계산이며 반응 장벽·실험 수율 계산이 아니라고 명시했다.

OpenCode는 간결한 문안과 주의점 목록을 만들었다(22.2초). Pi 문안은 약 700자 분량으로 수렴 판정, ESP 미사용, 전이상태 미계산 등을 조금 더 상세히 설명했다(24.5초). 수치상 중요한 불일치는 관찰되지 않았다.

## Feynman 결과

Feynman은 `openai-codex/gpt-5.6-luna`로 실행했다. 최종 EF 수치, GNORM 충족, SMILES 유래 구조와 해석 한계를 정확히 기술했지만, 초기 BFGS 실패의 수치는 생략했다. 원문 응답은 `feynman_result.md`에 저장했다.

## 한계

세 환경 모두 한 번씩만 실행했다. 모델 ID는 같지만 OpenCode는 ChatGPT 계정 연결, Pi와 Feynman은 Codex OAuth를 사용했다. 따라서 API 호출 경로까지 동일한 통제 실험은 아니며, 문체와 강조점의 차이로 하네스의 일반적 우수성을 주장하지 않는다. [Feynman 공식 저장소](https://github.com/Companion-Inc/feynman)

## 원본 출력

- [`opencode_result.md`](opencode_result.md)
- [`pi_result.md`](pi_result.md)
- [`feynman_result.md`](feynman_result.md)
- [`task_prompt.md`](task_prompt.md)
