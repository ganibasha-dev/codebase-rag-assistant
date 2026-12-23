# 💻 Codebase & Documentation RAG Assistant

An AI-powered developer assistant that clones any public GitHub repository, indexes its source code and documentation into a local vector database, and answers technical questions with exact file citations.

## 🚀 Real-World Problem Solved
Onboarding onto an unfamiliar codebase or navigating large open-source repositories takes hours of manual file searching. This tool acts as a senior engineer pair-programmer—allowing developers to query architecture, functions, and setup steps in plain English while strictly grounding answers in the actual source files to prevent AI hallucinations.

## 🏗️ Architecture & RAG Pipeline
```text
GitHub Repo URL ──► Shallow Git Clone ──► Recursive Text Chunking ──► Gemini Embeddings (gemini-embedding-001)
                                                                                 │
User Question ◄── Grounded Answer + Citations ◄── Gemini 3.5 Flash-Lite ◄── ChromaDB Vector Search (Top-K)
```

## 🛠️ Tech Stack
* **Frontend UI:** Streamlit
* **Orchestration:** LangChain
* **LLM & Embeddings:** Google Gemini API (`gemini-3.5-flash-lite` & `gemini-embedding-001`)
* **Vector Database:** ChromaDB (local persistent storage with isolated per-repo collections)
* **Language:** Python 3

## ⚙️ How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd codebase-rag-assistant
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your environment variable:**
   Create a `.env` file in the root directory and add your free [Google AI Studio](https://google.com) API key:
   ```env
   GEMINI_API_KEY="your_api_key_here"
   ```

5. **Run the application:**
   ```bash
   streamlit run app.py
   ```
