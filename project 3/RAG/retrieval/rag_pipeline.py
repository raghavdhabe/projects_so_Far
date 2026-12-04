#Implement RAG pipeline

# User query rewriting actually HURT the performance more than I expected.


#what to do now:
# also figure out how to access the .env file, if i save it inside new_RAG

# we will only process 1 research paper at a time, so, we will use the same name index, and same vector db each time, store diff pdfs

# i mean, yes, docling was accurate, but, how did chatgpt and gemini train their models to be so quick? or are they NOT quick, 
# and the actual accurate analysis ones take time, like i do for my use with docling? Just a qn, dont change implementations

#lastly, figure out how to takein a pdf from the web, and upload it into the "papers" folder here, and then work on it ig.
from langchain_core.documents import Document
from chunking.chunking import extract_section_aware_documents
from vector_db.vector_db import init_vector_db, embed
from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model

#pdf path
paper_name = "AttentionIsAllYouNeed.pdf"
folder_path = "./papers/"
path = os.path.join(folder_path,paper_name) # change this later

global vectorstore
vectorstore = None

#diff functions for uploading pdf, and asking queries.
def uploadPdf(path:str=path,index_name:str = "arxiv-papers-2"):
    global vectorstore
    #chunking
    docs = extract_section_aware_documents(path)
    #vector db
    init_vector_db(index_name)
    vectorstore = embed(docs)

load_dotenv()
api_key = os.environ.get("GROQ_API_KEY")
llm = init_chat_model("llama-3.1-8b-instant", model_provider="groq")

def ask_rag_pipeline(query: str, top_n: int = 4):
    if vectorstore is None:
        return "Please upload a PDF first"
    retrieved_docs = vectorstore.similarity_search(query,k=top_n)
    if not retrieved_docs:
        return "No similar context found"
    #Buidling the Prompt
    context = "\n\n".join([doc.page_content for doc in retrieved_docs])
    prompt = f"""You are a helpful assistant. Use the context to answer the question.(PS do not mention that you used any context in your answer, just answer)
Context:
{context}

Question:
{query}

Answer:"""
    response = llm.invoke(prompt).content
    return response
