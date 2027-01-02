# TrekNow | Portfolio edition

This revision supersedes the commercial roadmap. Build a polished, single-organization trekking site that a reviewer can explore from discovery through an individual or group booking and offline payment.

## Essential journeys

- Visitors explore upcoming treks by name, destination and difficulty, view details, learn how bookings work, register as customers or apply as staff and sign in through one form.
- Customers save treks to a private wishlist, make one active reservation per trek, view upcoming reservations and history, cancel before the start and rebook when available. Confirmation is immediate. Show the INR fee at booking and offline payment status.
- Approved staff see only currently assigned treks, update availability and status, view active participants and record received payments. Pending staff have no operational access.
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

## Final refinement

Keep one optional uploaded cover per trek, validated as JPEG, PNG or WebP (5 MB), resized to WebP. Use representative local-hill and mountain fallback artwork where a destination photo has not been uploaded. Public discovery, details and wishlist use photographic cards. Operational pages use searchable tables with filters, sort controls and 20-row pagination. Current assignment controls staff operational access; creators can edit their own pending/rejected submissions. Booked dates, destination and price changes require admin. Admin controls cancellation, approvals, access and refunds.

Reservations select Full or Advance and UPI, Cash or Bank transfer. Minimum proposed advance is ceil(total/5). Preference does not record payment. Verified amounts accumulate to Unpaid, Partially Paid or Paid. Admin alone records refunds. Historical amounts stay unknown. Use toast feedback (3 seconds for success/info, 5 for warnings/errors), manual dismissal and persistent inline form errors. Keep responsive navigation, the approved palette and logo. Review the final local version before any release.

## Round 2 release corrections

This section supersedes earlier independent staff publication and creator-based operational access. Staff submissions start Pending, are private to their creator and admin, and require admin approval before public details, discovery, wishlist or bookings. Approval is separate from Open/Closed/Completed/Cancelled status. Approved submissions are assigned to the creator. Rejection requires a reason and permits correction/resubmission. Existing published records remain Approved.

Only current assignment grants operational access to a published trek, its reservations, participants, payments or associated customer records. Preserve creator identity as authorship. Admin can edit staff information, assign/unassign/reassign and review association history. Blocking removes upcoming active assignments and flags affected treks. Current and previous associations remain in a small history table. Imported current assignments begin tracking at migration time; earlier dates are unknown.

New staff applications require name, email, 10-digit Indian phone, base location, experience and password. Qualifications and introduction are optional. New customer registration requires a 10-digit phone. Profile changes and admin staff edits use the same phone rule with a fixed +91 prefix. Preserve existing incomplete records and prompt completion. Approval/rejection screens show professional details and reasons. Staff Help & FAQ explains current permissions and workflows.

Use locally stored, destination-specific licensed photographs with source/author/license/change records and visible attribution. Uploaded covers always win. Keep the original hero exclusive to its section. Unknown destinations use a neutral placeholder. About uses a distinct hikers photo beside the text and stacks on mobile. Booking and profile details use readable white cards. Align destructive controls under the edit form, use restrained red styling and collect reasons in confirmation dialogs. No extra galleries, staff assignments, recruitment documents or external messaging.

## Progressive Web App

Provide a same-origin manifest with TrekNow branding, forest-green theme, warm background, standalone display, 192/512 px PNG application icons, a maskable icon and an Apple touch icon derived from the approved logo's mountain/trail/sun symbol. Preserve the website logo and existing layouts. Support native browser installation on compatible browsers over HTTPS, with localhost allowed for desktop testing.

Keep offline support minimal. Cache only the static generic offline screen and application icons through an explicit allowlist. Never cache authentication HTML, CSRF tokens, customer information or staff/admin records. Dynamic responses must use no-store. Navigation always tries the server and shows a generic offline response on connection failure. All authentication, reservations, payments and database operations require connectivity. No background sync, queued writes or offline reservation management. Installed mode grants no additional permissions or access.

## Approved portfolio release

The user approved release on free Render hosting with SQLite, accepting data/upload loss after inactivity, restart or deployment. Do not display the global demonstration banner on application pages (owner-approved removal). Document the demo scope and temporary storage in the README; use fictional sample departures and do not operate a real booking/payment service. Recreate the single admin from private environment credentials on a blank database. Do not ship demo account credentials or local databases. Preserve bundled licensed photographs, local originals, backups and Git history. Verify the new branded service before renaming the repository to TrekNow. Then track main with automatic GitHub deployments and publish v1.0.0. No paid services or database replacement is authorized.
