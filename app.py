import os
import sys
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader 
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from google import genai
from google.api_core.exceptions import GoogleAPICallError as GeminiAPIError 

# =========================================================================
# 0. AYARLAR VE API ANAHTARI KONTROLÜ
# =========================================================================

# Ortam değişkenlerini yükle
load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY") 
TXT_PATH = "etik_ilkeler.txt"

if not GEMINI_KEY:
    st.error("FATAL HATA: GEMINI_API_KEY bulunamadı. Lütfen .env dosyanızı kontrol edin.")
    st.stop()
else:
    os.environ["GEMINI_API_KEY"] = GEMINI_KEY
    os.environ["GOOGLE_API_KEY"] = GEMINI_KEY

# ************************************************
# YARDIMCI FONKSİYON: API Bağlantısını Doğrula
# ************************************************
def verify_gemini_api(key):
    """Basit bir API çağrısı yaparak anahtarın geçerli ve API'nin erişilebilir olduğunu kontrol eder."""
    try:
        client = genai.Client(api_key=key)
        client.models.generate_content(
            model='gemini-2.5-flash', 
            contents='API testi'
        )
        return True
    except GeminiAPIError as e:
        st.error(f"❌ API HATA KODU: Anahtar geçerli değil, limit doldu veya model desteklenmiyor. Detay: {e}")
        return False
    except Exception as e:
        st.error(f"❌ BAĞLANTI ZAMAN AŞIMI/AĞ HATASI: Lütfen internet bağlantınızı kontrol edin. Detay: {e}")
        return False

# =========================================================================
# 1. RAG KURULUMU ve ÖN BELLEKLEME (Streamlit Caching)
# =========================================================================

@st.cache_resource
def setup_rag_system(key, txt_path):
    st.info("⌛ RAG Sistemi Kuruluyor: Doküman yükleme, gömme ve indeksleme...")
    
    # 1. Doküman Yükleme
    if not os.path.exists(txt_path):
        st.error(f"❌ Doküman bulunamadı: {txt_path}. Lütfen dosyayı proje klasörüne koyun.")
        st.stop()

    loader = TextLoader(txt_path, encoding="utf8") 
    docs = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    documents = text_splitter.split_documents(docs)
    
    # Gömme Modeli Seçimi
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            model_kwargs={'device': 'cpu'}
        )
    except Exception:
        # HuggingFace başarısız olursa, Gemini embeddings'e geç
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001", 
            api_key=key
        )

    # LLM
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash", 
            temperature=0, 
            api_key=key 
        )
    except Exception as e:
        st.error(f"❌ Hata: Gemini LLM başlatılamadı. Hata: {e}")
        return None, None
    
    # Vektör İndeksleme
    vector_store = FAISS.from_documents(documents, embeddings)
    retriever = vector_store.as_retriever()
    
    # RAG Zinciri Oluşturma
    system_prompt = (
        "Sen Etik Danışman'sın. Sadece verilen context'e göre cevap ver. "
        "Bilmiyorsan 'Bu soruyu elimdeki bilgilerle cevaplayamıyorum.' de.\n\nContext: {context}"
    )
    prompt = ChatPromptTemplate.from_messages([("system", system_prompt), ("human", "{input}")])
    document_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, document_chain)
    
    st.success("✅ RAG Sistemi Hazır.")
    return rag_chain

# =========================================================================
# 2. STREAMLIT ARAYÜZÜ
# =========================================================================

def main():
    # Sayfa Başlığı ve Yapılandırma
    st.set_page_config(page_title="Etik Danışman Chatbot", layout="wide")
    st.title("🛡️ Etik Danışman Chatbot (RAG)")
    st.caption("Bu yapay zeka, sadece 'etik_ilkeler.txt' dosyasındaki bilgilere dayanarak cevap verir.")

    # Oturum Durumu Başlatma
    if "messages" not in st.session_state:
        st.session_state.messages = []
        
    # API Kontrolü ve RAG Kurulumu
    if "rag_chain" not in st.session_state:
        if verify_gemini_api(GEMINI_KEY):
            st.session_state.rag_chain = setup_rag_system(GEMINI_KEY, TXT_PATH)
        else:
            st.stop()

    # Önceki Mesajları Göster
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Kullanıcıdan Girdi Al
    if prompt := st.chat_input("Etik ilkeler kılavuzuna bir soru sor..."):
        # Kullanıcı mesajını kaydet ve göster
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Chatbot yanıtını oluştur
        with st.chat_message("assistant"):
            try:
                # API çağrısı ve cevap üretimi
                response = st.session_state.rag_chain.invoke({"input": prompt})
                answer = response['answer']
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.error(f"❌ Bir hata oluştu: {e}")
                st.session_state.messages.append({"role": "assistant", "content": f"Hata oluştu: {e}"})

if __name__ == '__main__':
    main()