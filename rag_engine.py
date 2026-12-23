import os
import shutil
import stat
import subprocess
import time
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma

load_dotenv()

CHROMA_DIR = "./chroma_db"
TEMP_REPO_DIR = "./temp_repo"
ALLOWED_EXTENSIONS = (".py", ".js", ".ts", ".java", ".cpp", ".md", ".txt", ".json", ".html", ".css")

def _remove_readonly(func, path, _):
    os.chmod(path, stat.S_IWRITE)
    func(path)

def clone_and_index_repo(repo_url: str) -> tuple[int, str]:
    if os.path.exists(TEMP_REPO_DIR):
        shutil.rmtree(TEMP_REPO_DIR, onerror=_remove_readonly)

    subprocess.run(["git", "clone", "--depth", "1", repo_url, TEMP_REPO_DIR], check=True)

    documents = []
    for root, dirs, files in os.walk(TEMP_REPO_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "venv", "__pycache__")]
        for file in files:
            if file.endswith(ALLOWED_EXTENSIONS):
                file_path = os.path.join(root, file)
                try:
                    loader = TextLoader(file_path, encoding="utf-8")
                    docs = loader.load()
                    for doc in docs:
                        doc.metadata["source"] = os.path.relpath(file_path, TEMP_REPO_DIR)
                    documents.extend(docs)
                except Exception:
                    continue

    splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=200)
    chunks = splitter.split_documents(documents)

    collection_name = f"repo_{int(time.time())}"
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
        collection_name=collection_name
    )

    return len(chunks), collection_name

def ask_codebase(question: str, collection_name: str) -> tuple[str, list]:
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectorstore = Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=embeddings,
        collection_name=collection_name
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    relevant_docs = retriever.invoke(question)

    context = "\n\n---\n\n".join(
        [f"File: {doc.metadata.get('source', 'Unknown')}\nContent:\n{doc.page_content}" for doc in relevant_docs]
    )

    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0.2)
    prompt = f"""You are a Senior Software Engineer helping a developer understand a codebase.
Answer the question using ONLY the provided codebase context. Always cite the exact file names where you found the logic.
If the answer is not in the context, say "I couldn't find that in the indexed files."

Context:
{context}

Question: {question}
Answer:"""

    response = llm.invoke(prompt)

    # Safely convert Gemini's response into a plain string (handles list or str)
    content = response.content
    if isinstance(content, list):
        answer_text = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )
    else:
        answer_text = str(content)

    sources = list({doc.metadata.get("source", "Unknown") for doc in relevant_docs})
    return answer_text, sources
