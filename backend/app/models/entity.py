"""Entity model for tracking people and places mentioned in journal entries"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint, Text
from app.models.user import db


class Entity(db.Model):
    """
    Entity model representing a person or place extracted from journal entries.
    Entities are user-scoped and can be linked to multiple entries.
    """
    __tablename__ = 'entities'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)

    # Entity information
    name = Column(String(255), nullable=False)
    entity_type = Column(String(50), nullable=False)  # 'person' or 'place'
    normalized_name = Column(String(255))  # Lowercase for matching

    # Optional metadata
    description = Column(Text)  # AI-generated description based on context
    first_mentioned = Column(DateTime, default=datetime.utcnow)
    last_mentioned = Column(DateTime, default=datetime.utcnow)
    mention_count = Column(Integer, default=1)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Ensure unique entity per user (can't have two "Mom" entities for same user)
    __table_args__ = (
        UniqueConstraint('user_id', 'normalized_name', 'entity_type', name='unique_entity_per_user'),
    )

    # Relationships
    entries = db.relationship(
        'JournalEntry',
        secondary='entry_entities',
        backref=db.backref('entities', lazy='dynamic'),
        lazy='dynamic'
    )

    @classmethod
    def get_or_create(cls, user_id: int, name: str, entity_type: str):
        """
        Get an existing entity or create a new one.
        Uses normalized_name for matching to handle case variations.
        """
        normalized = name.lower().strip()

        entity = cls.query.filter_by(
            user_id=user_id,
            normalized_name=normalized,
            entity_type=entity_type
        ).first()

        if entity:
            # Update last_mentioned and increment count
            entity.last_mentioned = datetime.utcnow()
            entity.mention_count += 1
            return entity, False  # Not created (already existed)

        # Create new entity
        entity = cls(
            user_id=user_id,
            name=name.strip(),
            entity_type=entity_type,
            normalized_name=normalized,
            first_mentioned=datetime.utcnow(),
            last_mentioned=datetime.utcnow(),
            mention_count=1
        )
        db.session.add(entity)
        return entity, True  # Created

    @classmethod
    def get_user_entities(cls, user_id: int, entity_type: str = None, limit: int = None):
        """Get all entities for a user, optionally filtered by type"""
        query = cls.query.filter_by(user_id=user_id)

        if entity_type:
            query = query.filter_by(entity_type=entity_type)

        # Order by mention count (most mentioned first)
        query = query.order_by(cls.mention_count.desc())

        if limit:
            query = query.limit(limit)

        return query.all()

    def to_dict(self, include_entries=False):
        """Convert entity to dictionary"""
        result = {
            'id': self.id,
            'name': self.name,
            'entity_type': self.entity_type,
            'description': self.description,
            'mention_count': self.mention_count,
            'first_mentioned': self.first_mentioned.isoformat() if self.first_mentioned else None,
            'last_mentioned': self.last_mentioned.isoformat() if self.last_mentioned else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_entries:
            result['entry_ids'] = [entry.id for entry in self.entries.limit(100).all()]

        return result

    def __repr__(self):
        return f'<Entity {self.entity_type}: {self.name}>'


class EntryEntity(db.Model):
    """
    Junction table linking journal entries to entities.
    Includes context about how the entity was mentioned.
    """
    __tablename__ = 'entry_entities'

    id = Column(Integer, primary_key=True)
    entry_id = Column(Integer, ForeignKey('journal_entries.id'), nullable=False)
    entity_id = Column(Integer, ForeignKey('entities.id'), nullable=False)

    # Context of the mention
    context_snippet = Column(Text)  # The sentence/paragraph where entity was mentioned
    sentiment = Column(String(20))  # positive, negative, neutral

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)

    # Unique constraint to prevent duplicate links
    __table_args__ = (
        UniqueConstraint('entry_id', 'entity_id', name='unique_entry_entity'),
    )

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'entry_id': self.entry_id,
            'entity_id': self.entity_id,
            'context_snippet': self.context_snippet,
            'sentiment': self.sentiment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
