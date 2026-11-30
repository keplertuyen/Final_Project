"""
FastAPI main application — BeautyAI Backend
"""
import os
import sys
import logging
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Add parent to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from routers import products, recommendations, ingredients, reviews, users, cart, wishlist, consultation, admin

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("BeautyAI Backend starting up...")
    from models.recommender import model_manager
    model_manager.load_data()
    logger.info("Data loaded. Training models in background...")
    import asyncio
    import concurrent.futures
    loop = asyncio.get_event_loop()
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)
    loop.run_in_executor(executor, model_manager.train_models)
    logger.info("BeautyAI ready!")
    yield
    # Shutdown
    logger.info("BeautyAI shutting down...")


app = FastAPI(
    title="BeautyAI API",
    description="Hệ thống thương mại điện tử mỹ phẩm thông minh với AI Recommendation",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — cho phép frontend React (hỗ trợ cả port 5173, 5174, 5175...)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
    ],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):(517\d|3000)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Global Error Handlers ───────────────────────────────────
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "status_code": exc.status_code,
            "detail": exc.detail,
        },
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "status_code": 422,
            "detail": "Dữ liệu yêu cầu không hợp lệ (Validation Error)",
            "errors": exc.errors(),
        },
    )

@app.exception_handler(Exception)
async def global_unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global unhandled error: {exc}\n{traceback.format_exc()}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "status_code": 500,
            "detail": "Đã xảy ra lỗi máy chủ nội bộ. Vui lòng thử lại sau.",
            "error_type": exc.__class__.__name__,
        },
    )

# Routers
app.include_router(products.router, prefix="/api/products", tags=["Products"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["Recommendations"])
app.include_router(ingredients.router, prefix="/api/ingredients", tags=["Ingredients"])
app.include_router(reviews.router, prefix="/api/reviews", tags=["Reviews"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(cart.router, prefix="/api/cart", tags=["Cart"])
app.include_router(wishlist.router, prefix="/api/wishlist", tags=["Wishlist"])
app.include_router(consultation.router, prefix="/api/consultation", tags=["Consultation"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])


@app.get("/")
def root():
    return {
        "message": "BeautyAI API is running!",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/api/health")
def health():
    return {"status": "healthy", "service": "BeautyAI"}


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host=host, port=port)
