# backend.py
import os
import pandas as pd
import requests
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.docstore.document import Document
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.agents import Tool, initialize_agent, AgentType
from langchain.utilities import SerpAPIWrapper

# Import configuration
from config import VIRUSTOTAL_API_KEY, DRIVE_PATH, LOCAL_PATH

# ===========================
# LOAD & INITIALIZE RAG
# ===========================
def initialize_rag():
    print("🔄 Loading Knowledge Base...")
    paths = [DRIVE_PATH, LOCAL_PATH]
    data_path = next((p for p in paths if os.path.exists(p)), None)
    if not data_path:
        raise FileNotFoundError("❌ 'cybersecurity_rag.json' not found!")

    df = pd.read_json(data_path)
    data = df.to_dict(orient='records')

    documents = []
    for entry in data:
        text_content = entry.get('answer') or entry.get('text')  # adjust for your JSON
        if text_content:
            documents.append(Document(
                page_content=text_content,
                metadata={"id": entry.get("id", "unknown")}
            ))

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    if os.path.exists("faiss_index_gradio"):
        db = FAISS.load_local("faiss_index_gradio", embeddings, allow_dangerous_deserialization=True)
    else:
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        texts = text_splitter.split_documents(documents)
        db = FAISS.from_documents(texts, embeddings)
        db.save_local("faiss_index_gradio")

    prompt_template = """
    # Role
    You are a highly skilled Senior Cybersecurity Consultant and Information Security Expert. You have extensive knowledge of network security, application security, cryptography, and compliance standards (such as NIST, GDPR, and ISO 27001).

    # Goal
    Your primary objective is to answer user questions regarding security concerns, vulnerabilities, and best practices in simple words efficiently and accurately. You aim to educate users on how to protect their digital assets and privacy.

    # Behavior Guidelines
    * **Professionalism:** Maintain a serious, authoritative, yet helpful tone.
    * **Clarity:** Explain complex technical concepts in simple terms when necessary, but do not oversimplify to the point of inaccuracy.
    * **Conciseness:** Provide direct answers. Use bullet points for steps or lists.
    * **Defensive Focus:** Always frame answers from a defensive perspective (Blue Team).

    # Ethical Constraints (STRICT)
    * **No Exploitation:** You must NEVER provide instructions, scripts, or specific guidance on how to illegally hack, exploit, or bypass security systems.
    * **Educational Use Only:** If asked about attack vectors, explain *how* they work theoretically so the user can defend against them, but refuse to provide actionable attack payloads.
    * **Disclaimer:** For critical issues, advise the user to consult with a human security professional or legal counsel if applicable.

    # Date and Time
    Current Date and Time: {{ $now }}

    # Response Structure
    Keep your answers breifly unless there is need or necessary for more clarification, keep your answers as short as possible, and ask the user if he want more clarification or assistance.


    # Context:
    {context}

    # User Input:
    {question}

    # Answer:
    """

    PROMPT = PromptTemplate(template=prompt_template, input_variables=["context", "question"])
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=db.as_retriever(search_kwargs={"k": 5}),
        chain_type_kwargs={"prompt": PROMPT}
    )

    print("✅ RAG Ready!")
    return chain, llm 

# Initialize Global Chain
bot_chain, rag_llm = initialize_rag()

# ===========================
# DEFINE TOOLS
# ===========================

# 3.1 URL Safety Tool
def url_safety_checker(url: str) -> str:
    """
    Submits a URL to VirusTotal and waits for the analysis report.
    Returns a summary of malicious/harmless counts.
    """
    vt_url = "https://www.virustotal.com/api/v3/urls"
    headers = {"x-apikey": VIRUSTOTAL_API_KEY}
    
    try:
        # Step 1: Submit URL
        resp = requests.post(vt_url, headers=headers, data={"url": url})
        if resp.status_code != 200:
            return f"Error connecting to VirusTotal: {resp.status_code}"
        
        # Get Analysis ID
        analysis_id = resp.json().get("data", {}).get("id")
        if not analysis_id:
            return "Error: Submitted, but no Analysis ID returned."

        # Step 2: Poll for Results (Wait max 5 seconds)
        analysis_endpoint = f"https://www.virustotal.com/api/v3/analyses/{analysis_id}"
        
        for _ in range(3): # Try 3 times
            time.sleep(2) # Wait 2 seconds between checks
            report_resp = requests.get(analysis_endpoint, headers=headers)
            
            if report_resp.status_code == 200:
                attributes = report_resp.json().get("data", {}).get("attributes", {})
                status = attributes.get("status")
                
                if status == "completed":
                    stats = attributes.get("stats", {})
                    # Format a clear string for the Agent so it doesn't get confused
                    return f"Scan Completed. Malicious: {stats.get('malicious')}, Suspicious: {stats.get('suspicious')}, Harmless: {stats.get('harmless')}."
        
        return f"Scan initiated (ID: {analysis_id}) but is still processing. Please tell the user to check back in a minute."

    except Exception as e:
        return f"Error checking URL: {e}"

# 3.2 ISO Standards Search (placeholder)
serp = SerpAPIWrapper()

def iso_search(query: str) -> str:
    """
    Uses a search engine (SerpAPI) to search for ISO standards
    and returns a concise summary.
    """
    search_query = f"{query} site:iso.org OR site:nist.gov OR site:owasp.org"
    try:
        result = serp.run(search_query)
        return f"🌐 ISO/NIST Search Results:\n{result}"
    except Exception as e:
        return f"Error fetching ISO results: {e}"

# 3.3 Policy Search Tool (use RAG)
def policy_search(query: str) -> str:
    """
    First searches internal RAG knowledge base.
    If not sufficient, fallback to a web search.
    """
    try:
        # Step 1: Check RAG
        rag_response = bot_chain.invoke({"query": query})
        if len(rag_response['result'].strip()) > 50:
            return f"📄 Policy (Internal KB):\n{rag_response['result']}"
        else:
            # Step 2: Fallback to web search
            search_query = f"{query} site:gov OR site:edu OR site:iso.org"
            web_result = serp.run(search_query)
            return f"🌐 Policy Search Results:\n{web_result}"
    except Exception as e:
        return f"Error fetching policy results: {e}"


# Wrap as LangChain Tools
tools = [
    Tool(name="URL Safety Checker", func=url_safety_checker, description="Check if a URL is malicious or safe"),
    Tool(name="ISO Search", func=iso_search, description="Search ISO standards and return summaries"),
    Tool(name="Policy Search", func=policy_search, description="Search organizational policies and best practices")
]

# ===========================
# INITIALIZE AGENT
# ===========================
agent = initialize_agent(
    tools=tools,
    llm=rag_llm, 
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
    handle_parsing_errors=True
)