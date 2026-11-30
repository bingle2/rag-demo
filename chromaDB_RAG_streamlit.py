"""실행: python -m streamlit run chromaDB_RAG_streamlit.py"""
import os
import tomllib
from pathlib import Path

import streamlit as st

APP_DIR = Path(__file__).resolve().parent
SECRETS_FILE = APP_DIR / ".streamlit" / "secrets.toml"


def get_setting(name, default=""):
    # Resolve the secrets file against this script, independent of the working directory.
    # Environment variables also support hosted deployments.
    if name in os.environ:
        return os.environ[name]
    if SECRETS_FILE.is_file():
        settings = tomllib.loads(SECRETS_FILE.read_text(encoding="utf-8-sig"))
        return settings.get(name, default)
    return default

EMBED_MODEL_NAME = "jhgan/ko-sroberta-multitask"
DEFAULT_DB = APP_DIR / "mychroma"
PERSIST_DIR = get_setting("CHROMA_PERSIST_DIR", str(DEFAULT_DB))
COLLECTION_NAME = "HYWU-RuleDocuments"
TOP_K = 3
LLM_MODEL = get_setting("OPENAI_MODEL", "gpt-5.5")
BASE_URL = get_setting("OPENAI_BASE_URL", "https://factchat-cloud.mindlogic.ai/v1/gateway")
SYSTEM_PROMPT = (
    "한양여자대학교의 학칙 규정에 대한 내용입니다. "
    "질문과 관련되어 제공된 아래 내용을 참고해서 답변해 주세요. "
    "제공된 자료로 확인할 수 없으면 확인할 수 없다고 답변해 주세요."
)


@st.cache_resource(show_spinner=False)
def load_resources(db_path: str, collection_name: str):
    """화면이 다시 실행되어도 DB와 임베딩 모델을 재사용합니다."""
    path = Path(db_path).expanduser()
    if not path.is_absolute():
        path = APP_DIR / path
    path = path.resolve()
    if not (path / "chroma.sqlite3").is_file():
        raise FileNotFoundError(f"ChromaDB 파일이 없습니다: {path / 'chroma.sqlite3'}. 먼저 문서 DB를 준비해 주세요.")
    import chromadb
    from transformers import AutoModel, AutoTokenizer

    client = chromadb.PersistentClient(path=str(path))
    collection = client.get_collection(name=collection_name)
    if collection.count() == 0:
        raise ValueError("컬렉션에 문서가 없습니다. 먼저 문서 DB를 준비해 주세요.")
    tokenizer = AutoTokenizer.from_pretrained(EMBED_MODEL_NAME)
    model = AutoModel.from_pretrained(EMBED_MODEL_NAME)
    model.eval()
    return client, collection, tokenizer, model


def embed_text(text, tokenizer, model):
    """기존 코드와 동일한 모델·길이·평균 풀링으로 질문을 임베딩합니다."""
    import torch

    with torch.no_grad():
        tokens = tokenizer(text, return_tensors="pt", truncation=True,
                           padding=True, max_length=512)
        vector = model(**tokens).last_hidden_state.mean(dim=1).squeeze()
    return vector.tolist()


def retrieve(question, collection, tokenizer, model, k=TOP_K):
    count = collection.count()
    if count == 0:
        return []
    result = collection.query(
        query_embeddings=[embed_text(question, tokenizer, model)],
        n_results=min(k, count),
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"id": doc_id, "content": text, "metadata": meta, "distance": distance}
        for doc_id, text, meta, distance in zip(
            result["ids"][0], result["documents"][0],
            result["metadatas"][0], result["distances"][0],
        ) if text
    ]


def rag_chain(question, docs, api_key, base_url, model_name):
    from openai import OpenAI

    context = "\n\n".join(doc["content"] for doc in docs)
    # 각 질문을 독립적으로 검색하는 기존 RAG 방식을 유지합니다.
    with OpenAI(api_key=api_key, base_url=base_url, timeout=60.0) as client:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Question: {question}\nContext:\n{context}\nAnswer:"},
            ],
            temperature=0,
        )
    answer = response.choices[0].message.content
    if not answer:
        raise ValueError("모델이 빈 답변을 반환했습니다. 다시 질문해 주세요.")
    usage = response.usage
    return {
        "role": "assistant", "content": answer, "docs": docs,
        "usage": None if usage is None else {
            "input": usage.prompt_tokens, "output": usage.completion_tokens,
            "total": usage.total_tokens,
        },
    }


def render_message(message):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("docs"):
            with st.expander(f"참고 문서 {len(message['docs'])}개"):
                for index, doc in enumerate(message["docs"], start=1):
                    st.markdown(f"**문서 {index}**")
                    st.caption(f"문서 ID: {doc['id']}")
                    st.text(doc["content"])
                    if doc.get("metadata"):
                        st.json(doc["metadata"])
        if message.get("usage"):
            usage = message["usage"]
            st.caption(f"입력 {usage['input']} · 출력 {usage['output']} · 전체 {usage['total']} 토큰")


def main():
    st.set_page_config(page_title="한양여자대학교 학칙 챗봇", page_icon="📚")
    st.title("📚 학칙 안내 챗봇")
    st.caption("한양여자대학교 학칙 문서를 검색해 답변합니다. 답변 아래에서 참고 문서를 확인하세요.")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    with st.sidebar:
        st.header("설정")
        api_key = get_setting("OPENAI_API_KEY", "")
        if api_key:
            st.caption("환경 설정의 API 키를 사용합니다.")
        else:
            api_key = st.text_input("API 키", type="password", help="사용 중인 API 서비스에서 발급받은 키")
        base_url = st.text_input("API 주소", value=BASE_URL)
        model_name = st.text_input("답변 모델", value=LLM_MODEL)
        db_path = st.text_input("ChromaDB 폴더", value=PERSIST_DIR)
        collection_name = st.text_input("컬렉션 이름", value=COLLECTION_NAME)
        top_k = st.slider("검색할 문서 수", min_value=1, max_value=10, value=TOP_K)
        if st.button("대화 지우기"):
            st.session_state.messages = []
            st.rerun()

    for message in st.session_state.messages:
        render_message(message)

    question = st.chat_input("학칙에 대해 질문해 주세요. 예: 휴학 신청은 어떻게 하나요?")
    if not question or not question.strip():
        return
    question = question.strip()
    if not api_key.strip():
        st.warning("왼쪽 설정에 API 키를 입력하거나 .streamlit/secrets.toml에 OPENAI_API_KEY를 설정해 주세요.")
        return
    if not all(value.strip() for value in (base_url, model_name, db_path, collection_name)):
        st.warning("API 주소, 답변 모델, DB 폴더, 컬렉션 이름을 모두 입력해 주세요.")
        return

    user_message = {"role": "user", "content": question}
    render_message(user_message)
    try:
        with st.spinner("학칙 문서를 검색하고 답변을 작성하고 있습니다…"):
            _, collection, tokenizer, model = load_resources(db_path.strip(), collection_name.strip())
            docs = retrieve(question, collection, tokenizer, model, top_k)
            if not docs:
                st.warning("검색된 문서가 없습니다. DB와 컬렉션을 확인해 주세요.")
                return
            answer = rag_chain(question, docs, api_key.strip(), base_url.strip(), model_name.strip())
    except FileNotFoundError as exc:
        st.error(str(exc))
        return
    except Exception:
        # 인증 정보나 서비스 응답 원문이 화면에 노출되지 않게 안내만 표시합니다.
        st.error("답변을 생성하지 못했습니다. API 키·주소·모델, DB 컬렉션과 네트워크 연결을 확인한 뒤 다시 시도해 주세요.")
        return

    st.session_state.messages.extend([user_message, answer])
    render_message(answer)


if __name__ == "__main__":
    main()
