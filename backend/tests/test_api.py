import hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.db.base import utcnow
from app.models import AdminAssignment, AuditLog, Community, CommunityMembership, DemoSession, RequestEvent, ServiceRequest, User
from app.seed import seed
from conftest import login

BASE = '/api/v1'


def repair(membership_id, title='厨房水龙头漏水'):
    return {'membership_id': membership_id, 'category': 'repair', 'title': title, 'description': '演示：水龙头持续滴水', 'repair_type': '水电维修', 'repair_location': '厨房'}


def membership(client, headers):
    response = client.get(BASE + '/me', headers=headers)
    assert response.status_code == 200, response.text
    return response.json()['memberships'][0]['id']


def test_health_and_unauthenticated_private_endpoints(client):
    assert client.get(BASE + '/health').json()['status'] == 'ok'
    for path in ['/me', '/requests', '/admin/requests', '/admin/memberships', '/admin/stats']:
        result = client.get(BASE + path)
        assert result.status_code == 401
        assert result.json()['error']['message']


def test_api_docs_use_local_assets(client):
    docs = client.get('/docs')
    assert docs.status_code == 200
    assert '/_docs-assets/swagger-ui-bundle.js' in docs.text
    assert '/_docs-assets/swagger-ui.css' in docs.text
    assert 'cdn.jsdelivr.net' not in docs.text
    assert client.get('/_docs-assets/swagger-ui-bundle.js').status_code == 200
    assert client.get('/_docs-assets/swagger-ui.css').status_code == 200
    assert client.get('/_docs-assets/package.json').status_code == 404


@pytest.mark.parametrize('environment,enabled', [('production', True), ('development', False), ('production', False)])
def test_demo_routes_and_existing_tokens_disabled_without_both_flags(context, environment, enabled):
    client, _, settings = context
    token = login(client, 'resident_a')
    settings.app_env, settings.enable_demo_auth = environment, enabled
    assert client.post(BASE + '/dev/session', json={'account_code': 'resident_a'}).status_code == 404
    assert client.post(BASE + '/dev/register', json={'display_name': '演示', 'community_id': 1, 'building': '1', 'unit': '1', 'room': '1', 'resident_type': 'owner'}).status_code == 404
    assert client.post(BASE + '/dev/verify-identity', headers=token).status_code in (401, 404)
    assert client.get(BASE + '/me', headers=token).status_code == 401


def test_seed_is_idempotent_and_tokens_are_hashed(context):
    client, factory, _ = context
    headers = login(client, 'resident_a')
    token = headers['Authorization'].split(' ', 1)[1]
    with factory() as db:
        before = [db.scalar(select(func.count()).select_from(cls)) for cls in (Community, User, CommunityMembership, AdminAssignment, ServiceRequest)]
        seed(db)
        after = [db.scalar(select(func.count()).select_from(cls)) for cls in (Community, User, CommunityMembership, AdminAssignment, ServiceRequest)]
        stored = db.scalar(select(DemoSession).where(DemoSession.token_hash == hashlib.sha256(token.encode()).hexdigest()))
        assert before == after == [2, 5, 3, 2, 2]
        assert stored and stored.token_hash != token and stored.expires_at > utcnow()
    assert client.delete(BASE + '/session', headers=headers).status_code == 204
    assert client.get(BASE + '/me', headers=headers).status_code == 401


def test_registration_identity_review_and_order_workflow(client, auth):
    communities = client.get(BASE + '/communities').json()
    a = next(c for c in communities if c['name'] == '演示一社区')
    registered = client.post(BASE + '/dev/register', json={'display_name': '新演示居民', 'community_id': a['id'], 'building': '虚构1', 'unit': '1', 'room': '999', 'resident_type': 'tenant'})
    assert registered.status_code == 201, registered.text
    assert registered.json()['identity_status'] == 'unverified' and registered.json()['review_status'] == 'pending'
    resident = login(client, registered.json()['account_code'])
    mem_id = membership(client, resident)
    assert client.post(BASE + '/requests', headers=resident, json=repair(mem_id)).status_code == 403
    verified = client.post(BASE + '/dev/verify-identity', headers=resident)
    assert verified.status_code == 200 and verified.json()['identity_provider'] == 'demo'
    assert client.post(BASE + '/requests', headers=resident, json=repair(mem_id)).status_code == 403
    assert client.patch(BASE + f'/admin/memberships/{mem_id}/review', headers=auth['manager_b'], json={'review_status': 'approved'}).status_code == 404
    approved = client.patch(BASE + f'/admin/memberships/{mem_id}/review', headers=auth['manager_a'], json={'review_status': 'approved'})
    assert approved.status_code == 200 and approved.json()['review_status'] == 'approved'
    assert client.get(BASE + '/me', headers=resident).json()['memberships'][0]['review_status'] == 'approved'
    order = client.post(BASE + '/requests', headers=resident, json=repair(mem_id))
    assert order.status_code == 201 and order.json()['status'] == 'submitted'
    assert order.json()['is_demo'] is True


def test_review_without_identity_does_not_allow_orders(client, auth):
    registered = client.post(BASE + '/dev/register', json={'display_name': '演示未核验', 'community_id': 1, 'building': '虚构', 'unit': 'A', 'room': '100', 'resident_type': 'other'}).json()
    resident = login(client, registered['account_code'])
    mem_id = membership(client, resident)
    assert client.patch(BASE + f'/admin/memberships/{mem_id}/review', headers=auth['manager_a'], json={'review_status': 'approved'}).status_code == 200
    assert client.post(BASE + '/requests', headers=resident, json=repair(mem_id)).status_code == 403


def test_rejected_membership_cannot_submit_or_be_reviewed_twice(client, auth):
    resident = auth['resident_pending']
    mem_id = membership(client, resident)
    result = client.patch(BASE + f'/admin/memberships/{mem_id}/review', headers=auth['manager_a'], json={'review_status': 'rejected', 'note': '演示拒绝'})
    assert result.status_code == 200 and result.json()['review_status'] == 'rejected'
    assert client.get(BASE + '/me', headers=resident).json()['memberships'][0]['review_status'] == 'rejected'
    assert client.post(BASE + '/requests', headers=resident, json=repair(mem_id)).status_code == 403
    assert client.patch(BASE + f'/admin/memberships/{mem_id}/review', headers=auth['manager_a'], json={'review_status': 'approved'}).status_code == 409


def test_repair_lifecycle_and_audit(context, auth):
    client, factory, _ = context
    created = client.post(BASE + '/requests', headers=auth['resident_a'], json=repair(membership(client, auth['resident_a'])))
    assert created.status_code == 201, created.text
    order = created.json(); order_id = order['id']
    assert any(r['id'] == order_id for r in client.get(BASE + '/admin/requests', headers=auth['manager_a']).json())
    assert client.patch(BASE + f'/admin/requests/{order_id}/status', headers=auth['manager_a'], json={'status': 'completed', 'note': '演示完成'}).status_code == 409
    for status in ('accepted', 'in_progress', 'completed'):
        result = client.patch(BASE + f'/admin/requests/{order_id}/status', headers=auth['manager_a'], json={'status': status, 'note': '演示处理完成' if status == 'completed' else ''})
        assert result.status_code == 200, result.text
        assert result.json()['status'] == status
    detail = client.get(BASE + f'/requests/{order_id}', headers=auth['resident_a']).json()
    assert detail['status'] == 'completed' and detail['completed_at']
    assert [e['new_status'] for e in detail['events']] == ['submitted', 'accepted', 'in_progress', 'completed']
    assert client.post(BASE + f'/requests/{order_id}/cancel', headers=auth['resident_a']).status_code == 409
    with factory() as db:
        assert db.scalar(select(func.count()).select_from(RequestEvent).where(RequestEvent.request_id == order_id)) == 4
        assert db.scalar(select(func.count()).select_from(AuditLog).where(AuditLog.resource_type == 'request', AuditLog.resource_id == order_id)) == 4


def test_meal_validation_and_lifecycle(client, auth):
    mem = membership(client, auth['resident_a'])
    invalid = {'membership_id': mem, 'category': 'meal', 'title': '送餐', 'description': '演示午餐', 'meal_count': 0}
    result = client.post(BASE + '/requests', headers=auth['resident_a'], json=invalid)
    assert result.status_code == 422 and result.json()['error']['code'] == 'VALIDATION_ERROR'
    meal = {**invalid, 'meal_count': 2, 'preferred_time': (utcnow() + timedelta(days=1)).isoformat(), 'delivery_details': '虚构一栋一单元101'}
    created = client.post(BASE + '/requests', headers=auth['resident_a'], json=meal)
    assert created.status_code == 201, created.text
    order_id = created.json()['id']
    assert created.json()['meal_count'] == 2
    for status in ('accepted', 'in_progress', 'completed'):
        result = client.patch(BASE + f'/admin/requests/{order_id}/status', headers=auth['manager_a'], json={'status': status, 'note': '演示送达' if status == 'completed' else ''})
        assert result.status_code == 200, result.text
    assert client.get(BASE + f'/requests/{order_id}', headers=auth['resident_a']).json()['status'] == 'completed'


def test_cross_community_isolation(client, auth):
    order = client.post(BASE + '/requests', headers=auth['resident_a'], json=repair(membership(client, auth['resident_a']))).json()
    order_id = order['id']
    assert client.get(BASE + f'/requests/{order_id}', headers=auth['resident_b']).status_code == 404
    assert client.post(BASE + f'/requests/{order_id}/cancel', headers=auth['resident_b']).status_code == 404
    assert all(r['id'] != order_id for r in client.get(BASE + '/requests', headers=auth['resident_b']).json())
    assert client.get(BASE + f'/admin/requests/{order_id}', headers=auth['manager_b']).status_code == 404
    assert client.patch(BASE + f'/admin/requests/{order_id}/status', headers=auth['manager_b'], json={'status': 'accepted'}).status_code == 404
    assert all(r['id'] != order_id for r in client.get(BASE + '/admin/requests', headers=auth['manager_b']).json())
    assert client.get(BASE + '/admin/requests', headers=auth['resident_a']).status_code == 403


def test_cancelled_and_completed_are_terminal(client, auth):
    order = client.post(BASE + '/requests', headers=auth['resident_a'], json=repair(membership(client, auth['resident_a']))).json()
    order_id = order['id']
    cancelled = client.post(BASE + f'/requests/{order_id}/cancel', headers=auth['resident_a'])
    assert cancelled.status_code == 200 and cancelled.json()['status'] == 'cancelled'
    assert client.patch(BASE + f'/admin/requests/{order_id}/status', headers=auth['manager_a'], json={'status': 'accepted'}).status_code == 409
    assert client.post(BASE + f'/requests/{order_id}/cancel', headers=auth['resident_a']).status_code == 409


def test_foreign_membership_and_missing_required_fields(client, auth):
    other = membership(client, auth['resident_b'])
    assert client.post(BASE + '/requests', headers=auth['resident_a'], json=repair(other)).status_code == 403
    own = membership(client, auth['resident_a'])
    bad = repair(own); bad.pop('repair_location')
    error = client.post(BASE + '/requests', headers=auth['resident_a'], json=bad)
    assert error.status_code == 422 and 'Traceback' not in error.text
    assert 'error' in error.json()


def test_expired_session_rejected(context):
    client, factory, _ = context
    headers = login(client, 'resident_a')
    token = headers['Authorization'].split(' ', 1)[1]
    with factory() as db:
        session = db.scalar(select(DemoSession).where(DemoSession.token_hash == hashlib.sha256(token.encode()).hexdigest()))
        session.expires_at = utcnow() - timedelta(seconds=1)
        db.commit()
    assert client.get(BASE + '/me', headers=headers).status_code == 401


def test_stats_are_community_scoped(client, auth):
    a = client.get(BASE + '/admin/stats', headers=auth['manager_a'])
    b = client.get(BASE + '/admin/stats', headers=auth['manager_b'])
    assert a.status_code == b.status_code == 200
    assert [x['name'] for x in a.json()['communities']] == ['演示一社区']
    assert [x['name'] for x in b.json()['communities']] == ['演示二社区']
    assert all(r['community_name'] == '演示一社区' for r in a.json()['recent_requests'])
    assert all(r['community_name'] == '演示二社区' for r in b.json()['recent_requests'])


def test_sqlite_foreign_keys_are_enforced(context):
    _, factory, _ = context
    with factory() as db:
        db.add(AdminAssignment(user_id=999999, community_id=1, role='manager'))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_concurrent_accept_creates_only_one_transition(context, auth):
    client, factory, _ = context
    order = client.post(BASE + '/requests', headers=auth['resident_a'], json=repair(membership(client, auth['resident_a']))).json()
    def accept():
        return client.patch(BASE + f"/admin/requests/{order['id']}/status", headers=auth['manager_a'], json={'status': 'accepted'}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: accept(), range(2)))
    assert sorted(results) == [200, 409]
    with factory() as db:
        events = db.scalars(select(RequestEvent).where(RequestEvent.request_id == order['id']).order_by(RequestEvent.id)).all()
        assert [event.new_status for event in events] == ['submitted', 'accepted']
