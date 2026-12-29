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
