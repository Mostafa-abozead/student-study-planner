# Engineering Decision 2 — Storage for attachments and database data

**Decision question:** Where should uploaded task attachments be stored, and where should the relational task data live?

## Alternatives

1. **Relational data on an EBS-backed PostgreSQL volume; attachment bytes in a private, versioned S3 bucket.** PostgreSQL stores only metadata (`TaskAttachment` row with object key, original filename, content type, size, timestamps); the file bytes use the stable key `tasks/<task_id>/attachment`. Downloads use a short-lived presigned GET URL redirect.
2. **Store attachment bytes on the same EBS volume (for example, a host directory bind-mounted into the `web` container).** This keeps everything on one storage service, but file sharing, backups, and version history become the application's or host's responsibility, and the web container needs a writable host mount.
3. **Store attachment bytes directly in PostgreSQL (`BYTEA`/large-object storage).** This keeps one transactional datastore, but increases database size and backup/restore footprint and does not provide S3 object versioning or presigned delivery.

## Criteria

| Criterion | Why it matters for this MVP |
|---|---|
| Durability and recovery | Database rows and uploaded files must survive container recreation and be easy to snapshot/restore. |
| Cost efficiency | Large binary files should not inflate every database backup; S3 Standard storage is appropriate for infrequent course documents. |
| Access control | Objects must remain private; access should be short-lived and not require static credentials in the app. |
| Version retention | Replacing an attachment should preserve the previous version for recovery/audit. |
| Simplicity | The application already uses PostgreSQL and can add a small boto3 helper without a new runtime service. |

## Sources

- AWS, *Using presigned URLs* — <https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html>.
- AWS, *Block Public Access* — <https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html>.
- AWS, *Using versioning in S3 buckets* — <https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html>.
- AWS, *Amazon EBS volume types* — <https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html>.
- CSE363 project specification, R4 and R5 (`docs/project-specification.pdf`).

## Evidence

- **Measured/observed (static repository inspection; not runtime):** `app/storage.py` uses boto3 with the default credential provider chain, `PutObject`, `GetObject`, and presigned `get_object` URL generation, with no static access keys and no S3 delete calls. `app/models.py` defines the one-to-one `TaskAttachment` metadata table. `app/routes.py` implements upload (`POST /tasks/<id>/attachments`) and download redirect (`GET /tasks/<id>/attachment`). `compose.ec2.yaml` bind-mounts `${EBS_DATA_DIR}` into PostgreSQL's data directory.
- **Measured/observed (captured screenshots, reviewed; not independently re-run):** EBS data volume `vol-026424a47d8678b69` 20 GiB attached (`MC-R4-01`); snapshot `snap-055ff8d0859a2e24e` completed (`MC-R4-02`); restored volume attached (`MC-R4-03`); mount shown (`MC-R4-04`); restored container row `EBS-PERSISTENCE-TEST` present (`MC-R4-05`); S3 versioning enabled and Block Public Access on (`MC-R5-02`, `MC-R5-03`); v1 (90 B) and v2 (124 B) uploads/download (`MC-R5-05`, `MC-R5-06`); two versions for `tasks/1/attachment` listed through role-authorized boto3 (`MC-R5-07`).
- **Estimated:** Storage cost is small for either EBS or S3 at this scale; see `MC-R8-11-cost-estimate.md`. EBS data is charged per provisioned GiB even when idle; S3 charges by stored bytes and requests.

## Choice and justification

Choose **alternative 1**: relational metadata and task rows in PostgreSQL on the attached EBS volume, while attachment bytes live in a private S3 bucket with versioning and Block Public Access enabled. The split matches access patterns: task rows need transactional queries and a small consistent database, while attachments are larger immutable-ish blobs retrieved by key, benefit from version history when replaced, and should not bloat database snapshots. Presigned URLs keep the bucket private and avoid embedding credentials in the browser. The capture `MC-R5-07` confirms that replacing an uploaded object retained the previous version. Compared with alternative 2, this avoids making file sharing, backup, and version history the application's or host bind-mount's responsibility; compared with alternative 3, it avoids increasing PostgreSQL size/backup footprint and provides S3 object versioning plus presigned delivery.

## Limitations

- The application has no user authentication; anyone who can reach a task detail page can upload, replace, or request download of that task's attachment. Presigned URLs limit link lifetime but do not provide per-user authorization.
- The application never deletes S3 objects or versions; replacing or deleting a task leaves old versions behind, so lifecycle/retention must be handled operationally.
- File validation checks filename extension and client-declared MIME type, not file contents.
- The required EBS restore volume/device mapping in the attached screenshots is not explicit (two 20 GiB devices are visible); the restore result is supported by combined screenshots plus the owner's 2026-12-17 confirmation that the required snapshot/restore test was successfully performed (T5 **PASS**, owner-confirmed execution; not independently re-executed during documentation closure). The explicit volume-ID→device→mount→bind→row transcript is not attached (`MC-R4-06` records the gap).
- If files needed direct in-container filesystem access or strong relational consistency with attachment writes, an EBS/object-store design would be reconsidered.
