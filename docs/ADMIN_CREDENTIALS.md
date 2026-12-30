# Private administrator configuration

Never put preferred credentials in chat, command arguments, source, tests, render.yaml or Git. New passwords use the existing application policy and are stored as secure password hashes.

## Private local demo entry

Run from the project root in a private interactive console.

```powershell
.venv/Scripts/python -m flask --app app_factory:migration_app configure-admin --demo
```

The username and both password entries are hidden. Confirm saving the local override at the final yes/no prompt. Only a username and password hash are written to ignored instance/demo-admin.json. The original database, development database and production are unchanged. Restart python -m instance.preview to apply the override to its single seeded admin. Temporary customer and staff accounts remain available. Demo records reset only when that in-memory preview is restarted.

## Existing local administrator

After backing up and migrating a private database copy, run configure-admin without --demo in a private console. It updates the one existing admin in place, retaining its ID. Declining confirmation changes nothing. It does not store plaintext credentials or print them.

## Render production

The confirmed service is Trekking-Management-Application in My Workspace. The existing ADMIN_USERNAME and ADMIN_PASSWORD keys were audited without retrieving values. Enter preferred values directly in Render's Environment editor. Preserve SECRET_KEY and every unrelated setting. Choose Save only while deployment approval is pending. New saved values are not active until a subsequent deployment.

Add the non-secret ADMIN_CREDENTIALS_REVISION with value 1 alongside the preferred username and password. On the next approved release after reviewed migrations, production startup applies that revision once to the existing administrator ID. Subsequent restarts with the same revision preserve the database credentials. Increment the revision when intentionally applying a later environment credential change. Existing accounts do not get reset on normal restarts.

This works on the current free Render service, which has no Dashboard Shell or SSH access. On a service with authenticated shell access, an explicit alternative is available.

```sh
python -m flask --app app_factory:migration_app configure-admin --from-env
```

Both paths validate the password policy and prevent a username that duplicates a customer/staff email. No preferred credentials are hardcoded, printed or saved in Git. The database stores a hash and the applied non-secret revision.

Revision 0006 adds a unique singleton column and a check constraint. The database rejects any second administrator or alternative singleton value. Migration refuses multiple pre-existing admins without deleting any of them. Revision 0007 tracks the applied environment revision. Earlier production records and credentials remain untouched until the reviewed release. Do not deploy merely to save credentials.

Verified [Render environment documentation](https://render.com/docs/configure-environment-variables) and [Shell compatibility](https://render.com/docs/ssh) during setup.
