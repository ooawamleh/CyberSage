# 🛡️ CyberSage – AI Cybersecurity Consultant

**CyberSage** is an AI-powered cybersecurity assistant designed to provide **defensive guidance, policy search, ISO standards reference, and URL safety checks**. It combines **Retrieval-Augmented Generation (RAG)**, LangChain agents, and external tools to answer questions, educate users, and help organizations follow best security practices.

It’s built as a **Gradio interface**, allowing users to interact with a professional AI consultant in real time.

---

## 🚀 Key Features

* **RAG-Powered Knowledge Base:** Loads internal cybersecurity documentation for accurate answers.
* **Dual Knowledge Access:** Retrieves information from both **internal KB** and **web search fallback** (ISO/NIST/OWASP).
* **URL Safety Check:** Checks URLs for malicious activity via **VirusTotal API**.
* **ISO & Policy Lookup:** Summarizes standards and organizational policies.
* **Defensive AI Agent:** Blue Team perspective; educational only.
* **Interactive Gradio Chat:** User-friendly interface for asking questions and reviewing guidance.
* **Contextual Conversation:** Maintains chat history to provide relevant, coherent responses.

---

## 🛠️ Tech Stack

* **Python 3.8+**
* **LangChain** – Agents, RAG, PromptTemplate, and embeddings
* **FAISS** – Local vector store for retrieval
* **HuggingFace Embeddings** – Semantic search
* **Gradio** – Interactive chat interface
* **Google Generative AI** – LLM model backend
* **SerpAPI** – Web search fallback
* **VirusTotal API** – URL scanning

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/CyberSage.git
cd CyberSage
```

### 2. Create a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the root directory with your API keys:

```dotenv
GOOGLE_API_KEY=your-google-api-key
SERPAPI_API_KEY=your-serpapi-key
VIRUSTOTAL_API_KEY=your-virustotal-key
```

---

## 🏃‍♂️ Running SecuNaut

```bash
python main.py
```

* Opens a Gradio interface in your browser.
* Shareable link is available if `share=True` is set.

---

## 📚 API / Agent Capabilities

### 1. Chat

Ask questions about cybersecurity, policies, or ISO standards.
The agent will provide a **Blue Team, educational perspective**.

### 2. URL Safety Checker

Checks a URL for malicious/suspicious activity.
**Example:**

```text
Check if https://malicious.com is safe
```

### 3. ISO Standards Search

Search ISO/NIST/OWASP standards and summarize them.
**Example:**

```text
What are the ISO 27001 requirements for access control?
```

### 4. Policy Search

Retrieve organizational policies and best practices.
Falls back to web search if internal knowledge base has insufficient info.

---

## 📂 Project Structure

```plaintext
├── main.py                   # Main AI agent and Gradio interface
├── cybersecurity_rag.json    # Knowledge base
├── faiss_index_gradio        # Vector index (auto-generated)
├── requirements.txt          # Python dependencies
├── .env                      # API keys (hidden)
└── README.md                 # Project documentation
```

---

## ⚠️ Usage Notes

* **Educational Only:** The AI **will not provide offensive hacking instructions**.
* **Blue Team Focus:** Answers are defensive, advisory, and aligned with security best practices.
* **Privacy:** Do not send sensitive credentials or private URLs.

---

## 📝 License

This project is open-source under the **MIT License**.
