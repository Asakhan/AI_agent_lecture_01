# AI 리서치 어시스턴트

AI 기반 리서치 어시스턴트 프로젝트입니다.

## 프로젝트 구조

```
ai-research-assistant/
├── src/
│   ├── __init__.py
│   └── conversation_manager.py
├── data/
├── config/
│   └── prompts.py
├── .env
├── .gitignore
├── requirements.txt
├── main.py
└── README.md
```

## 설치 방법

### 1. 가상 환경 생성 및 활성화

```bash
# 가상 환경 생성
python -m venv venv

# 가상 환경 활성화 (Windows)
venv\Scripts\activate

# 가상 환경 활성화 (Mac/Linux)
source venv/bin/activate
```

### 2. 패키지 설치

```bash
pip install -r requirements.txt
```

### 3. 환경 변수 설정

`.env` 파일을 열고 `OPENAI_API_KEY`에 실제 API 키를 입력하세요:

```
OPENAI_API_KEY=your_actual_api_key_here
```

## 실행 방법

```bash
python main.py
```

## 주요 기능

- 대화 세션 관리
- 리서치 프롬프트 템플릿 관리
- OpenAI API 연동

## 라이선스

MIT
