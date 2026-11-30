# 학칙 RAG 챗봇

한양여자대학교 학칙 문서를 ChromaDB에서 검색하고, 검색 결과를 바탕으로 답변하는 Streamlit 웹 앱입니다. 질문·답변, 참고 문서와 메타데이터, 토큰 사용량을 확인할 수 있습니다.

## 실행 환경

- Python 3.11 이상
- `requirements.txt`에 명시된 Streamlit, ChromaDB, PyTorch, Transformers, OpenAI SDK
- 사용 중인 API 서비스의 키와 해당 서비스에서 지원하는 모델
- 최초 임베딩 모델 다운로드 및 API 호출을 위한 네트워크 연결

임베딩 모델은 `jhgan/ko-sroberta-multitask`입니다. 모델이 로컬 캐시에 있으면 다운로드 없이 불러옵니다. 패키지 버전은 대부분 고정되어 있지 않습니다.

## 폴더 구성

```text
rag-demo/
├── chromaDB_RAG_streamlit.py       # 웹 앱
├── chromaDB_build.py               # JSONL → ChromaDB 생성·갱신
├── requirements.txt
├── .gitignore
├── .streamlit/
│   ├── secrets.toml.example        # Git에 포함되는 설정 예제
│   └── secrets.toml                # 실제 설정, Git 제외
├── mychroma/
│   └── chroma.sqlite3              # Git에서 관리하는 DB 파일
└── rules/                         # 로컬 JSONL 입력 자료, Git 제외
```

`secrets.toml`과 `rules/`는 GitHub에서 내려받아도 생성되지 않습니다. 실제 키는 직접 설정하고, DB를 다시 생성하려면 JSONL 자료를 별도로 준비하세요.

## 처음 실행하기

아래 명령은 저장소 폴더에서 PowerShell로 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .streamlit/secrets.toml.example .streamlit/secrets.toml
```

이미 `secrets.toml`이 있다면 복사 명령은 생략합니다. 복사한 파일의 값을 수정합니다.

```toml
OPENAI_API_KEY = "발급받은 API 키"
OPENAI_BASE_URL = "https://factchat-cloud.mindlogic.ai/v1/gateway"
OPENAI_MODEL = "gpt-5.5"
CHROMA_PERSIST_DIR = "mychroma"
```

API 주소와 모델은 기존 수업 코드의 기본값입니다. 실제 사용하는 서비스에서 지원하는 주소·모델로 설정하세요. TOML 문자열은 따옴표로 감쌉니다.

```powershell
.\.venv\Scripts\python.exe -m streamlit run chromaDB_RAG_streamlit.py
```

브라우저에서 `http://localhost:8501`을 엽니다. 필요한 패키지가 설치된 Python 환경이 이미 있다면 가상환경 생성 대신 다음 명령으로 실행할 수 있습니다.

```powershell
python -m streamlit run chromaDB_RAG_streamlit.py
```

## 설정과 키 경로

- 코드는 코드 파일 옆의 `.streamlit/secrets.toml`을 읽습니다. 다른 폴더에서 실행해도 같은 파일을 참조합니다.
- 같은 이름의 환경 변수가 있으면 환경 변수를 우선합니다. 현재 폴더와 상위 폴더의 `.env`는 읽지 않습니다.
- `OPENAI_API_KEY`가 없으면 웹 화면 왼쪽에서 키를 입력할 수 있습니다.
- 웹 화면에서 API 주소, 답변 모델, DB 폴더, 컬렉션 이름, 검색 문서 수를 변경할 수 있습니다.
- 설정 파일을 변경했다면 서버를 다시 시작하세요.
- `.gitignore`는 실제 시크릿 파일과 `.env` 변형 파일, 가상환경, Python 캐시, `rules/`를 제외합니다. 설정 예제에는 실제 키를 넣지 마세요.

## JSONL 자료와 DB 생성

로컬 `rules/`에는 학칙 JSONL 복사본 6개가 있습니다. 이 폴더는 업로드하지 않으므로 다른 PC에서는 직접 생성하고 JSONL을 넣어야 합니다. JSONL 한 줄을 문서 한 조각으로 저장합니다.

웹 앱과 DB 생성 코드의 기본 DB 위치는 코드 파일 옆의 `mychroma/`이며, 기본 컬렉션은 `HYWU-RuleDocuments`입니다. DB가 없어도 다른 폴더로 자동 연결하지 않습니다.

저장소 폴더에서 실행합니다. 아래 `python`은 패키지를 설치한 환경의 Python을 사용하세요.

```powershell
python chromaDB_build.py --append
```

- 기본 입력 폴더는 코드 파일 옆의 `rules/`입니다.
- `--append`는 기존 컬렉션을 삭제하지 않고 파일명·줄번호 기반 ID로 upsert합니다. 입력에서 사라진 기존 문서는 삭제하지 않습니다.
- `--append`를 생략하면 같은 이름의 기존 컬렉션을 삭제하고 다시 생성합니다.
- 다른 입력 폴더나 DB 위치는 다음과 같이 지정합니다.

```powershell
python chromaDB_build.py --folder "./rules" --db "./mychroma" --append
```

DB 상대 경로는 두 코드 모두 코드 파일 위치를 기준으로 합니다. 명시적으로 지정한 `--folder` 상대 경로는 명령을 실행한 폴더를 기준으로 합니다.

`CHROMA_PERSIST_DIR`는 웹 앱 설정입니다. DB 생성 위치를 바꾸려면 생성 명령의 `--db`도 같은 경로로 지정하세요. DB 생성 시 사용한 임베딩 모델과 웹 앱의 모델은 같아야 합니다.

## 웹 화면 사용

1. 왼쪽 설정에서 사용할 API와 DB 정보를 확인합니다.
2. 아래 입력창에 학칙 관련 질문을 입력합니다.
3. 답변 아래의 참고 문서를 펼쳐 검색된 원문과 메타데이터를 확인합니다.
4. 새 대화를 시작하려면 `대화 지우기`를 누릅니다.

대화 기록은 브라우저 세션에 유지됩니다. 각 질문은 독립적으로 검색하며 이전 대화 내용을 모델에 보내지 않습니다.

## 실행이 안 될 때

- **DB 파일 없음:** 설정된 폴더의 `chroma.sqlite3`를 확인하거나, JSONL 자료를 준비하고 DB를 생성합니다.
- **컬렉션 없음·문서 없음:** `HYWU-RuleDocuments` 컬렉션과 문서 저장 상태를 확인합니다.
- **답변 생성 실패:** API 키, 주소, 모델 지원 여부와 네트워크 연결을 확인합니다.
- **첫 질문이 느림:** 임베딩 모델을 처음 불러오거나 다운로드하는 중일 수 있습니다. 이후 질문에서는 모델을 재사용합니다.
