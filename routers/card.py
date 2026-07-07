from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from services.card import CardService

from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions

from schemas.card_schema.card import CardCreate


router = APIRouter(
    prefix="/cards",
    tags=["Cards"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/issue")
def issue_card(
    request: Request,
    card: CardCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CardService(db).issue_card(request, card)


@router.get("/")
def get_cards(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return CardService(db).get_cards()


@router.get("/{card_id}")
def get_card(
    card_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return CardService(db).get_card(card_id)

@router.post("/block/{card_id}")
def block_card(
    card_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return CardService(db).block_card(request, card_id)


@router.post("/unblock/{card_id}")
def unblock_card(
    card_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return CardService(db).unblock_card(request, card_id)


@router.post("/limit/{card_id}")
def set_card_limit(
    card_id: int,
    limit_amount: float,
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    return CardService(db).set_card_limit(request, card_id, limit_amount)