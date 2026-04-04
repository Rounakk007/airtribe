from fastapi import APIRouter

from app.api.v1 import availability, lots, tickets

router = APIRouter(prefix="/api/v1")
router.include_router(lots.router)
router.include_router(availability.router)
router.include_router(tickets.router)
