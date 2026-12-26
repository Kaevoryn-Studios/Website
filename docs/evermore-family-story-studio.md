# EVERMORE Family Story Studio

## Entry points

- The Evermore landing page links to the Family Story Studio.
- The private Memory Vault navigation also links to the Studio.

## Six experiences
1. **Family Tree** — private person cards grouped by generation, with relationship, branch, optional dates, and a short written note.
2. **Life Story Timeline** — reads the account owner's written memories and orders them by meaningful date.
3. **Letters to Loved Ones** — saves a private `letter` memory in the existing Memory Vault table.
4. **Memory Cinema** — presents written memories one at a time; no generated voice, video, or AI likeness.
5. **Memory Garden** — displays the owner's `tribute` and `favorite_saying` memories as remembrance entries.
6. **Family Story Interviews** — guided prompts saved as `family_interview` written memories.

## Data and privacy
- Family Tree records live in `evermore_family_tree_people`, with owner-scoped RLS and authenticated CRUD.
- Letters, interviews, tributes, timeline, and cinema reuse `evermore_memories`; existing Vault RLS remains the access boundary.
- No public sharing, media uploads, voice cloning, likeness generation, or AI processing is enabled.
- This is a private written family directory, not identity verification, legal genealogy, proof of relationship, consent verification, beneficiary designation, or estate transfer.
- Family Tree is account-private and is not automatically shared with members of a shared album.

## Apply and verify
Apply `supabase/migrations/20261226000700_evermore_private_family_tree.sql` to the Infinity Accounts Supabase project. Verify RLS is enabled and that anonymous has no table privileges. Run website smoke and responsive browser checks.
