# Romans caption timing audit

The public Spanish automatic tracks on [hXBq_VelTJc](https://www.youtube.com/watch?v=hXBq_VelTJc&t=1316s) and [mjo6EdF3RPs](https://www.youtube.com/watch?v=mjo6EdF3RPs&t=4326s) contain 1,452 and 1,821 cues respectively. The links start near the longest uncovered interval for each lesson. Listen around those boundaries before attributing words to the speaker.

The first timeline has 286.118 seconds without captions through the last cue. The second has 156.862 seconds. Silence can explain such gaps. Overlapping rolling captions are common, so adding cue durations overstates coverage. Neither the end time nor the cue count proves transcription accuracy.

To reproduce the timing audit, obtain public Spanish cue metadata for each video from Firecrawl's YouTube video transcript endpoint in ascending pages of 500. Discard all speech. For each page, map video_id to id, total_segments to total, language_code to language and observed_at_ms to observed. Preserve page and kind. Set times to the ordered list of [start_ms, duration_ms] pairs. Pipe the JSON array of pages to `python3 scripts/caption_coverage.py`. Compare timing_sha256 with `data/romans-caption-coverage.json`. Retrieval times vary.

The report uses half-open intervals from zero through the last cue. longest_gap_ms gives the start and end of the longest uncovered interval. Uncovered time after the last cue is unknown. The timing digest excludes text and does not establish reuse rights. Keep both sources pending until the authorized lesson, lane assignment, credits and editorial checks have been reviewed.
