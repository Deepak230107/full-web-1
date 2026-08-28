from database import get_connection
from langchain_ollama import ChatOllama
import re

# ==========================================
# OLLAMA MODEL
# ==========================================

llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


def clean_response(text):

    text = re.sub(r'[*#_`~]', '', text)

    text = re.sub(
        r'[^\w\s.,!?():;\'"-]',
        '',
        text
    )

    text = re.sub(
        r'\s+',
        ' ',
        text
    )

    return text.strip()

# ==========================================
# GET ALL CHUNKS FROM MYSQL
# ==========================================

def get_all_chunks():

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, document_id, chunk_index, content
        FROM chunks
    """)

    chunks = cursor.fetchall()

    cursor.close()
    connection.close()

    return chunks


# ==========================================
# FIND RELEVANT CHUNKS
# ==========================================

def retrieve_chunks(question):

    chunks = get_all_chunks()

    question_words = set(
        question.lower().split()
    )

    results = []

    for chunk in chunks:

        content = chunk["content"].lower()

        score = 0

        for word in question_words:

            if len(word) < 3:
                continue

            if word in content:
                score += 1

        if score > 0:

            results.append({
                "score": score,
                "content": chunk["content"],
                "chunk_id": chunk["id"]
            })


    # Highest score first

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )


    # Top 3 chunks

    return results[:3]


# ==========================================
# GENERATE AI ANSWER
# ==========================================

def generate_answer(question):

    results = retrieve_chunks(question)

    if not results:
        return "I don't know based on the provided data."

    context = "\n\n".join(
        result["content"]
        for result in results
    )

    prompt = f"""
You are a helpful chatbot.

Answer the user's question using ONLY
the information provided in the context.

Do not use your own knowledge.

If the answer is not present in the context,
say:

I don't know based on the provided data.

Context:
{context}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)

    answer = clean_response(response.content)

    return answer