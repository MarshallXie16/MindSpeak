"""Tests for entity extraction and API endpoints"""
import pytest
from datetime import datetime
from app.models import Entity, EntryEntity, JournalEntry, db


class TestEntityModel:
    """Tests for Entity model methods"""

    def test_get_or_create_new_entity(self, client, auth_headers, test_user, db_session):
        """Test creating a new entity"""
        entity, created = Entity.get_or_create(
            user_id=test_user.id,
            name='Mom',
            entity_type='person'
        )
        db_session.commit()

        assert created is True
        assert entity.name == 'Mom'
        assert entity.normalized_name == 'mom'
        assert entity.entity_type == 'person'
        assert entity.mention_count == 1

    def test_get_or_create_existing_entity(self, client, auth_headers, test_user, db_session):
        """Test that getting existing entity increments count"""
        # Create first time
        entity1, created1 = Entity.get_or_create(
            user_id=test_user.id,
            name='Mom',
            entity_type='person'
        )
        db_session.commit()

        # Get second time with different case
        entity2, created2 = Entity.get_or_create(
            user_id=test_user.id,
            name='MOM',
            entity_type='person'
        )
        db_session.commit()

        assert created1 is True
        assert created2 is False
        assert entity1.id == entity2.id
        assert entity2.mention_count == 2

    def test_entities_are_user_scoped(self, client, auth_headers, test_user, db_session):
        """Test that entities are scoped to users"""
        # Create entity for test_user
        entity1, _ = Entity.get_or_create(
            user_id=test_user.id,
            name='Sarah',
            entity_type='person'
        )
        db_session.commit()

        # Create another user
        from app.models import User
        user2 = User(
            email='user2@example.com',
            username='user2'
        )
        user2.set_password('password123')
        db_session.add(user2)
        db_session.commit()

        # Create entity with same name for different user
        entity2, created = Entity.get_or_create(
            user_id=user2.id,
            name='Sarah',
            entity_type='person'
        )
        db_session.commit()

        assert created is True  # Should create new entity for different user
        assert entity1.id != entity2.id


class TestEntityEndpoints:
    """Tests for Entity API endpoints"""

    def test_get_entities_empty(self, client, auth_headers, test_user):
        """Test getting entities when none exist"""
        response = client.get('/api/entities', headers=auth_headers)
        assert response.status_code == 200
        assert response.json['entities'] == []
        assert response.json['total'] == 0

    def test_get_entities_with_data(self, client, auth_headers, test_user, db_session):
        """Test getting entities with data"""
        # Create entities
        entity1, _ = Entity.get_or_create(test_user.id, 'Mom', 'person')
        entity2, _ = Entity.get_or_create(test_user.id, 'New York', 'place')
        db_session.commit()

        response = client.get('/api/entities', headers=auth_headers)
        assert response.status_code == 200
        assert response.json['total'] == 2

    def test_get_entities_filter_by_type(self, client, auth_headers, test_user, db_session):
        """Test filtering entities by type"""
        Entity.get_or_create(test_user.id, 'Mom', 'person')
        Entity.get_or_create(test_user.id, 'Dad', 'person')
        Entity.get_or_create(test_user.id, 'New York', 'place')
        db_session.commit()

        response = client.get('/api/entities?type=person', headers=auth_headers)
        assert response.status_code == 200
        assert response.json['total'] == 2
        for entity in response.json['entities']:
            assert entity['entity_type'] == 'person'

    def test_get_entity_with_entries(self, client, auth_headers, test_user, db_session):
        """Test getting a single entity with related entries"""
        # Create entity
        entity, _ = Entity.get_or_create(test_user.id, 'Mom', 'person')
        db_session.commit()

        # Create entry and link
        entry = JournalEntry(
            user_id=test_user.id,
            title='Test Entry',
            formatted_content='Had lunch with Mom today',
            processing_status='completed'
        )
        db_session.add(entry)
        db_session.commit()

        entry_entity = EntryEntity(
            entry_id=entry.id,
            entity_id=entity.id,
            context_snippet='Had lunch with Mom today',
            sentiment='positive'
        )
        db_session.add(entry_entity)
        db_session.commit()

        response = client.get(f'/api/entities/{entity.id}', headers=auth_headers)
        assert response.status_code == 200
        assert response.json['entity']['name'] == 'Mom'
        assert len(response.json['related_entries']) == 1
        assert response.json['related_entries'][0]['sentiment'] == 'positive'

    def test_get_nonexistent_entity(self, client, auth_headers):
        """Test getting a nonexistent entity"""
        response = client.get('/api/entities/99999', headers=auth_headers)
        assert response.status_code == 404

    def test_update_entity_description(self, client, auth_headers, test_user, db_session):
        """Test updating an entity's description"""
        entity, _ = Entity.get_or_create(test_user.id, 'Mom', 'person')
        db_session.commit()

        response = client.put(
            f'/api/entities/{entity.id}',
            headers=auth_headers,
            json={'description': 'My mother, always supportive'}
        )
        assert response.status_code == 200
        assert response.json['entity']['description'] == 'My mother, always supportive'

    def test_delete_entity(self, client, auth_headers, test_user, db_session):
        """Test deleting an entity"""
        entity, _ = Entity.get_or_create(test_user.id, 'Mom', 'person')
        db_session.commit()

        response = client.delete(f'/api/entities/{entity.id}', headers=auth_headers)
        assert response.status_code == 200

        # Verify entity is deleted
        deleted_entity = db.session.get(Entity, entity.id)
        assert deleted_entity is None

    def test_get_entity_summary(self, client, auth_headers, test_user, db_session):
        """Test getting entity summary"""
        Entity.get_or_create(test_user.id, 'Mom', 'person')
        Entity.get_or_create(test_user.id, 'Dad', 'person')
        Entity.get_or_create(test_user.id, 'New York', 'place')
        Entity.get_or_create(test_user.id, 'Central Park', 'place')
        db_session.commit()

        response = client.get('/api/entities/summary', headers=auth_headers)
        assert response.status_code == 200
        assert response.json['counts']['people'] == 2
        assert response.json['counts']['places'] == 2
        assert response.json['counts']['total'] == 4

    def test_get_entities_for_entry(self, client, auth_headers, test_user, db_session):
        """Test getting entities for a specific entry"""
        # Create entry
        entry = JournalEntry(
            user_id=test_user.id,
            title='Test Entry',
            formatted_content='Met Sarah in New York',
            processing_status='completed'
        )
        db_session.add(entry)
        db_session.commit()

        # Create and link entities
        entity1, _ = Entity.get_or_create(test_user.id, 'Sarah', 'person')
        entity2, _ = Entity.get_or_create(test_user.id, 'New York', 'place')
        db_session.commit()

        entry_entity1 = EntryEntity(
            entry_id=entry.id,
            entity_id=entity1.id,
            context_snippet='Met Sarah in New York',
            sentiment='positive'
        )
        entry_entity2 = EntryEntity(
            entry_id=entry.id,
            entity_id=entity2.id,
            context_snippet='Met Sarah in New York',
            sentiment='neutral'
        )
        db_session.add_all([entry_entity1, entry_entity2])
        db_session.commit()

        response = client.get(f'/api/entities/entry/{entry.id}', headers=auth_headers)
        assert response.status_code == 200
        assert len(response.json['entities']) == 2


class TestEntityExtractionIntegration:
    """Integration tests for entity extraction during processing"""

    def test_text_entry_extracts_entities(self, client, auth_headers, test_user, db_session, mocker):
        """Test that creating a text entry extracts and saves entities"""
        mock_result = {
            'title': 'Meeting with Mom',
            'formatted_content': 'Had a great lunch with Mom at Central Park today.',
            'mood_score': 8,
            'emotions': [{'name': 'happy', 'confidence': 0.9}],
            'insights': ['You seem to value family time.'],
            'entities': [
                {'name': 'Mom', 'type': 'person', 'context': 'Had a great lunch with Mom', 'sentiment': 'positive'},
                {'name': 'Central Park', 'type': 'place', 'context': 'at Central Park today', 'sentiment': 'positive'}
            ]
        }

        mock_ai_service = mocker.patch('app.services.journal_ai_service.get_ai_service')
        mock_ai_service.return_value.process_text_entry = mocker.AsyncMock(return_value=mock_result)

        response = client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={'content': 'Had a great lunch with Mom at Central Park today. We talked about life.'}
        )

        assert response.status_code == 201

        # Check entities were created
        entities = Entity.query.filter_by(user_id=test_user.id).all()
        assert len(entities) == 2

        entity_names = [e.name for e in entities]
        assert 'Mom' in entity_names
        assert 'Central Park' in entity_names

        # Check entity types
        mom_entity = Entity.query.filter_by(user_id=test_user.id, name='Mom').first()
        assert mom_entity.entity_type == 'person'

        park_entity = Entity.query.filter_by(user_id=test_user.id, name='Central Park').first()
        assert park_entity.entity_type == 'place'

    def test_duplicate_entries_increment_mention_count(self, client, auth_headers, test_user, db_session, mocker):
        """Test that mentioning same entity in multiple entries increments count"""
        mock_result = {
            'title': 'Another day with Mom',
            'formatted_content': 'Mom visited again today.',
            'mood_score': 7,
            'emotions': [],
            'insights': [],
            'entities': [
                {'name': 'Mom', 'type': 'person', 'context': 'Mom visited', 'sentiment': 'positive'}
            ]
        }

        mock_ai_service = mocker.patch('app.services.journal_ai_service.get_ai_service')
        mock_ai_service.return_value.process_text_entry = mocker.AsyncMock(return_value=mock_result)

        # Create first entry
        client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={'content': 'Mom visited today and we had coffee together.'}
        )

        # Create second entry
        client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={'content': 'Mom came over again to help with dinner.'}
        )

        # Check mention count increased
        mom_entity = Entity.query.filter_by(user_id=test_user.id, normalized_name='mom').first()
        assert mom_entity is not None
        assert mom_entity.mention_count == 2
