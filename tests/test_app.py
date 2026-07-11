from fastapi.testclient import TestClient

from loclass_web.app import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "loclass-web" in response.text
    assert "LDL-Editor öffnen" in response.text


def test_editor() -> None:
    response = client.get("/editor")

    assert response.status_code == 200
    assert "LDL-Quelltext" in response.text
    assert "<textarea" in response.text


def test_editor_preview() -> None:
    response = client.post(
        "/editor/preview",
        data={"source": "chapter\n  Einführung"},
    )

    assert response.status_code == 200
    assert "Dokument erkannt" in response.text
    assert "Heading" in response.text
    assert "Einführung" in response.text


def test_empty_editor_preview() -> None:
    response = client.post(
        "/editor/preview",
        data={"source": ""},
    )

    assert response.status_code == 200
    assert "Kein LDL-Quelltext eingegeben" in response.text
