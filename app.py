import streamlit as st
import os
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA

# Carica le variabili d'ambiente dal file .env
load_dotenv()

# --- Configurazione Azure ---
# Le variabili d'ambiente devono essere impostate nel file .env:
# AZURE_OPENAI_ENDPOINT="<Il tuo endpoint Azure OpenAI>"
# AZURE_OPENAI_API_KEY="<La tua chiave Azure OpenAI>"
# AZURE_OPENAI_API_VERSION="2024-02-15-preview" # o la versione che stai usando

# Assicurati che le variabili d'ambiente necessarie per LangChain siano impostate
os.environ["AZURE_OPENAI_API_KEY"] = os.getenv("AZURE_OPENAI_API_KEY")
os.environ["AZURE_OPENAI_ENDPOINT"] = os.getenv("AZURE_OPENAI_ENDPOINT")
os.environ["AZURE_OPENAI_API_VERSION"] = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

# --- Funzioni di Supporto ---

def load_and_index_documents(folder_path, use_subfolders):
    """Carica i documenti dalla cartella e crea un indice vettoriale FAISS."""
    st.info(f"Caricamento documenti da: {folder_path}")
    
    # Usiamo un glob generico per includere diversi tipi di file comuni
    if use_subfolders:
        # **/*.* per includere tutti i file ricorsivamente
        loader = DirectoryLoader(folder_path, glob="**/*.*", silent_errors=True, show_progress=True)
    else:
        # *.* per includere solo i file nella root
        loader = DirectoryLoader(folder_path, glob="*.*", silent_errors=True, show_progress=True)

    try:
        docs = loader.load()
    except Exception as e:
        st.error(f"Errore durante il caricamento dei documenti: {e}")
        return None

    if not docs:
        st.warning("Nessun documento trovato o caricato. Controlla il percorso e i permessi.")
        return None

    # Suddivisione del testo in chunk
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(docs)
    
    st.info(f"Trovati {len(docs)} documenti, suddivisi in {len(texts)} chunk.")

    # Creazione Indice usando Azure Embeddings
    try:
        embeddings = AzureOpenAIEmbeddings(
            azure_deployment="text-embedding-3", # Nome del deployment del modello di embedding su Azure
            openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"]
        )
        vectorstore = FAISS.from_documents(texts, embeddings)
        st.session_state["retriever"] = vectorstore.as_retriever()
        st.success(f"Indicizzati {len(texts)} chunk di testo!")
        return True
    except Exception as e:
        st.error(f"Errore durante la creazione degli embeddings o del vector store: {e}")
        st.error("Assicurati che le variabili d'ambiente di Azure siano configurate correttamente e che il deployment 'text-embedding-3' esista.")
        return False

# --- Interfaccia Streamlit ---

st.set_page_config(page_title="Chatta con le tue Cartelle (Azure Power)", layout="wide")
st.title("🤖 Chatta con le tue Cartelle (Azure Power)")
st.markdown("---")

# 1. Configurazione Interfaccia
with st.sidebar:
    st.header("Configurazione")
    folder_path = st.text_input("Inserisci percorso cartella (es: C:\\Users\\NomeUtente\\Documenti):", 
                                value=st.session_state.get("folder_path", "C:\\Temp\\Documenti"))
    st.session_state["folder_path"] = folder_path
    
    use_subfolders = st.checkbox("Includi sottocartelle", 
                                 value=st.session_state.get("use_subfolders", True))
    st.session_state["use_subfolders"] = use_subfolders
    
    # Rimuoviamo l'opzione di ricerca web per semplificare
    # enable_web = st.checkbox("Abilita Ricerca Web (richiede Bing API Key)", 
    #                          value=st.session_state.get("enable_web", False))
    # st.session_state["enable_web"] = enable_web
    
    if st.button("Carica/Indicizza Documenti"):
        if folder_path and os.path.exists(folder_path):
            load_and_index_documents(folder_path, use_subfolders)
        else:
            st.error("Percorso cartella non valido o inesistente.")

st.markdown("---")

# 2. Chat e Logica RAG
if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "Ciao! Inserisci il percorso di una cartella e clicca 'Carica/Indicizza Documenti' per iniziare a chattare con i tuoi file."}]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if query := st.chat_input("Fai una domanda sui tuoi documenti..."):
    st.session_state.messages.append({"role": "user", "content": query})
    st.chat_message("user").write(query)

    if "retriever" not in st.session_state:
        st.error("Per favore, carica e indicizza i documenti prima di fare una domanda.")
    else:
        with st.spinner("Sto pensando..."):
            try:
                # Inizializzazione LLM
                llm = AzureChatOpenAI(
                    azure_deployment="gpt-4o", # Nome del deployment del modello di chat su Azure
                    temperature=0,
                    openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"]
                )

                # Creazione della catena RAG (RetrievalQA)
                qa_chain = RetrievalQA.from_chain_type(
                    llm=llm,
                    chain_type="stuff",
                    retriever=st.session_state["retriever"],
                    return_source_documents=True # Opzionale: per mostrare i documenti sorgente
                )
                
                # Esecuzione della catena
                response = qa_chain.invoke({"query": query})
                response_text = response["result"]
                
                # Aggiunta dei documenti sorgente alla risposta
                if response.get("source_documents"):
                    sources = "\n\n**Documenti Sorgente:**\n"
                    for doc in response["source_documents"]:
                        sources += f"- `{doc.metadata.get('source', 'Sconosciuto')}`\n"
                    response_text += sources

                st.session_state.messages.append({"role": "assistant", "content": response_text})
                st.chat_message("assistant").write(response_text)

            except Exception as e:
                st.error(f"Si è verificato un errore durante l'esecuzione della catena RAG: {e}")
                st.error("Controlla la configurazione di Azure OpenAI.")
                st.session_state.messages.append({"role": "assistant", "content": "Mi scuso, si è verificato un errore. Per favore, controlla la configurazione nel file `.env` e riprova."})
                st.chat_message("assistant").write("Mi scuso, si è verificato un errore. Per favore, controlla la configurazione nel file `.env` e riprova.")
