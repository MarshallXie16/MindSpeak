"""Entity API routes for tracking people and places mentioned in journal entries"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, Entity, EntryEntity, JournalEntry

bp = Blueprint('entities', __name__)


@bp.route('', methods=['GET'])
@jwt_required()
def get_entities():
    """
    Get all entities for the current user.

    Query params:
        type: Filter by entity type ('person' or 'place')
        limit: Limit number of results (default 50)
    """
    user_id = int(get_jwt_identity())

    entity_type = request.args.get('type')
    limit = request.args.get('limit', 50, type=int)

    entities = Entity.get_user_entities(
        user_id=user_id,
        entity_type=entity_type,
        limit=limit
    )

    return jsonify({
        'entities': [entity.to_dict() for entity in entities],
        'total': len(entities)
    }), 200


@bp.route('/<int:entity_id>', methods=['GET'])
@jwt_required()
def get_entity(entity_id):
    """
    Get a specific entity with its related entries.
    """
    user_id = int(get_jwt_identity())

    entity = Entity.query.filter_by(id=entity_id, user_id=user_id).first()
    if not entity:
        return jsonify({'error': 'Entity not found'}), 404

    # Get related entries through the junction table
    entry_entities = EntryEntity.query.filter_by(entity_id=entity_id).all()

    entries = []
    for ee in entry_entities:
        entry = JournalEntry.query.filter_by(
            id=ee.entry_id,
            user_id=user_id,
            is_deleted=False
        ).first()
        if entry:
            entries.append({
                'entry': entry.to_dict(include_content=False),
                'context': ee.context_snippet,
                'sentiment': ee.sentiment
            })

    return jsonify({
        'entity': entity.to_dict(),
        'related_entries': entries
    }), 200


@bp.route('/<int:entity_id>', methods=['PUT'])
@jwt_required()
def update_entity(entity_id):
    """
    Update an entity's description.
    """
    user_id = int(get_jwt_identity())

    entity = Entity.query.filter_by(id=entity_id, user_id=user_id).first()
    if not entity:
        return jsonify({'error': 'Entity not found'}), 404

    data = request.get_json()
    if 'description' in data:
        entity.description = data['description']
        db.session.commit()

    return jsonify({
        'entity': entity.to_dict()
    }), 200


@bp.route('/<int:entity_id>', methods=['DELETE'])
@jwt_required()
def delete_entity(entity_id):
    """
    Delete an entity and its entry links.
    """
    user_id = int(get_jwt_identity())

    entity = Entity.query.filter_by(id=entity_id, user_id=user_id).first()
    if not entity:
        return jsonify({'error': 'Entity not found'}), 404

    # Delete all entry links first
    EntryEntity.query.filter_by(entity_id=entity_id).delete()

    # Delete the entity
    db.session.delete(entity)
    db.session.commit()

    return jsonify({
        'message': 'Entity deleted successfully'
    }), 200


@bp.route('/summary', methods=['GET'])
@jwt_required()
def get_entity_summary():
    """
    Get a summary of entities for the current user.
    Returns counts and top entities by mention.
    """
    user_id = int(get_jwt_identity())

    # Get counts by type
    person_count = Entity.query.filter_by(
        user_id=user_id,
        entity_type='person'
    ).count()

    place_count = Entity.query.filter_by(
        user_id=user_id,
        entity_type='place'
    ).count()

    # Get top 5 people by mention count
    top_people = Entity.query.filter_by(
        user_id=user_id,
        entity_type='person'
    ).order_by(Entity.mention_count.desc()).limit(5).all()

    # Get top 5 places by mention count
    top_places = Entity.query.filter_by(
        user_id=user_id,
        entity_type='place'
    ).order_by(Entity.mention_count.desc()).limit(5).all()

    return jsonify({
        'counts': {
            'people': person_count,
            'places': place_count,
            'total': person_count + place_count
        },
        'top_people': [e.to_dict() for e in top_people],
        'top_places': [e.to_dict() for e in top_places]
    }), 200


@bp.route('/entry/<int:entry_id>', methods=['GET'])
@jwt_required()
def get_entities_for_entry(entry_id):
    """
    Get all entities mentioned in a specific entry.
    """
    user_id = int(get_jwt_identity())

    # Verify the entry belongs to the user
    entry = JournalEntry.query.filter_by(
        id=entry_id,
        user_id=user_id,
        is_deleted=False
    ).first()
    if not entry:
        return jsonify({'error': 'Entry not found'}), 404

    # Get entity links for this entry
    entry_entities = EntryEntity.query.filter_by(entry_id=entry_id).all()

    entities = []
    for ee in entry_entities:
        entity = db.session.get(Entity, ee.entity_id)
        if entity:
            entities.append({
                'entity': entity.to_dict(),
                'context': ee.context_snippet,
                'sentiment': ee.sentiment
            })

    return jsonify({
        'entry_id': entry_id,
        'entities': entities
    }), 200
