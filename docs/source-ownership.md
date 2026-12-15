# Reviewing shared transcript IDs

Run `node scripts/source-ownership.mjs` from the repository root. The JSON lists YouTube IDs mentioned by multiple tracked content notes. Each path appears once per ID. The conflict count includes only IDs declared by multiple notes in frontmatter under `source_id` or `source_ids`. Other mentions appear under `referenceOnly`. The report reads working tree content and never edits a note.

Check the recording, authoring lane and credits before deciding which declarations are appropriate. A shared ID alone cannot establish that two notes duplicate one another. Preserve supporting citations. Recheck the report and run `python3 scripts/check_transcript_note_quality.py` after editorial review. The report does not grant quality exceptions.
