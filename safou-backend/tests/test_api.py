from tests.conftest import login, make_image


def upload(client, headers, data=None, name="p.jpg", ctype="image/jpeg"):
    return client.post("/predictions", headers=headers, files={"file": (name, data or make_image(), ctype)})


# ---------- Authentification
def test_login_ok_and_me(client, user_headers):
    r = client.get("/auth/me", headers=user_headers)
    assert r.status_code == 200
    assert r.json()["email"] == "user@test.com" and r.json()["role"] == "user"


def test_login_wrong_password(client):
    r = client.post("/auth/login", data={"username": "user@test.com", "password": "mauvais"})
    assert r.status_code == 401


def test_protected_route_without_token(client):
    assert client.get("/predictions").status_code == 401


# ---------- Prédiction + validation
def test_predict_then_validate_flow(client, user_headers):
    r = upload(client, user_headers)
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["predicted_class"]["name"] == "spotted"
    assert body["confidence"] == 0.8
    assert body["is_validated"] is False and body["is_correct"] is None
    assert len(body["probabilities"]) == 6

    # correction : l'utilisateur indique « bruised » (id 4)
    r = client.patch(f"/predictions/{body['id']}/validation", headers=user_headers, json={"class_id": 4})
    assert r.status_code == 200
    assert r.json()["validated_class"]["name"] == "bruised"
    assert r.json()["is_correct"] is False

    # confirmation ensuite (re-validation autorisée)
    r = client.patch(f"/predictions/{body['id']}/validation", headers=user_headers, json={"class_id": 5})
    assert r.json()["is_correct"] is True


def test_validate_unknown_class(client, user_headers):
    pid = upload(client, user_headers).json()["id"]
    r = client.patch(f"/predictions/{pid}/validation", headers=user_headers, json={"class_id": 99})
    assert r.status_code == 422


def test_invalid_file_rejected(client, user_headers):
    r = upload(client, user_headers, data=b"ceci n'est pas une image", name="x.jpg")
    assert r.status_code == 422


def test_unsupported_format_rejected(client, user_headers):
    r = upload(client, user_headers, data=make_image("GIF"), name="x.gif", ctype="image/gif")
    assert r.status_code == 422


def test_history_is_private_and_paginated(client, user_headers, admin_headers):
    for _ in range(3):
        upload(client, user_headers)
    upload(client, admin_headers)
    r = client.get("/predictions?page=1&page_size=2", headers=user_headers)
    assert r.json()["total"] == 3 and len(r.json()["items"]) == 2
    assert client.get("/predictions", headers=admin_headers).json()["total"] == 1


def test_other_user_cannot_read_prediction(client, user_headers, admin_headers):
    pid = upload(client, admin_headers).json()["id"]
    assert client.get(f"/predictions/{pid}", headers=user_headers).status_code == 404
    assert client.get(f"/predictions/{pid}/image", headers=user_headers).status_code == 404
    assert client.get(f"/predictions/{pid}", headers=admin_headers).status_code == 200


def test_image_is_served_to_owner(client, user_headers):
    pid = upload(client, user_headers).json()["id"]
    r = client.get(f"/predictions/{pid}/image", headers=user_headers)
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/")


def test_classes_endpoint(client, user_headers):
    r = client.get("/classes", headers=user_headers)
    assert [c["id"] for c in r.json()] == [0, 1, 2, 3, 4, 5]


# ---------- Rôles / administration
def test_admin_routes_forbidden_for_user(client, user_headers):
    assert client.get("/admin/users", headers=user_headers).status_code == 403
    assert client.get("/admin/stats", headers=user_headers).status_code == 403


def test_admin_creates_user_and_duplicate_email(client, admin_headers):
    payload = {"full_name": "Nouveau", "email": "NEW@test.com", "password": "motdepasse1"}
    r = client.post("/admin/users", headers=admin_headers, json=payload)
    assert r.status_code == 201 and r.json()["email"] == "new@test.com"
    assert client.post("/admin/users", headers=admin_headers, json=payload).status_code == 409
    login(client, "new@test.com", "motdepasse1")


def test_admin_deactivates_user_who_then_cannot_login(client, admin_headers):
    users = client.get("/admin/users", headers=admin_headers).json()
    uid = next(u["id"] for u in users if u["email"] == "user@test.com")
    r = client.patch(f"/admin/users/{uid}", headers=admin_headers, json={"is_active": False})
    assert r.status_code == 200
    assert client.post("/auth/login", data={"username": "user@test.com", "password": "userpass12"}).status_code == 401


def test_admin_cannot_demote_or_deactivate_self(client, admin_headers):
    me = client.get("/auth/me", headers=admin_headers).json()
    assert client.patch(f"/admin/users/{me['id']}", headers=admin_headers, json={"role": "user"}).status_code == 403
    assert client.patch(f"/admin/users/{me['id']}", headers=admin_headers, json={"is_active": False}).status_code == 403


# ---------- Dashboard
def test_stats_agreement_and_confusion(client, user_headers, admin_headers):
    ids = [upload(client, user_headers).json()["id"] for _ in range(3)]
    client.patch(f"/predictions/{ids[0]}/validation", headers=user_headers, json={"class_id": 5})  # correct
    client.patch(f"/predictions/{ids[1]}/validation", headers=user_headers, json={"class_id": 4})  # erreur
    # ids[2] reste non validée

    s = client.get("/admin/stats", headers=admin_headers).json()
    assert s["total_predictions"] == 3 and s["validated_count"] == 2
    assert s["validation_rate"] == round(2 / 3, 4)
    m = s["models"][0]
    assert m["model_name"] == "resnet50-v1" and m["correct_count"] == 1 and m["agreement_rate"] == 0.5
    cells = {(c["true_class"], c["predicted_class"]): c["n"] for c in s["confusion_matrix"]}
    assert cells == {("spotted", "spotted"): 1, ("bruised", "spotted"): 1}
    assert s["class_distribution"] == [{"class_name": "spotted", "predicted_count": 3}]
    assert sum(b["count"] for b in s["confidence_histogram"]) == 3
    assert s["confidence_histogram"][8]["count"] == 3  # 0.80 -> tranche [0.8, 0.9[
    assert sum(d["predictions_count"] for d in s["daily_volume"]) == 3


def test_stats_empty(client, admin_headers):
    s = client.get("/admin/stats", headers=admin_headers).json()
    assert s["total_predictions"] == 0 and s["validation_rate"] is None and s["models"] == []


def test_export_csv(client, user_headers, admin_headers):
    pid = upload(client, user_headers).json()["id"]
    client.patch(f"/predictions/{pid}/validation", headers=user_headers, json={"class_id": 4})
    r = client.get("/admin/export/validated.csv", headers=admin_headers)
    lines = r.text.strip().splitlines()
    assert r.status_code == 200 and len(lines) == 2
    assert "spotted" in lines[1] and "bruised" in lines[1]
