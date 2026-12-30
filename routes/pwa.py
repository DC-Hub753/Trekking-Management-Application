"""Public install metadata and a deliberately non-personal offline screen."""
def register(app):
    @app.get("/manifest.webmanifest")
    def pwa_manifest():
        response=app.send_static_file("pwa/manifest.webmanifest")
        response.mimetype="application/manifest+json"
        return response

    @app.get("/sw.js")
    def pwa_worker():
        response=app.send_static_file("pwa/sw.js")
        response.mimetype="application/javascript"
        response.headers["Cache-Control"]="no-cache"
        response.headers["Service-Worker-Allowed"]="/"
        return response

    @app.get("/offline.html")
    def pwa_offline():
        response=app.send_static_file("pwa/offline.html")
        response.headers["Cache-Control"]="no-cache"
        return response
