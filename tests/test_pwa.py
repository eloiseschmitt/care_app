import json

import pytest


@pytest.mark.django_db
def test_manifest_is_installable(client):
    response = client.get("/manifest.json")

    assert response.status_code == 200
    manifest = json.loads(response.content)
    assert manifest["name"] == "Care App"
    assert manifest["short_name"] == "Care"
    assert manifest["start_url"] == "/app/"
    assert manifest["display"] == "standalone"
    assert manifest["theme_color"] == "#0f766e"
    assert {icon["sizes"] for icon in manifest["icons"]} == {
        "any",
        "192x192",
        "512x512",
    }


def test_base_template_includes_pwa_tags(client):
    response = client.get("/accounts/login/")

    assert response.status_code == 200
    assert b'<meta name="theme-color" content="#0f766e">' in response.content
    assert b'<meta name="apple-mobile-web-app-capable" content="yes">' in (
        response.content
    )
    assert b'<link rel="manifest" href="/manifest.json">' in response.content
    assert b'<link rel="apple-touch-icon"' in response.content
