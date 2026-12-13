from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
import json
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import FileResponse, JSONResponse

BASE = Path(__file__).resolve().parent
MODELOS = json.loads((BASE / "modelos.json").read_text(encoding="utf-8"))
mcp = FastMCP("VIOLENCE - Biblioteca de modelos", stateless_http=True, json_response=True, host="0.0.0.0")
Tipo = Literal["termo_de_declaracao", "dinamica_dos_fatos", "oficio", "informacao_policial", "quesitos_periciais", "email_institucional", "revisao_documental"]
RO = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)

@mcp.tool(annotations=RO)
def listar_modelos() -> dict:
    """Lista tipos de modelos documentais em branco. Somente leitura de catálogo estático; não grava, transmite a terceiros ou altera dados."""
    return {k: v["titulo"] for k, v in MODELOS.items()}

@mcp.tool(annotations=RO)
def consultar_modelo(tipo: Tipo) -> dict:
    """Retorna modelo vazio e checklist do tipo escolhido. Não envie relatos, identificadores ou dados pessoais. Somente lê o catálogo local; não grava, transmite a terceiros nem altera dados."""
    return {**MODELOS[tipo], "aviso": "Minuta genérica. Adapte no ChatGPT apenas com dados autorizados e revisão humana."}

async def pagina(request):
    nomes = {"/": "index.html", "/suporte": "suporte.html", "/privacidade": "privacidade.html", "/termos": "termos.html", "/style.css": "style.css"}
    return FileResponse(BASE / "site" / nomes[request.url.path], headers={"X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Content-Security-Policy": "default-src 'self'; style-src 'self'; frame-ancestors 'none'"})

async def health(request):
    return JSONResponse({"status": "ok"})

@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield

app = Starlette(routes=[*[Route(path, pagina) for path in ["/", "/suporte", "/privacidade", "/termos", "/style.css"]], Route("/health", health), Mount("/", app=mcp.streamable_http_app())], lifespan=lifespan)
