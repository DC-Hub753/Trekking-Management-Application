# TrekNow | Portfolio edition

This revision supersedes the commercial roadmap. Build a polished, single-organization trekking site that a reviewer can explore from discovery through an individual booking and offline payment.

## Essential journeys

- Visitors explore upcoming treks by name, destination and difficulty, view details, learn how bookings work, register as customers or apply as staff and sign in through one form.
- Customers save treks to a private wishlist, reserve one place per trek, view upcoming reservations and history, cancel before the start and rebook when available. Confirmation is immediate. Show the INR fee at booking and offline payment status.
- Approved staff see only assigned treks, update availability and status, view active participants and record received payments. Pending staff have no operational access.
- Admin manages treks, approves and assigns one staff member per trek, manages account access, sees bookings and basic totals and records offline payments or refunds. Never delete booking history.
- Customers and staff edit contact details. All roles change passwords with current password verification. Keep legacy login credentials usable.

## Design and implementation

Keep the approved mountain, winding trail and sunrise logo (generated-image-2.webp, Library ID libfile_fde3_f-ed381e4cfc408191827cfbeb05ac9608_8b6936c1b1848191b2943296e0a5d3c8). Do not replace it. Forest & Sunrise uses #154D23, #337346, #D4882C, #FAF7F0, #FFFFFF and #202820. Use Plus Jakarta Sans headings, Inter body, scenic discovery, responsive navigation, readable cards and compact operations views. Support keyboard use, visible focus, labeled forms, helpful empty states and custom confirmations with typed DELETE for permanent removal.

Reuse Flask, Flask-Login, SQLite, SQLAlchemy, Jinja2, Bootstrap, custom CSS and vanilla JavaScript. Keep existing route modules and deployment entry point. Use the installed CSRF and migration tooling. Validate on the server, hash passwords, check roles and ownership, prevent overbooking and preserve historical records. Keep secrets and databases private. Test every workstream with isolated data and rehearse migrations on copies. Work on development. Main integration and Render deployment each require explicit approval.

## Outside this edition

Group reservations, attendance, multiple guides per trek, advanced reports, extensive settings, email recovery, dark mode, online payments and new frameworks are excluded. No paid services or production data changes.
