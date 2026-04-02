# 🧠 Enterprise Text-to-SQL Chatbot (Ollama + Streamlit)

A production-ready Text-to-SQL chatbot that allows non-technical users
to query a database using plain English.

## 🚀 Features

-   Natural Language → SQL
-   Uses Ollama (local LLM)
-   Smart SQL generation
-   SQL safety layer
-   Context memory (FAISS)
-   Result explanation
-   Streamlit UI

## ⚙️ Setup

``` bash
pip install -r requirements.txt
ollama pull mistral
ollama pull nomic-embed-text
python db_setup.py
streamlit run app.py
```

## 🧪 Example Queries

-   Which customers spent the most money?
-   Which product is sold the most?
-   What is total revenue per city?

## 🛠️ Tech Stack

-   Python
-   SQLite
-   Ollama
-   FAISS
-   Streamlit

## 📄 License

MIT
