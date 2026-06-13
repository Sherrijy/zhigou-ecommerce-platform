import uuid
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import asc, desc

from infrastructure.database import db_instance
from infrastructure.models import Conversation, Message


class ConversationManager:
    def __init__(self, max_context_turns: int = 5):
        self.max_context_turns = max_context_turns

    def create(self, user_id: str) -> str:
        session = db_instance.get_session()
        try:
            conversation_id = str(uuid.uuid4())
            conversation = Conversation(
                id=conversation_id,
                user_id=str(user_id),
                title=None,
                status="active",
            )
            session.add(conversation)
            session.commit()
            return conversation_id
        finally:
            db_instance.close_session(session)

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict] = None,
    ) -> int:
        session = db_instance.get_session()
        try:
            max_turn = (
                session.query(Message)
                .filter(Message.conversation_id == conversation_id)
                .order_by(desc(Message.turn_number))
                .first()
            )
            current_max_turn = max_turn.turn_number if max_turn else 0
            turn_number = current_max_turn + 1 if role == "user" else current_max_turn

            message = Message(
                conversation_id=conversation_id,
                role=role,
                content=content,
                turn_number=turn_number,
                message_metadata=metadata,
            )
            session.add(message)

            conversation = (
                session.query(Conversation).filter(Conversation.id == conversation_id).first()
            )
            if conversation:
                if role == "user" and not conversation.title:
                    conversation.title = content[:50] + ("..." if len(content) > 50 else "")
                conversation.updated_at = datetime.utcnow()

            session.commit()
            return turn_number
        finally:
            db_instance.close_session(session)

    def get_context(self, conversation_id: str) -> List[Dict]:
        session = db_instance.get_session()
        try:
            messages = (
                session.query(Message)
                .filter(Message.conversation_id == conversation_id)
                .order_by(asc(Message.turn_number), asc(Message.created_at))
                .all()
            )
            if not messages:
                return []
            max_turn = max(m.turn_number for m in messages)
            min_turn = max(1, max_turn - self.max_context_turns + 1)
            return [msg.to_dict() for msg in messages if msg.turn_number >= min_turn]
        finally:
            db_instance.close_session(session)

    def get_history(self, conversation_id: str) -> List[Dict]:
        session = db_instance.get_session()
        try:
            messages = (
                session.query(Message)
                .filter(Message.conversation_id == conversation_id)
                .order_by(asc(Message.turn_number), asc(Message.created_at))
                .all()
            )
            return [msg.to_dict() for msg in messages]
        finally:
            db_instance.close_session(session)

    def list_conversations(self, user_id: str) -> List[Dict]:
        session = db_instance.get_session()
        try:
            conversations = (
                session.query(Conversation)
                .filter(Conversation.user_id == str(user_id))
                .order_by(desc(Conversation.updated_at))
                .all()
            )
            return [conv.to_dict() for conv in conversations]
        finally:
            db_instance.close_session(session)

    def get_conversation(self, conversation_id: str) -> Optional[Dict]:
        session = db_instance.get_session()
        try:
            conversation = (
                session.query(Conversation).filter(Conversation.id == conversation_id).first()
            )
            return conversation.to_dict() if conversation else None
        finally:
            db_instance.close_session(session)

    def verify_owner(self, conversation_id: str, user_id: int) -> bool:
        conv = self.get_conversation(conversation_id)
        return conv is not None and str(conv["user_id"]) == str(user_id)

    def close(self, conversation_id: str) -> bool:
        session = db_instance.get_session()
        try:
            conversation = (
                session.query(Conversation).filter(Conversation.id == conversation_id).first()
            )
            if conversation:
                conversation.status = "closed"
                session.commit()
                return True
            return False
        finally:
            db_instance.close_session(session)

    def delete(self, conversation_id: str) -> bool:
        session = db_instance.get_session()
        try:
            conversation = (
                session.query(Conversation).filter(Conversation.id == conversation_id).first()
            )
            if conversation:
                session.delete(conversation)
                session.commit()
                return True
            return False
        finally:
            db_instance.close_session(session)
