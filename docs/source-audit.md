# Eric source reconciliation

Run `python3 scripts/source_audit.py > /tmp/shaul.json` from the repository root. This read-only inventory follows the public YouTube references used by report_authoring_coverage. A link does not certify completeness, unique ownership or attribution. Multiple references need inspection before any reassignment. The separate quality command remains the acceptance gate.

At 8a570a2 there are 930 linked videos out of 958. Of 28 gaps, 21 have non-expository classifications. Five have unavailable records only (5DwytpFiKYc, DgWLnsUmDcM, Sdnjwi67bxY, fD1lFuadSTA, scYLRRQz0Tg). These are provider outcomes, not evidence of permanent loss. Two Romans sources have successful batch records alongside failures (mjo6EdF3RPs, 1821 segments and hXBq_VelTJc, 1452). Check authorized transcripts and lane ownership before ingestion. The incomplete introduction p7Tu9dJAgN0 now has a reference, which does not establish a complete recording.

The gate checks 683 notes. All 66 failing notes lack the required traceability map, 57 fall below 300 words, 55 lack thematic development and 8 rely on an initial reading. These 186 failures remain open without exceptions. Do not fill them with generated prose. Verify each map against the public lesson and keep quotations distinct from interpretation.

New VTT imports retain cue starts at the index's whole-second precision. Each cue stays separate, including repeated text in rolling subtitles. Check overlaps against audio before quoting. Provider metadata describes retrieval only.

## Public checks

The separate `public_checks` section reads the eight observations in
`data/eric-caption-observations.json`. Times are provider observations in Unix
milliseconds. A private response has no track measurement. Four public
recordings listed no captions, including two uploaded by other channels.
Playlist membership alone cannot establish the speaker. Both Romans recordings
have Spanish automatic caption counts matching the batch logs. The final cue
also reaches the end of the 1,363-second Haftarah introduction. That is
consistent with a complete introduction, without establishing whether a
longer lesson exists. These observations grant no publication rights and
change neither the note counts nor the original recovery history.

## Remediation inventory

Run `python3 scripts/remediation_inventory.py` to check the snapshot in
`data/transcript-note-remediation.json` against the current quality findings.
After a reviewed batch, run the command with `--write` and inspect the diff.
The date changes only when a rebuild changes the inventory. An unknown finding
stops the rebuild before any data is written.

A matching snapshot means each finding is recorded. The separate command
`python3 scripts/check_transcript_note_quality.py` still fails for unresolved
notes. An absent map needs the lesson argument and its treatment in the note.
A heading alone cannot establish that link. Word deficits and missing thematic
development also require editorial work. Leave those findings open during the
review pause. Preserve public credits and confirm the teacher before attributing
lessons outside the registered inventory.
