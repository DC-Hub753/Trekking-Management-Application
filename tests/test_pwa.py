from io import BytesIO
from PIL import Image
from test_foundation import login

def test_manifest_and_icons(client):
    result=client.get("/manifest.webmanifest")
    assert result.status_code==200 and result.mimetype=="application/manifest+json"
    manifest=result.get_json()
    assert manifest["name"]=="TrekNow" and manifest["id"]=="/"
    assert manifest["display"]=="standalone" and manifest["start_url"]=="/"
    assert manifest["scope"]=="/" and manifest["prefer_related_applications"] is False
    assert manifest["theme_color"]=="#154D23"
    for icon in manifest["icons"]:
        response=client.get(icon["src"])
        assert response.status_code==200 and response.mimetype=="image/png"
        with Image.open(BytesIO(response.data)) as image:
            assert image.size==tuple(map(int,icon["sizes"].split("x")))
    with Image.open(BytesIO(client.get("/static/pwa/apple-touch-icon.png").data)) as icon:
        assert icon.size==(180,180)


def test_metadata_on_public_and_private_pages(client):
    for url in ["/","/login","/register-user"]:
        page=client.get(url)
        assert b'rel="manifest"' in page.data
        assert page.headers["Cache-Control"]=="no-store"
    login(client)
    page=client.get("/admin/dashboard")
    assert b'rel="manifest"' in page.data and page.headers["Cache-Control"]=="no-store"


def test_worker_and_offline_resources_are_public(client):
    worker=client.get("/sw.js")
    assert worker.status_code==200 and worker.mimetype=="application/javascript"
    assert worker.headers["Service-Worker-Allowed"]=="/"
    assert worker.headers["Cache-Control"]=="no-cache"
    offline=client.get("/offline.html")
    assert offline.status_code==200 and b"You're offline" in offline.data
    assert b"csrf_token" not in offline.data and b"test-admin" not in offline.data
