"""
Tests for journal entry endpoints
"""
import pytest
import json
from app.models import JournalEntry, UsageTracking


class TestEntryEndpoints:
    """Test journal entry CRUD operations"""

    def test_get_entries_empty(self, client, auth_headers):
        """Test getting entries when none exist"""
        response = client.get('/api/entries', headers=auth_headers)

        assert response.status_code == 200
        assert 'entries' in response.json
        assert len(response.json['entries']) == 0

    def test_get_entries_with_data(self, client, auth_headers, test_user, db_session):
        """Test getting entries with existing data"""
        # Create test entries
        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Entry 1',
            processing_status='completed',
            mood_score=7
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Entry 2',
            processing_status='completed',
            mood_score=5
        )
        db_session.add_all([entry1, entry2])
        db_session.commit()

        response = client.get('/api/entries', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 2

    def test_get_single_entry(self, client, auth_headers, test_user, db_session):
        """Test getting a single entry by ID"""
        entry = JournalEntry(
            user_id=test_user.id,
            title='Test Entry',
            formatted_content='Test content',
            processing_status='completed'
        )
        db_session.add(entry)
        db_session.commit()

        response = client.get(f'/api/entries/{entry.id}', headers=auth_headers)

        assert response.status_code == 200
        assert response.json['entry']['title'] == 'Test Entry'
        assert response.json['entry']['formatted_content'] == 'Test content'

    def test_get_nonexistent_entry(self, client, auth_headers):
        """Test getting entry that doesn't exist"""
        response = client.get('/api/entries/99999', headers=auth_headers)

        assert response.status_code == 404

    def test_update_entry(self, client, auth_headers, test_user, db_session):
        """Test updating an entry"""
        entry = JournalEntry(
            user_id=test_user.id,
            title='Original Title',
            formatted_content='Original content',
            processing_status='completed'
        )
        db_session.add(entry)
        db_session.commit()

        response = client.put(
            f'/api/entries/{entry.id}',
            headers=auth_headers,
            json={
                'title': 'Updated Title',
                'formatted_content': 'Updated content'
            }
        )

        assert response.status_code == 200
        assert response.json['entry']['title'] == 'Updated Title'

        # Verify in database
        db_session.refresh(entry)
        assert entry.title == 'Updated Title'
        assert entry.formatted_content == 'Updated content'

    def test_delete_entry(self, client, auth_headers, test_user, db_session):
        """Test soft deleting an entry"""
        entry = JournalEntry(
            user_id=test_user.id,
            title='To Delete',
            processing_status='completed'
        )
        db_session.add(entry)
        db_session.commit()
        entry_id = entry.id

        response = client.delete(f'/api/entries/{entry_id}', headers=auth_headers)

        assert response.status_code == 200

        # Verify soft deleted
        db_session.refresh(entry)
        assert entry.is_deleted is True
        assert entry.deleted_at is not None

    def test_get_dashboard_stats(self, client, auth_headers, test_user, db_session):
        """Test getting dashboard statistics"""
        # Create test entries
        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Entry 1',
            processing_status='completed',
            mood_score=7
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Entry 2',
            processing_status='completed',
            mood_score=9
        )
        db_session.add_all([entry1, entry2])
        db_session.commit()

        response = client.get('/api/entries/stats', headers=auth_headers)

        assert response.status_code == 200
        assert 'stats' in response.json
        assert response.json['stats']['total_entries'] == 2
        assert response.json['stats']['mood_average'] == 8.0  # (7 + 9) / 2


class TestUsageLimits:
    """Test usage limit enforcement"""

    def test_usage_limit_free_tier(self, client, auth_headers, test_user, db_session):
        """Test that free tier is limited to 5 entries per month"""
        # Get or create usage tracking
        usage = UsageTracking.get_or_create_current_month(test_user.id)

        # Create 5 entries (max for free tier)
        for i in range(5):
            usage.increment_usage()
        db_session.commit()

        # Attempt to upload 6th entry should fail
        # (This would require actually uploading audio, which we're mocking here)
        # Just verify the logic works
        assert usage.can_create_entry('free') is False
        assert usage.get_remaining_entries('free') == 0


class TestTextEntry:
    """Test text-based journal entry creation"""

    def test_create_text_entry_success(self, client, auth_headers, test_user, db_session, mocker):
        """Test creating a text entry successfully (mock AI processing)"""
        # Mock the AI service to avoid actual API calls
        mock_result = {
            'title': 'Reflection on a Good Day',
            'formatted_content': 'Today was a productive and fulfilling day.',
            'mood_score': 8,
            'emotions': [{'name': 'happy', 'confidence': 0.9}],
            'insights': ['You seem to be in a positive state of mind.']
        }

        mock_ai_service = mocker.patch('app.services.journal_ai_service.get_ai_service')
        mock_ai_service.return_value.process_text_entry = mocker.AsyncMock(return_value=mock_result)

        response = client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={'content': 'Today was a productive and fulfilling day. I accomplished several tasks.'}
        )

        assert response.status_code == 201
        assert 'entry' in response.json
        assert response.json['entry']['entry_type'] == 'text'
        assert response.json['entry']['processing_status'] == 'completed'

    def test_create_text_entry_too_short(self, client, auth_headers):
        """Test that short content is rejected"""
        response = client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={'content': 'Hi'}
        )

        assert response.status_code == 400
        assert 'at least 10 characters' in response.json['error']

    def test_create_text_entry_empty(self, client, auth_headers):
        """Test that empty content is rejected"""
        response = client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={'content': ''}
        )

        assert response.status_code == 400
        assert 'required' in response.json['error']

    def test_create_text_entry_no_content(self, client, auth_headers):
        """Test that missing content is rejected"""
        response = client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={}
        )

        assert response.status_code == 400

    def test_text_entry_type_stored(self, client, auth_headers, test_user, db_session, mocker):
        """Test that entry_type is correctly stored as 'text'"""
        mock_result = {
            'title': 'Test Entry',
            'formatted_content': 'Formatted content here',
            'mood_score': 7,
            'emotions': [],
            'insights': []
        }

        mock_ai_service = mocker.patch('app.services.journal_ai_service.get_ai_service')
        mock_ai_service.return_value.process_text_entry = mocker.AsyncMock(return_value=mock_result)

        response = client.post(
            '/api/entries/create-text',
            headers=auth_headers,
            json={'content': 'This is a longer test entry with enough content to pass validation.'}
        )

        assert response.status_code == 201

        # Verify entry_type in database
        entry = JournalEntry.query.filter_by(user_id=test_user.id).first()
        assert entry is not None
        assert entry.entry_type == 'text'


class TestSearchEndpoint:
    """Test search and filtering functionality"""

    def test_search_by_text(self, client, auth_headers, test_user, db_session):
        """Test full-text search across entries"""
        # Create test entries with different content
        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Morning reflection',
            formatted_content='I had a productive morning at the office.',
            processing_status='completed',
            mood_score=7
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Evening thoughts',
            formatted_content='Spent time with family tonight.',
            processing_status='completed',
            mood_score=8
        )
        entry3 = JournalEntry(
            user_id=test_user.id,
            title='Work update',
            formatted_content='Had a meeting at the office about new projects.',
            processing_status='completed',
            mood_score=6
        )
        db_session.add_all([entry1, entry2, entry3])
        db_session.commit()

        # Search for 'office' - should find 2 entries
        response = client.get('/api/entries/search?q=office', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 2
        assert response.json['filters_applied']['search_query'] == 'office'

    def test_search_empty_results(self, client, auth_headers, test_user, db_session):
        """Test search with no matching results"""
        entry = JournalEntry(
            user_id=test_user.id,
            title='Test entry',
            formatted_content='Some content here',
            processing_status='completed',
            mood_score=5
        )
        db_session.add(entry)
        db_session.commit()

        response = client.get('/api/entries/search?q=nonexistent', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 0
        assert response.json['pagination']['total'] == 0

    def test_filter_by_date_range(self, client, auth_headers, test_user, db_session):
        """Test filtering by date range"""
        from datetime import datetime, timedelta

        today = datetime.utcnow()
        yesterday = today - timedelta(days=1)
        last_week = today - timedelta(days=7)

        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Today entry',
            processing_status='completed',
            mood_score=7,
            entry_date=today
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Yesterday entry',
            processing_status='completed',
            mood_score=6,
            entry_date=yesterday
        )
        entry3 = JournalEntry(
            user_id=test_user.id,
            title='Last week entry',
            processing_status='completed',
            mood_score=5,
            entry_date=last_week
        )
        db_session.add_all([entry1, entry2, entry3])
        db_session.commit()

        # Filter for last 3 days - should find 2 entries
        start = (today - timedelta(days=3)).strftime('%Y-%m-%d')
        response = client.get(f'/api/entries/search?start_date={start}', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 2

    def test_filter_by_mood_range(self, client, auth_headers, test_user, db_session):
        """Test filtering by mood score range"""
        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Happy day',
            processing_status='completed',
            mood_score=9
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Okay day',
            processing_status='completed',
            mood_score=5
        )
        entry3 = JournalEntry(
            user_id=test_user.id,
            title='Rough day',
            processing_status='completed',
            mood_score=2
        )
        db_session.add_all([entry1, entry2, entry3])
        db_session.commit()

        # Filter for mood >= 5 - should find 2 entries
        response = client.get('/api/entries/search?mood_min=5', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 2
        for entry in response.json['entries']:
            assert entry['mood_score'] >= 5

    def test_filter_by_emotions(self, client, auth_headers, test_user, db_session):
        """Test filtering by emotions"""
        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Anxious entry',
            processing_status='completed',
            mood_score=4,
            emotions=[{'name': 'anxious', 'confidence': 0.8}]
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Happy entry',
            processing_status='completed',
            mood_score=8,
            emotions=[{'name': 'happy', 'confidence': 0.9}]
        )
        entry3 = JournalEntry(
            user_id=test_user.id,
            title='Mixed entry',
            processing_status='completed',
            mood_score=6,
            emotions=[{'name': 'anxious', 'confidence': 0.5}, {'name': 'hopeful', 'confidence': 0.7}]
        )
        db_session.add_all([entry1, entry2, entry3])
        db_session.commit()

        # Filter for anxious entries - should find 2
        response = client.get('/api/entries/search?emotions=anxious', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 2

    def test_combined_filters(self, client, auth_headers, test_user, db_session):
        """Test combining multiple filters"""
        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Office meeting',
            formatted_content='Had a productive meeting at work',
            processing_status='completed',
            mood_score=7
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Office stress',
            formatted_content='Stressful day at the office',
            processing_status='completed',
            mood_score=3
        )
        entry3 = JournalEntry(
            user_id=test_user.id,
            title='Home relaxation',
            formatted_content='Relaxing evening at home',
            processing_status='completed',
            mood_score=8
        )
        db_session.add_all([entry1, entry2, entry3])
        db_session.commit()

        # Search for 'office' with mood >= 5 - should find only 1 entry
        response = client.get('/api/entries/search?q=office&mood_min=5', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 1
        assert response.json['entries'][0]['title'] == 'Office meeting'

    def test_search_pagination(self, client, auth_headers, test_user, db_session):
        """Test search results pagination"""
        # Create 15 entries
        for i in range(15):
            entry = JournalEntry(
                user_id=test_user.id,
                title=f'Entry {i}',
                formatted_content='Test content for searching',
                processing_status='completed',
                mood_score=5
            )
            db_session.add(entry)
        db_session.commit()

        # Get page 1 with limit 10
        response = client.get('/api/entries/search?q=Test&limit=10&page=1', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 10
        assert response.json['pagination']['total'] == 15
        assert response.json['pagination']['pages'] == 2

        # Get page 2
        response = client.get('/api/entries/search?q=Test&limit=10&page=2', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 5

    def test_search_excludes_deleted(self, client, auth_headers, test_user, db_session):
        """Test that search excludes soft-deleted entries"""
        entry1 = JournalEntry(
            user_id=test_user.id,
            title='Active entry',
            formatted_content='Searchable content',
            processing_status='completed',
            mood_score=7,
            is_deleted=False
        )
        entry2 = JournalEntry(
            user_id=test_user.id,
            title='Deleted entry',
            formatted_content='Searchable content',
            processing_status='completed',
            mood_score=5,
            is_deleted=True
        )
        db_session.add_all([entry1, entry2])
        db_session.commit()

        response = client.get('/api/entries/search?q=Searchable', headers=auth_headers)

        assert response.status_code == 200
        assert len(response.json['entries']) == 1
        assert response.json['entries'][0]['title'] == 'Active entry'


class TestAdminEndpoints:
    """Test admin-only endpoint authorization"""

    def test_hard_delete_requires_admin(self, client, auth_headers, test_user, db_session):
        """Test that non-admin users cannot hard delete entries"""
        # Ensure user is not admin
        test_user.is_admin = False
        db_session.commit()

        # Create and soft-delete an entry
        entry = JournalEntry(
            user_id=test_user.id,
            title='To Hard Delete',
            processing_status='completed',
            is_deleted=True
        )
        db_session.add(entry)
        db_session.commit()

        # Non-admin should get 403
        response = client.delete('/api/entries/hard-delete-all', headers=auth_headers)

        assert response.status_code == 403
        assert 'Admin privileges required' in response.json['error']

    def test_hard_delete_allowed_for_admin(self, client, auth_headers, test_user, db_session):
        """Test that admin users can hard delete entries"""
        # Make user admin
        test_user.is_admin = True
        db_session.commit()

        # Create and soft-delete an entry
        entry = JournalEntry(
            user_id=test_user.id,
            title='To Hard Delete',
            processing_status='completed',
            is_deleted=True
        )
        db_session.add(entry)
        db_session.commit()
        entry_id = entry.id

        # Admin should succeed
        response = client.delete('/api/entries/hard-delete-all', headers=auth_headers)

        assert response.status_code == 200
        assert response.json['deleted_count'] == 1

        # Verify entry is permanently deleted
        deleted_entry = db_session.get(JournalEntry, entry_id)
        assert deleted_entry is None
