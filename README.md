# 학칙 RAG 챗봇

이 폴더에서 실행합니다.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run chromaDB_RAG_streamlit.py
```

브라우저에서 `http://localhost:8501`을 엽니다. 패키지가 이미 설치되어 있다면 첫 번째 명령은 생략합니다.

- 현재 폴더와 상위 수업 폴더의 `.env`에서 `OPENAI_API_KEY`를 읽습니다. 키가 없으면 화면 왼쪽에서 입력할 수 있습니다.
- 기존 FactChat API 주소와 `gpt-5.5` 설정을 유지합니다. 다른 서비스를 사용하면 화면에서 API 주소와 모델을 변경합니다.
- 선택 설정: `OPENAI_BASE_URL`, `OPENAI_MODEL`, `CHROMA_PERSIST_DIR` 환경 변수.
- 웹 앱과 DB 생성 코드의 기본 DB 폴더는 `C:\hywu\class_AI-X\10~12주차 실습_챗봇\rag-demo\mychroma`입니다. 코드 파일 위치를 기준으로 계산하므로 다른 폴더에서 실행해도 같습니다.
- 기본 폴더에 DB가 없어도 다른 폴더로 자동 연결하지 않습니다. 화면에서 DB 폴더를 변경하거나 `CHROMA_PERSIST_DIR`로 웹 앱 경로를 지정할 수 있습니다. DB 상대 경로는 두 코드 모두 `rag-demo` 기준입니다.
- 기존 `HYWU-RuleDocuments` 컬렉션을 사용합니다. 문서 DB는 미리 준비되어 있어야 합니다. 웹 화면에서 DB를 재생성하지 않습니다.
- 대화는 브라우저 세션 동안 유지됩니다. 각 질문은 기존 코드처럼 독립적으로 검색하며 이전 대화 내용을 모델에 보내지 않습니다.
- 답변 아래에서 검색된 원문·메타데이터와 토큰 사용량을 확인할 수 있습니다.
- 최초 질문 시 임베딩 모델을 불러오며, 로컬 캐시가 없으면 Hugging Face에서 다운로드합니다.

DB가 비어 있다면 이 폴더에서 아래 명령으로 학칙 JSONL을 저장할 수 있습니다. 기존 컬렉션을 삭제하지 않도록 `--append`를 사용합니다. 최초 실행 시 임베딩 모델 다운로드가 필요할 수 있습니다.

```powershell
python chromaDB_build.py --folder "../학칙" --append
```

웹 앱과 DB 생성 코드의 경로를 함께 수정했으며, 기존 DB 데이터는 변경하지 않았습니다.

화면 테스트: `python -m unittest test_streamlit -v` (API 호출·모델 다운로드·DB 변경 없이 실행).
구현 참고: [Streamlit 채팅 화면 공식 문서](https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps/build-conversational-apps).
