# Chat con le tue Cartelle (Azure Power) - Versione Semplificata

Questa applicazione Streamlit ti permette di chattare con i tuoi documenti locali utilizzando la tecnica **RAG (Retrieval-Augmented Generation)** e la potenza di Azure AI Foundry (Azure OpenAI).

## Architettura

L'applicazione utilizza:
- **Frontend:** [Streamlit](https://streamlit.io/) per l'interfaccia web locale.
- **Backend:** [Python](https://www.python.org/) e [LangChain](https://www.langchain.com/) per la logica di gestione dei documenti e l'interazione con l'AI.
- **AI:** [Azure OpenAI Service](https://azure.microsoft.com/en-us/products/cognitive-services/openai-service) per i modelli di chat (es. GPT-4o) e di embedding (es. `text-embedding-3-small`).

**Nota:** Questa versione è stata semplificata per garantire maggiore stabilità e si concentra esclusivamente sulla funzionalità RAG (chat con i documenti locali), rimuovendo la logica complessa dell'agente e l'integrazione con Bing Search.

## Prerequisiti

1.  **Python:** Installato sul tuo sistema (versione 3.9+ consigliata).
2.  **Chiavi API di Azure:**
    *   Endpoint e Chiave API di Azure OpenAI.
    *   Deployment di un modello di chat (es. GPT-4o) con il nome `gpt-4o`.
    *   Deployment di un modello di embedding (es. `text-embedding-3-small`) con il nome `text-embedding-3`.

## Installazione

1.  **Clona il repository:**
    \`\`\`bash
    git clone [URL del tuo repository GitHub]
    cd chat-cartelle-azure
    \`\`\`

2.  **Crea l'ambiente virtuale (consigliato):**
    \`\`\`bash
    python -m venv venv
    .\venv\Scripts\activate  # Su Windows
    \`\`\`

3.  **Installa le dipendenze:**
    \`\`\`bash
    pip install -r requirements.txt
    \`\`\`

4.  **Configura le variabili d'ambiente:**
    *   Copia il file di esempio e rinominalo in `.env`:
        \`\`\`bash
        copy .env.example .env
        \`\`\`
    *   Apri il file `.env` e inserisci le tue chiavi API e l'endpoint di Azure.

## Esecuzione su Windows 11

Per facilitare l'avvio e l'arresto, sono forniti due script batch.

### 1. Avvio dell'Applicazione

Esegui il file `start.bat`.

**Contenuto di \`start.bat\`:**
\`\`\`batch
@echo off
echo Avvio dell'applicazione Streamlit...
.\venv\Scripts\activate
streamlit run app.py
pause
\`\`\`

### 2. Arresto dell'Applicazione

L'applicazione si arresta semplicemente chiudendo la finestra del terminale che è stata aperta da `start.bat` o premendo `Ctrl+C` nel terminale stesso.

## Utilizzo

1.  **Avvia l'applicazione** (vedi sezione sopra). Si aprirà automaticamente nel tuo browser.
2.  **Configurazione:** Nella barra laterale, inserisci il percorso della cartella che contiene i documenti con cui vuoi chattare.
3.  **Indicizzazione:** Clicca sul pulsante **"Carica/Indicizza Documenti"**. L'applicazione leggerà i file, creerà gli embeddings e li salverà in un indice temporaneo.
4.  **Chat:** Una volta completata l'indicizzazione, puoi iniziare a fare domande. L'AI risponderà solo in base al contenuto dei tuoi documenti.
