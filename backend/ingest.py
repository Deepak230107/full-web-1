import os
import mysql.connector

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# 1. CONNECT TO MYSQL
# ==========================================

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Deepak@2007",
    database="chatbot_db"
)

cursor = connection.cursor()

print("MySQL connected successfully!")


# ==========================================
# 2. PDF DATA FOLDER
# ==========================================

data_folder = "../data"


# ==========================================
# 3. TEXT CHUNKER
# ==========================================

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)


# ==========================================
# 4. READ PDF FILES
# ==========================================

for filename in os.listdir(data_folder):

    # Only process PDF files
    if not filename.lower().endswith(".pdf"):
        continue

    file_path = os.path.join(
        data_folder,
        filename
    )

    print("\n==============================")
    print("Reading:", filename)
    print("==============================")


    # ======================================
    # 5. READ PDF
    # ======================================

    reader = PdfReader(file_path)

    full_text = ""

    for page in reader.pages:

        text = page.extract_text()

        if text:
            full_text += text + "\n"


    print(
        "Characters extracted:",
        len(full_text)
    )


    # ======================================
    # 6. INSERT DOCUMENT INTO MYSQL
    # ======================================

    cursor.execute(
        """
        INSERT INTO documents
        (filename, content)
        VALUES (%s, %s)
        """,
        (filename, full_text)
    )

    document_id = cursor.lastrowid


    # ======================================
    # 7. SPLIT INTO SMALL CHUNKS
    # ======================================

    chunks = splitter.split_text(full_text)

    print(
        "Chunks created:",
        len(chunks)
    )


    # ======================================
    # 8. INSERT CHUNKS INTO MYSQL
    # ======================================

    for index, chunk in enumerate(chunks):

        cursor.execute(
            """
            INSERT INTO chunks
            (document_id, chunk_index, content)
            VALUES (%s, %s, %s)
            """,
            (
                document_id,
                index,
                chunk
            )
        )


# ==========================================
# 9. SAVE CHANGES
# ==========================================

connection.commit()


# ==========================================
# 10. CLOSE MYSQL
# ==========================================

cursor.close()
connection.close()


print("\n================================")
print("ALL PDF FILES PROCESSED!")
print("================================")