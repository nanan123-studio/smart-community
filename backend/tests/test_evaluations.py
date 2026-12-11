from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import select

from app.models import CommunityEvaluation

PATH = "/api/v1/community-evaluations"


def test_monthly_evaluation_requires_eligible_resident_and_persists_once(context, auth):
    client, factory, _ = context
    resident = auth["resident_a"]
    questionnaire = client.get(PATH, headers=resident).json()
    community = questionnaire["communities"][0]
    ratings = {question["id"]: None for question in questionnaire["questions"]}
    other = client.get(PATH, headers=auth["resident_b"]).json()["communities"][0]
    payload = {
        "community_id": community["id"],
        "month": questionnaire["month"],
        "questionnaire_version": questionnaire["questionnaire_version"],
        "ratings": {**ratings, "overall": 5, "environment": 4},
        "suggestion": "  增设休息座椅  ",
    }

    assert not community["submitted"]
    assert client.get(PATH).status_code == 401
    assert client.post(PATH, headers=auth["manager_a"], json=payload).status_code == 403
    assert client.get(PATH, headers=auth["resident_pending"]).json()["communities"] == []
    assert client.post(PATH, headers=auth["resident_pending"], json=payload).status_code == 403
    assert client.post(PATH, headers=resident, json={**payload, "community_id": other["id"]}).status_code == 403
    assert client.post(PATH, headers=resident, json={**payload, "month": "2000-01"}).status_code == 409
    for invalid in (ratings, {**ratings, "overall": 6}, {"overall": 5}, {**ratings, "overall": True}):
        assert client.post(PATH, headers=resident, json={**payload, "ratings": invalid}).status_code == 422

    def submit():
        return client.post(PATH, headers=resident, json=payload).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = pool.submit(submit), pool.submit(submit)
        assert sorted([first.result(), second.result()]) == [201, 409]

    assert client.get(PATH, headers=resident).json()["communities"][0]["submitted"]
    assert not client.get(PATH, headers=auth["resident_b"]).json()["communities"][0]["submitted"]
    with factory() as db:
        saved = db.scalars(select(CommunityEvaluation)).one()
        assert saved.ratings == payload["ratings"]
        assert saved.suggestion == "增设休息座椅"
