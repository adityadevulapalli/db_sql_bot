from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel
import requests
from agent_secure import SecureAgent

app = FastAPI()
agent = SecureAgent()

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral"


class Query(BaseModel):
    question: str


def stream_llm(prompt: str):
    res = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": True
    }, stream=True)

    for line in res.iter_lines():
        if line:
            yield line.decode()


@app.post("/ask")
def ask(q: Query):
    return agent.ask(q.question)


@app.post("/stream")
def stream(q: Query):
    prompt = f"Answer user question naturally: {q.question}"
    return StreamingResponse(stream_llm(prompt), media_type="text/plain")


@app.get("/", response_class=HTMLResponse)
def ui():
    return """
    <html>
    <body>
    <h2>Enterprise Text-to-SQL Chat</h2>

    <div id="chat"></div>

    <input id="q" style="width:400px"/>
    <button onclick="ask()">Ask</button>

    <script>
    let history = [];

    function add(msg){
        let div = document.getElementById("chat");
        div.innerHTML += "<p>"+msg+"</p>";
    }

    async function ask(){
        let q = document.getElementById("q").value;
        add("<b>You:</b> "+q);

        let res = await fetch("/ask", {
            method:"POST",
            headers:{"Content-Type":"application/json"},
            body: JSON.stringify({question:q})
        });

        let data = await res.json();

        add("<b>SQL:</b> "+data.sql);
        add("<b>Result:</b> "+JSON.stringify(data.result));

        history.push({q, data});
    }
    </script>

    </body>
    </html>
    """