import streamlit as st
from src.config import get_settings
from src.retrieval.retriever import RetrieverQA

st.set_page_config(page_title="Jharkhand Tourism Chatbot", page_icon="🗺️", layout="wide")

@st.cache_resource(show_spinner=False)
def get_qa():
    settings = get_settings()
    return RetrieverQA(
        embedding_model=settings.embedding_model,
        qdrant_url=settings.qdrant_url,
        qdrant_api_key=settings.qdrant_api_key,
        collection="jh_tourism",
    )

st.title("🗺️ Jharkhand Tourism – Multilingual Chatbot")
st.write("Ask about Jharkhand's culture, history, and places. The bot will answer in your language and cite sources.")

qa = get_qa()

with st.sidebar:
    st.header("Settings")
    top_k = st.slider("Top K", min_value=1, max_value=20, value=5)
    temperature = st.slider("Creativity (temperature)", min_value=0.0, max_value=1.0, value=0.2)

query = st.text_area("Your question", placeholder="उदाहरण: झारखंड के प्रमुख पर्यटन स्थल कौन से हैं? / What are must-see places in Jharkhand?", height=120)

if st.button("Ask"):
    if not query.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Thinking..."):
            try:
                answer, sources = qa.answer(query, top_k=top_k, temperature=temperature)
                st.markdown(answer)
                if sources:
                    st.markdown("\n**Sources:**")
                    for s in sources:
                        st.markdown(f"- [{s.get('title','Source')}]({s.get('url','#')})")
            except Exception as e:
                st.error(f"Error: {e}")
