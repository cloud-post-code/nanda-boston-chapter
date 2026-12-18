# Chapter node

This service is [`nanda-chapter-kit`](https://github.com/Sharathvc23/nanda-chapter-kit)
(MIT, by Sharath VC), deployed unmodified from the commit pinned in `Dockerfile`.
`entrypoint.sh` is the kit's own `deploy/entrypoint.sh`.

It gives the Boston chapter its protocol layer: agent-owned `did:key` identity, the
signed join document, the AI Catalog, A2A mailboxes, connect codes, council admission,
the signed brief and NANDA Index registration. The member app stores each member's
`chapter_agent_id` so a person, their agent and their catalog entry stay linked.

## Railway

- Defined as the `chapter` service in `.railway/railway.ts`; deployed with
  `railway up ./chapter --path-as-root --service chapter`.
- One replica, a volume mounted at `/data` (the state is SQLite: single writer).
- Variables: see `.env.example`. Set `CHAPTER_SEED_PASSPHRASE` before the first boot.
- After the first boot read the DID from `/health` and set `CHAPTER_EXPECT_DID`.

## Operating it

Run the kit's CLI inside the service (`railway ssh`):

```
nanda-chapter council new-reviewer
nanda-chapter connect-code --label "Jane Doe"
nanda-chapter brief publish
nanda-chapter index register   # then: index challenge (DNS TXT), index verify
```
