# 학칙 RAG 챗봇

Python 3.11 이상을 사용합니다. 이 폴더에서 실행합니다.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run chromaDB_RAG_streamlit.py
```

브라우저에서 `http://localhost:8501`을 엽니다.

## API 키 설정

실제 키는 `.streamlit/secrets.toml`에 저장합니다. 파일이 없다면 다음과 같이 예제를 복사하고 값을 바꿉니다.

```powershell
Copy-Item .streamlit/secrets.toml.example .streamlit/secrets.toml
```

```toml
OPENAI_API_KEY = "발급받은 API 키"
OPENAI_BASE_URL = "https://factchat-cloud.mindlogic.ai/v1/gateway"
OPENAI_MODEL = "gpt-5.5"
CHROMA_PERSIST_DIR = "mychroma"
```

- 실제 시크릿 파일과 `.env` 변형 파일은 Git에서 제외합니다. 예제에는 실제 키를 넣지 않습니다.
- 코드는 실행 위치에 관계없이 이 저장소의 `.streamlit/secrets.toml`을 읽습니다. 현재·상위 폴더의 `.env`는 읽지 않습니다.
- 같은 이름의 환경 변수가 있으면 환경 변수를 우선합니다. 배포 환경에서도 환경 변수로 설정할 수 있습니다.
- 키가 없으면 화면 왼쪽에서 입력할 수 있습니다. 설정 파일을 변경했다면 서버를 다시 시작하세요.

## 문서와 DB

- 학칙 JSONL 원본의 복사본 6개를 로컬 `rules/`에 보관합니다. 이 폴더는 Git에서 제외됩니다.
- 웹 앱과 DB 생성 코드는 기본적으로 코드 파일 옆의 `mychroma/`를 사용합니다. DB 상대 경로도 코드 파일 위치를 기준으로 합니다.
- `HYWU-RuleDocuments` 컬렉션을 사용하며, DB가 없다고 다른 폴더로 자동 연결하지 않습니다.
- DB 생성 코드의 기본 입력은 저장소의 `rules/`입니다. 다른 원본은 `--folder`로 지정할 수 있습니다.

이 폴더에서 다음과 같이 DB를 생성하거나 갱신합니다. `--append`는 기존 컬렉션을 삭제하지 않고 문서를 upsert합니다.

```powershell
python chromaDB_build.py --append
```

최초 실행 시 `jhgan/ko-sroberta-multitask` 임베딩 모델을 다운로드할 수 있습니다. 웹 앱은 질문마다 문서를 검색하며, 대화 기록은 화면에 유지하되 이전 대화 내용을 모델에 보내지는 않습니다. 답변 아래에서 참고 문서와 토큰 사용량을 확인할 수 있습니다.

