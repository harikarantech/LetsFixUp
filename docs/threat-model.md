# LetsFixUP AI — Security, Privacy & Threat Model

## Key Controls
1. **Credential & Session Hardening**: Passwords hashed using Argon2id; short-lived JWT access tokens (30 min) paired with revocable/rotatable refresh tokens.
2. **Untrusted Media Pipeline**: All uploads undergo magic-byte signature verification, MIME type enforcement (`image/jpeg`, `image/png`, `image/webp`), size caps (10 MB), safe Pillow decoding, and full EXIF metadata stripping (removing device serials and hidden camera tags) before private bucket persistence.
3. **Location Privacy & PII Minimization**: Reporter email/phone are never exposed on public/community endpoints. Public nearby views coarsen coordinates (~110m precision) unless the caller is an authorized municipal reviewer scoped to that service area.
4. **AI Governance & Prompt Injection Defense**: Citizen text is sanitized and treated strictly as untrusted data. AI outputs act solely as decision-support recommendations; automated rejection or offender identification is prohibited by design.
5. **Immutable Audit Trail**: Every status change, assignment, duplicate merge confirmation, and verification writes an append-only row in `status_events` and `audit_events`.
