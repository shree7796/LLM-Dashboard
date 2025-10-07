# # ragapp/views.py
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
# from langchain_community.vectorstores import FAISS
# from langchain_openai import OpenAIEmbeddings
# from langchain.chains import RetrievalQA
# from langchain.prompts import PromptTemplate
# from core.llm_loader import load_llm   # same as your FastAPI loader
# from langchain_community.vectorstores import FAISS
# from langchain_huggingface import HuggingFaceEmbeddings

# embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
# db = FAISS.load_local("schema_index", embeddings, allow_dangerous_deserialization=True)
# retriever = db.as_retriever()


# # Load LLM
# llm = load_llm(model_type="groq", model_name="llama3-8b-8192")

# prompt = PromptTemplate(
#     input_variables=["context", "question"],
#     template="""
# You are an assistant with knowledge of a database schema.

# Context:
# {context}

# Question:
# {question}

# Answer with relevant schema tables, relations, and columns.
# """
# )

# qa_chain = RetrievalQA.from_chain_type(
#     llm=llm,
#     retriever=retriever,
#     return_source_documents=True,
#     chain_type_kwargs={"prompt": prompt}
# )

# @api_view(["POST"])
# def ask_question(request):
#     question = request.data.get("question", "")
#     if not question:
#         return Response({"error": "Question is required"}, status=status.HTTP_400_BAD_REQUEST)

#     result = qa_chain.invoke({"query": question})
#     reply = result["result"].replace("\\n", " ").replace("\n", " ")

#     return Response({
#         "reply": reply,
#         "sources": [doc.page_content for doc in result["source_documents"]]
#     })


# ragapp/query_tester.py
from langchain_community.vectorstores import FAISS
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from langchain_huggingface import HuggingFaceEmbeddings
from core.llm_loader import load_llm

# Load embeddings + FAISS index
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
db = FAISS.load_local("schema_index", embeddings, allow_dangerous_deserialization=True)
retriever = db.as_retriever()

# Load LLM
llm = load_llm(model_type="groq", model_name="llama3-8b-8192")

# Prompt
prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="""
You are an assistant that generates SQL queries based on the given database schema.

Schema Context:
{context}

User Question:
{question}

Guidelines for your answer:
- Always ground your SQL query in the schema context provided.
- Use the correct table and column names exactly as in the schema.
- Prefer simple, efficient SQL that works on SQLite.
- If the question cannot be answered with the schema, reply with: "Not possible with given schema."

Output format:
- SQL Query: (the full SQL query)

Now provide the SQL query:
"""
)



# Build QA chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=retriever,
    return_source_documents=True,
    chain_type_kwargs={"prompt": prompt}
)

def test_question(question: str):
    """Call this function to test schema Q&A without API"""
    result = qa_chain.invoke({"query": question})
    reply = result["result"].replace("\\n", " ").replace("\n", " ")

    return {
        "reply": reply,
        "sources": [doc.page_content for doc in result["source_documents"]]
    }


def call_llm(prompt: str) -> str:
    """
    Call the LLM directly with a plain prompt (no retrieval).
    Useful for tasks like visualization recommendations, 
    or chart generation.
    """
    response = llm.invoke(prompt)
    if hasattr(response, "content"):  # Chat model
        return response.content
    return str(response)