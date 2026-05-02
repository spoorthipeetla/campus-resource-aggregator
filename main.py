from fastapi import FastAPI, File, UploadFile, Form
import shutil
import os
import sqlite3

app = FastAPI()

os.makedirs("uploaded_files", exist_ok=True)

@app.get("/")
def read_root():
    return {"message": "Campus Aggregator is ready for data!"}

@app.post("/upload/")
async def upload_document(
    subject: str = Form(...),
    semester: int = Form(...),
    file: UploadFile = File(...)
):
    # 1. Save the file to the folder (The logic you already know)
    file_location = f"uploaded_files/{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 2. Save the metadata to the Database
    connection = sqlite3.connect("campus.db")
    cursor = connection.cursor()

    # We use ? as placeholders to prevent "SQL Injection" (a type of hacking)
    cursor.execute(
        "INSERT INTO documents (filename, subject, semester) VALUES (?, ?, ?)",
        (file.filename, subject, semester)
    )

    connection.commit()
    connection.close()

    return {
        "status": "Success",
        "saved_as": file.filename,
        "recorded_for": f"Semester {semester}, Subject: {subject}"
    }

@app.get("/search/{sem}")
def search_by_semester(sem: int):
    # 1. Connect to the database
    connection = sqlite3.connect("campus.db")
    # This line is a 'Pro Tip': it makes the results look like a
    # Dictionary (Key: Value) instead of a plain list of words.
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    # 2. Ask the database for matching rows
    cursor.execute("SELECT * FROM documents WHERE semester = ?", (sem,))
    results = cursor.fetchall()

    connection.close()

    # 3. Return the results to the user
    return {"semester": sem, "files_found": results}

from fastapi.responses import FileResponse

@app.get("/download/{filename}")
def download_file(filename: str):
    # 1. Define the path where the file is stored
    file_path = f"uploaded_files/{filename}"

    # 2. Check if the file actually exists before trying to send it
    if os.path.exists(file_path):
        return FileResponse(path=file_path, filename=filename)

    # 3. If it's not there, tell the user it's missing
    return {"error": "File not found on the server."}

import os

@app.delete("/delete/{doc_id}")
def delete_document(doc_id: int):
    # 1. Connect and find the filename before we delete the record
    connection = sqlite3.connect("campus.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("SELECT filename FROM documents WHERE id = ?", (doc_id,))
    row = cursor.fetchone()

    if row:
        filename = row["filename"]
        file_path = f"uploaded_files/{filename}"

        # 2. Delete the record from the database
        cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        connection.commit()

        # 3. Physically remove the file from the folder
        if os.path.exists(file_path):
            os.remove(file_path)

        connection.close()
        return {"status": "Success", "message": f"Document {doc_id} and its file deleted."}

    connection.close()
    return {"error": "Document ID not found."}