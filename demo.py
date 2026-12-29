"""Local portfolio preview. All changes disappear when the process ends."""
from datetime import timedelta
from secrets import token_urlsafe

from app_factory import create_app
from models import Trek, db
from routes.user import today


def demo_app():
    app = create_app(dict(SQLALCHEMY_DATABASE_URI="sqlite:///:memory:", PRODUCTION=False,
                          SECRET_KEY=token_urlsafe(32), ADMIN_USERNAME=None, ADMIN_PASSWORD=None,
                          SESSION_COOKIE_SECURE=False, REMEMBER_COOKIE_SECURE=False))
    with app.app_context():
        for i, (name, location, level, days, price, description) in enumerate([
            ("Dayara Bugyal", "Uttarakhand", "Easy", 4, 6500, "Walk through oak forests to wide alpine meadows above the village of Raithal."),
            ("Hampta Pass", "Himachal Pradesh", "Moderate", 5, 9800, "Cross from the green Kullu valley into the stark landscape of Lahaul."),
            ("Goecha La", "Sikkim", "Hard", 10, 16500, "Follow forest paths and high ridgelines towards the Kanchenjunga range."),
        ]):
            start = today() + timedelta(days=14 * (i + 1))
            db.session.add(Trek(name=name, location=location, difficulty=level, duration=days,
                                slots=12-i, start_date=start, end_date=start+timedelta(days=days-1),
                                price=price, description=description))
        local_walks = [
            ("Vetal Tekdi sunrise walk", "Pune", 249, "A gentle 4 km morning circuit along the ridge above Kothrud."),
            ("Nandi Hills heritage steps", "Near Bengaluru", 499, "A half-day outing along the old stone steps to the hilltop."),
            ("Sinhagad Fort trail", "Pune", 699, "A guided 6 km return hike from the foothills with a breakfast stop."),
            ("Ananthagiri forest walk", "Vikarabad", 349, "A short 3 km woodland walk along a shaded trail near Vikarabad."),
        ]
        for i, (name, location, price, description) in enumerate(local_walks):
            start = today() + timedelta(days=3 + 4 * i)
            db.session.add(Trek(name=name, location=location, difficulty="Moderate" if i == 2 else "Easy",
                                duration=1, slots=10, start_date=start, end_date=start,
                                price=price, description=description))
        db.session.commit()
    return app


if __name__ == "__main__":
    demo_app().run(host="127.0.0.1", port=5088, debug=False, threaded=False)
