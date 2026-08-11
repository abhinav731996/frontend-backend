from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from app.routes.user import router

from app.exceptions.handlers import register_exception_handlers


app = FastAPI(
    title="Job Backend API",
    version="1.0.0"
)


# =====================================================
# CORS
# =====================================================

origins = [
    "http://localhost:5173"
]


app.add_middleware(
    CORSMiddleware,

    allow_origins=origins,

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# =====================================================
# Routes
# =====================================================

app.include_router(router)


# =====================================================
# Exception handlers
# =====================================================

register_exception_handlers(app)


@app.get("/")
def root():

    return {
        "message": "Job Backend API is running"
    }