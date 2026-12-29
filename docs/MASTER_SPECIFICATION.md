# TrekNow | Portfolio edition

This revision supersedes the commercial roadmap. Build a polished, single-organization trekking site that a reviewer can explore from discovery through an individual or group booking and offline payment.

## Essential journeys

- Visitors explore upcoming treks by name, destination and difficulty, view details, learn how bookings work, register as customers or apply as staff and sign in through one form.
- Customers save treks to a private wishlist, make one active reservation per trek, view upcoming reservations and history, cancel before the start and rebook when available. Confirmation is immediate. Show the INR fee at booking and offline payment status.
- Approved staff see only assigned treks, update availability and status, view active participants and record received payments. Pending staff have no operational access.
- Admin manages treks, approves and assigns one staff member per trek, manages account access, sees bookings and basic totals and records offline payments or refunds. Never delete booking history.
- Customers and staff edit contact details. All roles change passwords with current password verification. Keep legacy login credentials usable.

## Reservations and access

The customer participates and selects a party size including themselves. Use the authenticated name for the first participant. Require each name and whole-year age (1–120) for new reservations. Historical individual reservations retain their original values and have one participant with unknown age. Never infer a past fee or age.

Calculate the total from the booked per-person INR fee multiplied by participant count. Show the total before confirmation and in booking history. Unpriced legacy treks retain price-on-request display. Check remaining seats and duplicate reservations in the same database write. Cancel the whole reservation once and restore every place. Keep the roster and offline payment record. Show names and ages only to the reservation owner, assigned staff handling non-cancelled reservations and admin.

New passwords require 8–128 characters and at least four distinct characters. Reject common passwords. Keep existing hashes and login protections. Public and customer pages use sticky headers. Staff and admin use fixed desktop sidebars and a sticky collapsible menu on smaller screens. Private demos use isolated sample data with affordable day walks as well as longer treks.

## Design and implementation

Keep the approved mountain, winding trail and sunrise logo (generated-image-2.webp, Library ID libfile_fde3_f-ed381e4cfc408191827cfbeb05ac9608_8b6936c1b1848191b2943296e0a5d3c8). Do not replace it. Forest & Sunrise uses #154D23, #337346, #D4882C, #FAF7F0, #FFFFFF and #202820. Use Plus Jakarta Sans headings, Inter body, scenic discovery, responsive navigation, readable cards and compact operations views. Support keyboard use, visible focus, labeled forms, helpful empty states and custom confirmations with typed DELETE for permanent removal.

Reuse Flask, Flask-Login, SQLite, SQLAlchemy, Jinja2, Bootstrap, custom CSS and vanilla JavaScript. Keep existing route modules and deployment entry point. Use the installed CSRF and migration tooling. Validate on the server, hash passwords, check roles and ownership, prevent overbooking and preserve historical records. Keep secrets and databases private. Test every workstream with isolated data and rehearse migrations on copies. Work on development. Main integration and Render deployment each require explicit approval.

## Outside this edition

Partial cancellations, attendance, multiple guides per trek, advanced reports, extensive settings, email recovery, dark mode, online payments and new frameworks are excluded. No paid services or production data changes.
