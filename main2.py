import secrets
from fastapi import FastAPI, Request, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from auth_manager import AuthManager

rag_system = None

def get_rag_system():
    """Intenta inicializar o retornar la instancia activa de RAG."""
    global rag_system
    if rag_system is None:
        try:
            from main import PersonalRAG
            rag_system = PersonalRAG()
            print("✅ RAG inicializado y listo.")
        except Exception as e:
            print(f"⚠️ Advertencia: No se pudo conectar con el motor RAG. Detalles: {e}")
            return None
    return rag_system

get_rag_system()

app = FastAPI(title="Tutor Académico RAG")

app.add_middleware(SessionMiddleware, secret_key=secrets.token_hex(16))

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(content=b"", media_type="image/x-icon")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

auth = AuthManager()

@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    user = request.session.get("user")
    if user:
        return RedirectResponse(url="/chat", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request=request, 
        name="login.html", 
        context={"error": None}
    )

@app.post("/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    user, msg = auth.authenticate(username, password)
    if not user:
        return templates.TemplateResponse(
            request=request, 
            name="login.html", 
            context={"error": msg}
        )
    
    request.session["user"] = user
    return RedirectResponse(url="/chat", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/chat", response_class=HTMLResponse)
def chat_page(request: Request):
    user = request.session.get("user")
    if not user:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    
    permissions = auth.get_permissions(user["role"])
    return templates.TemplateResponse(
        request=request, 
        name="chat.html", 
        context={
            "user": user, 
            "permissions": permissions
        }
    )

@app.post("/query")
async def query_rag(request: Request, prompt: str = Form(...)):
    user = request.session.get("user")
    if not user:
        raise HTTPException(status_code=401, detail="No autorizado")

    if not prompt.strip():
        return {"error": "La pregunta no puede estar vacía."}

    user_role = str(user.get("role", "")).strip().lower()
    is_admin = (user_role == "administrador")

    current_rag = get_rag_system()

    try:
        if current_rag is not None:
            response_object = current_rag.query(prompt)
            answer = str(response_object)
            
            sources = []
            if is_admin and hasattr(response_object, "source_nodes"):
                for node in response_object.source_nodes:
                    file_name = node.metadata.get("file_name", "Documento")
                    score = f"{round(node.score, 2)}" if getattr(node, "score", None) else "N/A"
                    sources.append(f"{file_name} (Relevancia: {score})")

        else:
            answer = f"Respuesta simulada para el rol [{user['role']}]: Has preguntado '{prompt}'."
            sources = ["doc_ejemplo.pdf (Relevancia: 0.95)"] if is_admin else []

        auth.log_event(
            user["username"], 
            "QUERY", 
            f"Consulta realizada con rol {user['role']}", 
            user.get("id")
        )

        return {
            "answer": answer,
            "sources": sources,
            "role": user["role"]
        }

    except Exception as e:
        return {"error": f"Error al procesar la consulta: {str(e)}"}