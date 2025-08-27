from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings, CORS_ORIGIN_LIST
from app.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.cases import router as cases_router
from app.routers.files import router as files_router
from app.routers.generate import router as generate_router
from app.routers.lawyers import router as lawyers_router

app = FastAPI(title=settings.PROJECT_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGIN_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(users_router, prefix=settings.API_V1_PREFIX)
app.include_router(cases_router, prefix=settings.API_V1_PREFIX)
app.include_router(files_router, prefix=settings.API_V1_PREFIX)
app.include_router(generate_router, prefix=settings.API_V1_PREFIX)
app.include_router(lawyers_router, prefix=settings.API_V1_PREFIX)

@app.get("/")
def root():
    return {"status": "ok", "name": settings.PROJECT_NAME}
