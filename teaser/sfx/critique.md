# Critique, round 1

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.07s |
| sync | 10.0 | 45/45 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 50 cues for 50 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.4 | 3.9 weighted events per 10 s, longest silence 5.9 s |
| variety | 8.3 | 46 source recordings, 43 families in 50 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 17.6 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.3 dBTP |
| loudness | 10.0 | final -16.2 LUFS (the author's own balance is kept) |
| balance | 10.0 | median event peak -0 dB vs the original around it, big sounds +0 dB (whole-track gap +4 LU) (19 event(s) on speech left to the speech axis) |
| audibility | 9.7 | 1 of 40 sounds sit more than 30 dB under the film's own sound in the mix (median -3 dB, after the ducking) |
| speech | 1.0 | 7 sound(s) in 7 moment(s) are within 3 dB of the voice or above it (7 above) even after ducking |
| low_end | 10.0 | 0 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 1.4 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 50 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. speech: 1 sound(s) around 1:00.77 ('whoosh' +9.0 dB vs the voice); lower them, shorten them, move into a pause (--voice-depth deep ducks by about 24 dB in speech: check the LUFS of *_sfx_ducked.wav before you use it)
2. speech: 1 sound(s) around 23.17s ('whoosh' +6.6 dB vs the voice); lower them, shorten them, move into a pause (--voice-depth deep ducks by about 24 dB in speech: check the LUFS of *_sfx_ducked.wav before you use it)
3. speech: 1 sound(s) around 0.07s ('whoosh' +3.0 dB vs the voice); lower them, shorten them, move into a pause (--voice-depth deep ducks by about 24 dB in speech: check the LUFS of *_sfx_ducked.wav before you use it)

Every moment on top of the voice (speech axis):
     0.07s  1 sound(s)  'whoosh' +3.0 dB vs the voice -> lower by 7 dB, shorten, or move into a pause
     7.17s  1 sound(s)  'wipe' +0.1 dB vs the voice -> lower by 4 dB, shorten, or move into a pause
    23.17s  1 sound(s)  'whoosh' +6.6 dB vs the voice -> lower by 11 dB, shorten, or move into a pause
   1:00.77  1 sound(s)  'whoosh' +9.0 dB vs the voice -> lower by 13 dB, shorten, or move into a pause
   1:21.07  1 sound(s)  'thump' +1.5 dB vs the voice -> lower by 6 dB, shorten, or move into a pause
   1:36.97  1 sound(s)  'hit' +0.8 dB vs the voice -> lower by 5 dB, shorten, or move into a pause
   2:00.27  1 sound(s)  'hit x1.10' +1.7 dB vs the voice -> lower by 6 dB, shorten, or move into a pause

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.07s  'whoosh': brought 6 dB up to the perceived level of its role; the first sound of the film: the hook. Listen for: a thin recording lifted that far can turn harsh: is it clean? / does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.07s  'riser': its attack was moved 350 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  3.   44.80s  the busiest two seconds (4 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.  1:00.77  'whoosh': 1 sound(s) on top of the voice, +9.0 dB against it. Listen for: is every word still understood?
  5.  1:09.83  'hit x1.10': the highest peak of the film (-3 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 2

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.07s |
| sync | 10.0 | 45/45 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 50 cues for 50 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.4 | 3.9 weighted events per 10 s, longest silence 5.9 s |
| variety | 8.3 | 46 source recordings, 43 families in 50 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 16.8 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.2 dBTP |
| loudness | 10.0 | final -16.2 LUFS (the author's own balance is kept) |
| balance | 10.0 | median event peak -2 dB vs the original around it, big sounds -0 dB (whole-track gap +5 LU) (19 event(s) on speech left to the speech axis) |
| audibility | 9.7 | 1 of 40 sounds sit more than 30 dB under the film's own sound in the mix (median -5 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 10.0 | 0 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 1.4 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 50 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**PASS**: lowest axis 8.3 (every axis must reach 8; a new film needs at least 3 rounds)

Nothing blocks showing it. If there is time, the cheapest polish:
1. hierarchy: 'whoosh' at 1:00.77 is 14 dB quieter (perceived level) than the other whoosh sounds: a thin recording, pick a fuller one (search.py --role whoosh --sheet) or raise it

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.07s  'whoosh': brought 6 dB up to the perceived level of its role; the first sound of the film: the hook. Listen for: a thin recording lifted that far can turn harsh: is it clean? / does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.07s  'riser': its attack was moved 350 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  3.   44.80s  the busiest two seconds (4 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.  1:00.77  'whoosh': the quietest by perceived loudness among the sounds that are not ticks. Listen for: can it be heard at all?
  5.  1:09.83  'hit x1.10': the highest peak of the film (-3 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).