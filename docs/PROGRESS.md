# TrekNow | Development progress

## Checkpoint and scope revision

Verified clean main at a3008e4, all 32 tracked files and existing local identity. Created a verified full-history bundle and a matching SQLite backup under ignored instance/baseline-a3008e4/. Tagged baseline-a3008e4. Integrated the supplied foundation on development at 0cbb8e8 with 23 passing tests.

Migration baseline 20d8f77 passed 26 tests. Two upgrades of an in-memory backup preserved all four rows in five tables. The original database was unchanged.

The portfolio specification replaces the commercial roadmap. Keep the existing role modules and one staff assignment per trek. The historical plan remains in Git. No changes to main or Render.

## Portfolio implementation on development

- Revised the roadmap in 7b8e8fa. Added public search and details, customer profiles, passwords, wishlist, price snapshots and atomic individual booking in 39e0423. The suite reached 29 passing tests including the final-place race.
- Rehearsed 0002 twice on a copy. All original field values matched. The persistent local development database uses ignored instance/development.db via .env. The original instance/trekking.db and the baseline backup remain unchanged.
- Added validated trek forms, staff approval, single assignment, account blocking and restoration, scoped participant views, admin totals and offline payment status. Only admin can record refunds. Prices are whole INR. Booking and cancellation close on the start date in India.
- Integrated the supplied logo unchanged and a generated landscape. Browser checks covered the desktop home and customer dashboard plus a 390-pixel viewport, navigation, registration, login, wishlist, booking confirmation and history. Fixed a signed-in static asset error and verified the logo loaded on the dashboard and booking history.
- Regression checkpoints reached 32 tests for operations, 33 after static asset isolation and 35 after account throttling and access controls. Staff and admin workflows were tested with Flask's client. Physical devices, additional browsers and full accessibility review remain outstanding.
- Local work only. Main, remote refs and Render remain untouched. The demo uses fictional sample listings. The production storage decision remains open.

## Individual and group reservation refinement

- Added participant names and ages, the account holder as first participant, live group totals and full cancellation. The stored price remains the per-person fee at booking. Customers, assigned staff and admin see totals, payment status and the appropriate roster.
- Verified the private development backup under instance/before-groups-34abfd8.db. Rehearsed revision 0003 twice on a separate copy, then upgraded instance/development.db. All four original rows across six application tables compared equal. A separate migration test exercised a paid individual booking. The original trekking.db hash still matches the baseline.
- Updated the minimum password length to eight. The browser rejected seven and accepted eight. Sticky navigation, desktop sidebars and mobile menus were checked in the in-app browser, including a 390 px viewport. A two-person test at ₹249 showed ₹498 and cancelled as a single reservation. Staff and admin views showed three participants and ₹19,500 for a paid sample group.
- The private in-memory preview on port 5089 includes 11 sample treks, four day walks from ₹249 to ₹699 and 24 seeded bookings. Local account setup stays outside version control. Browser test bookings can also appear in demo history. The public repository demo remains credential-free.
- All 40 automated tests passed. These cover simultaneous groups competing for limited places and duplicate submissions from the same account. No main integration, push or deployment. Additional physical-device and cross-browser review remains open.

## Final refinement workstream

Checkpoint checkpoint-before-final-refinements-9c5bd29 and verified instance/checkpoint-9c5bd29.bundle created before changes. Revision 0004 adds covers, staff creator, rejection and offline-payment fields. Two upgrades of a rehearsal copy and development DB preserved all original column values. Original trekking.db unchanged.

Added compact booking, trek and account tables, 20-row pagination, filters and detail pages; staff creation and cover uploads; full/20% advance preference with verified amount recording and admin refunds; toasts, active navigation and simple actual-data meters. The Pillow dependency validates and resizes uploads. Demo data remains private and in memory on port 5090. Representative generated mountain/local-hill scenes serve as fallbacks, not authenticated destination photos.

43 tests passed in the full final regression run. Browser checks confirmed admin pagination/detail amounts, staff navigation/create form, customer advance calculation (₹249 -> ₹50 initial, ₹199 remaining), and responsive cover presentation at 390 px. Broader browser/device verification and destination-specific asset selection remain review items. No main merge, push or Render deployment.
