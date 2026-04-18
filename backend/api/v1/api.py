from fastapi import APIRouter

from api.v1.endpoints import audit, auth, banks, cheque_books, cheques, dashboard, platform, reports, suppliers, users, utils
from core.config import settings

api_router = APIRouter()


@api_router.get("/health")
def api_health():
    return {"status": "ok", "app": settings.PROJECT_NAME}


api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(platform.router, prefix="/platform", tags=["platform"])
api_router.include_router(utils.router, prefix="/utils", tags=["utils"])
api_router.include_router(banks.router, prefix="/banks", tags=["banks"])
api_router.include_router(suppliers.router, prefix="/suppliers", tags=["suppliers"])
api_router.include_router(cheques.router, prefix="/cheques", tags=["cheques"])
api_router.include_router(cheque_books.router, prefix="/cheque-books", tags=["cheque-books"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(audit.router, prefix="", tags=["audit"])
