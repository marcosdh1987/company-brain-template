"""Single-process MCP, management UI and scheduler for a trusted local host."""
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime
import logging
import os
from pathlib import Path
import secrets

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route

import brain_runtime as brain
from brain_workers import Blocked, UTC, instance

WEB = Path(__file__).resolve().parents[1] / "runtime/web"


def create_app(workers, admin, reader):
    if len(admin) < 32 or len(reader) < 32 or admin == reader:
        raise ValueError("Provide two separate random tokens, each at least 32 characters")
    mcp = brain.server(workers.root, workers.unit, workers.revision, workers.source, http=True)
    transport = mcp.streamable_http_app()

    async def loop():
        while True:
            try:
                await run_in_threadpool(workers.tick, datetime.now(UTC))
            except Exception:
                logging.error("Scheduler tick failed. Check state volume and configuration.")
            await asyncio.sleep(10)

    @asynccontextmanager
    async def lifespan(app):
        async with mcp.session_manager.run():
            task = asyncio.create_task(loop())
            try:
                yield
            finally:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

    async def asset(request):
        name = request.url.path[1:] or "index.html"
        return FileResponse(WEB / name, headers={
            "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            "X-Content-Type-Options": "nosniff", "Cache-Control": "no-store",
        })

    async def health(request):
        return JSONResponse({"ok": True})

    async def status(request):
        return JSONResponse(await run_in_threadpool(workers.status), headers={"Cache-Control": "no-store"})

    async def control(request):
        job = request.path_params["job"]
        try:
            if request.path_params["action"] == "run":
                result = await run_in_threadpool(workers.execute, job, datetime.now(UTC))
                return JSONResponse(result)
            if request.path_params["action"] == "schedule":
                data = await request.json()
                await run_in_threadpool(workers.configure, job, data)
                return JSONResponse({"ok": True})
            raise Blocked("Acción desconocida.")
        except Blocked as exc:
            return JSONResponse({"error": str(exc)}, status_code=409)
        except (ValueError, TypeError, KeyError):
            return JSONResponse({"error": "Revisá la solicitud o la configuración."}, status_code=400)

    public = ("/", "/panel.css", "/panel.js", "/healthz")
    app = Starlette(lifespan=lifespan, routes=[
        Route("/", asset), Route("/panel.css", asset), Route("/panel.js", asset),
        Route("/healthz", health), Route("/api/status", status),
        Route("/api/jobs/{job}/{action}", control, methods=["POST"]),
        Mount("/", app=transport),
    ])

    async def protected(scope, receive, send):
        if scope["type"] == "http" and scope["path"] not in public:
            token = reader if scope["path"] == "/mcp" else admin
            auth = dict(scope["headers"]).get(b"authorization", b"")
            if not secrets.compare_digest(auth, ("Bearer " + token).encode()):
                denied = JSONResponse({"error": "Credencial inválida."}, 401,
                                      headers={"WWW-Authenticate": "Bearer"})
                return await denied(scope, receive, send)
            if token == admin and scope["path"] != "/api/status" and not scope["path"].startswith("/api/jobs/"):
                return await JSONResponse({}, 404)(scope, receive, send)
        await app(scope, receive, send)

    return protected


if __name__ == "__main__":
    import uvicorn

    application = create_app(instance(), os.environ["BRAIN_ADMIN_TOKEN"], os.environ["BRAIN_MCP_TOKEN"])
    uvicorn.run(application, host=os.getenv("BRAIN_HOST", "127.0.0.1"), port=8322,
                access_log=False, proxy_headers=False)
