from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session
import random

from models.Card_Management.cards import Card
from models.Account_Management.account import Account
from schemas.card_schema.card import CardCreate
from dependencies.audit_log import create_audit_log
from utils.common import generate_card_number
from utils.hashing import hash_password


class CardService:

    def __init__(self, db: Session):
        self.db = db


    def issue_card(self, request: Request, card: CardCreate):

        account = self.db.query(Account).filter(Account.id == card.account_id).first()

        if not account:
            raise HTTPException(status_code=404, detail="Account not found")

        cvv = str(random.randint(100, 999))
        pin = str(random.randint(1000, 9999))

        new_card = Card(
            account_id=card.account_id,
            card_number=generate_card_number(),
            card_type=card.card_type,
            card_holder_name=card.card_holder_name,
            expiry_month=card.expiry_month,
            expiry_year=card.expiry_year,
            cvv_hash=hash_password(cvv),
            pin_hash=hash_password(pin),
            issue_date=card.issue_date,
            expiry_date=card.expiry_date,
            status="ACTIVE",
            is_contactless_enabled=card.is_contactless_enabled
        )

        self.db.add(new_card)
        self.db.commit()
        self.db.refresh(new_card)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="CARD",
            action="ISSUE",
            table_name="cards",
            record_id=new_card.id,
            old_values=None,
            new_values=str(new_card.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Card issued successfully",
            "data": new_card
        }


    def get_cards(self):

        cards = self.db.query(Card).all()

        return {
            "success": True,
            "count": len(cards),
            "data": cards
        }


    def get_card(self, card_id: int):

        card = self.db.query(Card).filter(Card.id == card_id).first()

        if not card:
            raise HTTPException(status_code=404, detail="Card not found")

        return {
            "success": True,
            "data": card
        }

    def block_card(self, request: Request, card_id: int):

        card = self.db.query(Card).filter(Card.id == card_id).first()

        if not card:
            raise HTTPException(status_code=404, detail="Card not found")

        card.status = "BLOCKED"
        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="CARD",
            action="BLOCK",
            table_name="cards",
            record_id=card.id,
            old_values=str(card.__dict__),
            new_values="BLOCKED",
            status="SUCCESS"
        )

        return {"success": True, "message": "Card blocked successfully"}


    def unblock_card(self, request: Request, card_id: int):

        card = self.db.query(Card).filter(Card.id == card_id).first()

        if not card:
            raise HTTPException(status_code=404, detail="Card not found")

        card.status = "ACTIVE"
        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="CARD",
            action="UNBLOCK",
            table_name="cards",
            record_id=card.id,
            old_values=str(card.__dict__),
            new_values="ACTIVE",
            status="SUCCESS"
        )

        return {"success": True, "message": "Card unblocked successfully"}


    def set_card_limit(self, request: Request, card_id: int, limit_amount: float):

        from models.Card_Management.card_limit import CardLimit

        card = self.db.query(Card).filter(Card.id == card_id).first()

        if not card:
            raise HTTPException(status_code=404, detail="Card not found")

        limit = CardLimit(
            card_id=card_id,
            atm_limit=limit_amount,
            pos_limit=limit_amount,
            online_limit=limit_amount,
            international_limit=limit_amount
        )

        self.db.add(limit)
        self.db.commit()
        self.db.refresh(limit)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=None,
            module="CARD",
            action="SET_LIMIT",
            table_name="card_limits",
            record_id=limit.id,
            old_values=None,
            new_values=str(limit.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Card limit set successfully",
            "data": limit
        }