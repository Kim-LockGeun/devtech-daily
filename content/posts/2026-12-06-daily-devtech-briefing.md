---
title: SageMaker에 모델을 올리기 전, 추론 요청부터 설계하기
date: 2026-12-06
category: AI
description: 문장 분류 예제로 모델과 추론 엔드포인트의 역할을 나누고 요청·응답을 점검한다.
format: tutorial
guide_choices: [["앱에서 보낼 요청을 정하고 있다", "한 문장으로 입출력 계약 만들기", "문장 하나를 어떤 입력으로 보낼까?"], ["응답이 왔는데 분류가 반대로 보인다", "요청이 지나가는 경로 따라가기", "응답의 레이블은 어디서 확인할까?"], ["엔드포인트를 띄우기 전이다", "배포 전에 만들 수 있는 작은 테스트", "배포 전에 어떤 응답을 시험할까?"]]
---

문장을 주면 긍정인지 부정인지 알려주는 기능을 만든다고 해 보자. 모델 파일만 있다고 웹 애플리케이션이 바로 호출할 수 있는 것은 아니다. 요청을 받아 입력을 변환하고 모델을 실행한 뒤 결과를 돌려주는 과정이 필요하다. SageMaker에 Hugging Face 모델을 배포하기 전에 이 과정을 작은 예제로 먼저 그려볼 수 있다.

## 문장 하나를 어떤 입력으로 보낼까?

이 글에서는 텍스트 분류 파이프라인을 예로 든다. 입력 예시는 아래처럼 문장 하나로 충분하다. 아래 문장은 배송이 제시간에 도착했다는 후기다.

```json
{"inputs": "The product arrived on time."}
```

호출하는 쪽이 필요로 하는 것은 분류 이름과 점수라고 적어 둔다. 모델마다 레이블 이름이나 반환 구조가 다를 수 있으므로 모델 카드의 예시에서 실제 필드와 의미를 확인한다. LABEL_0이라는 이름만 보고 긍정이라고 단정하면 배포가 정상이어도 화면에 반대 결과를 표시할 수 있다.

## 응답의 레이블은 어디서 확인할까?

애플리케이션이 엔드포인트에 요청을 보내면 추론 컨테이너가 입력을 받아 모델이 처리할 형태로 변환한다. 모델이 계산한 결과는 다시 응답 형식으로 바뀐다. 요청 형식 오류와 분류 오류는 이 흐름의 다른 지점에서 발생한다. 응답이 아예 오지 않으면 호출 상태와 입력 형식부터 보고, 응답은 성공인데 분류가 반대로 보이면 레이블 매핑과 모델의 작업 종류를 살핀다.

## 배포 전에 어떤 응답을 시험할까?

배송 후기를 분류하는 화면에서 “The product arrived on time.”을 보냈는데 화면에는 ‘부정’이 표시됐다고 하자. 모델이 틀렸는지 보려면 먼저 앱이 응답을 어떻게 읽었는지 확인해야 한다.

여기서는 Hugging Face Inference Toolkit의 inputs 형식을 사용한다. 응답은 설명을 위해 만든 배열이다. 첫 항목에 가장 높은 점수의 분류가 하나만 담기고, 연습용 모델의 LABEL_0은 긍정, LABEL_1은 부정이라고 가정한다. 실제 모델의 번호와 의미는 다를 수 있다.

```json
[{"label": "LABEL_0", "score": 0.92}]
```

아래 코드를 review.py로 저장한 뒤 터미널에서 `python3 review.py`를 실행한다. Python 3만 있으면 된다. AWS에 연결하지 않고 문장과 모의 응답을 한 쌍씩 화면 표시 함수에 넘긴다.

```python
labels = {"LABEL_0": "긍정", "LABEL_1": "부정"}

def display(request, result):
    if not request["inputs"].strip():
        return "후기를 입력해 주세요"
    if not result:
        return "분류 결과 없음"
    return labels.get(result[0]["label"], "레이블 확인 필요")

request = {"inputs": "The product arrived on time."}
response = [{"label": "LABEL_0", "score": 0.92}]
print(display(request, response))
print(display({"inputs": "It arrived late."},
              [{"label": "LABEL_1", "score": 0.88}]))
print(display({"inputs": " "}, []))
print(display(request, [{"label": "LABEL_2", "score": 0.91}]))
```

위에서부터 ‘긍정’, ‘부정’, ‘후기를 입력해 주세요’, ‘레이블 확인 필요’가 나온다. 이제 labels에서 긍정과 부정만 서로 바꿔 보자. 응답을 그대로 두고도 앞의 두 표시가 뒤집힌다. 이때 확인할 곳은 앱의 변환표다. 높은 점수도 잘못 연결한 이름을 바로잡아 주지는 않는다.

여러 후보가 돌아오거나 한 문장에 여러 분류를 붙이는 모델이라면 첫 항목만 읽는 가정부터 바꿔야 한다. 이 실습으로 확인할 수 있는 범위는 화면 표시 규칙까지다. 실제 분류 성능을 평가하려면 정답을 붙인 별도 문장과 모델의 예측을 비교해야 한다.

[Hugging Face 추론 도구의 요청 형식](https://huggingface.co/docs/sagemaker/en/reference/inference-toolkit)

## 참고 자료

[Hugging Face 공식 문서 · SageMaker 추론 엔드포인트](https://huggingface.co/docs/sagemaker/inference)
