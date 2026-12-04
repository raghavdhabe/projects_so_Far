import pinecone
from pinecone import Pinecone,ServerlessSpec
from langchain_pinecone import PineconeVectorStore
import os
from langchain_core.documents import Document
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings

def init_vector_db(index_name: str="arxiv-papers-2"):
    global indexName
    indexName = index_name
    load_dotenv()
    #Initialize
    api_key = os.getenv("PINECONE_API_KEY")
    region = os.getenv("PINECONE_ENV")
    pc = Pinecone(api_key = api_key)
    if index_name in pc.list_indexes().names():
        pc.delete_index(index_name)

    pc.create_index(
        name = index_name,
        dimension = 384,
        metric = "cosine",
        spec = ServerlessSpec(cloud='aws',region='us-east-1')
    ) 
    index = pc.Index(index_name)

def embed(docs: list[Document]):
    #Create embedding model
    embedding_model = HuggingFaceEmbeddings(
        model_name="BAAI/bge-small-en-v1.5",#this is the default model used, just wrote the parameter here to make it explicitly known
        #also, this embedding model embeds vectors to dimension 384. thats why we kept the dimensions of the vector db as 384 too earlier
        encode_kwargs={"normalize_embeddings": True} # Written explicitly just to remember the functionality. It normalizes the vectors after applying cosine similarity
    )

    # connects to the index AND adds the documents in one go
    vectorstore = PineconeVectorStore.from_documents(
        documents=docs,
        index_name=indexName, 
        embedding=embedding_model, 
    )
     
    return vectorstore
