# Critique, round 2

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.07s |
| sync | 10.0 | 41/41 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 46 cues for 46 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 8.0 | 3.4 weighted events per 10 s, longest silence 7.9 s |
| variety | 8.3 | 42 source recordings, 40 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 20.6 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 5.0 | final -20.1 LUFS (the author's own balance is kept) |
| balance | 10.0 | median event peak +1 dB vs the original around it, big sounds +2 dB (whole-track gap +2 LU) (22 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 3 of 43 sounds sit more than 30 dB under the film's own sound in the mix (median -2 dB, after the ducking) |
| speech | 5.5 | 3 sound(s) in 3 moment(s) are within 3 dB of the voice or above it (1 above) even after ducking |
| low_end | 2.5 | 5 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 1.1 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 46 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 2.5 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. speech: 1 sound(s) around 2:03.00 ('hit x1.10' +17.0 dB vs the voice); lower them, shorten them, move into a pause (--voice-depth deep ducks by about 24 dB in speech: check the LUFS of *_sfx_ducked.wav before you use it)
2. low end: 'hit' at 13.87s piles onto the bass already there (-28 dB); lower it 6 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'thump' at 1:02.87 piles onto the bass already there (-25 dB); lower it 1 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.07s  'whoosh': brought 6 dB up to the perceived level of its role; the first sound of the film: the hook. Listen for: a thin recording lifted that far can turn harsh: is it clean? / does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.07s  'riser': its attack was moved 350 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  3.   27.83s  'hit x0.90': the highest peak of the film (-2 dBFS before the master); 1 sound(s) on top of the voice, -1.9 dB against it. Listen for: is it big without hurting on headphones, and does the music under it pump? / is every word still understood?
  4.   46.23s  the busiest two seconds (4 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  5.  2:03.00  'hit x1.10': 1 sound(s) on top of the voice, +17.0 dB against it. Listen for: is every word still understood?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 3

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.07s |
| sync | 10.0 | 41/41 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 46 cues for 46 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 8.0 | 3.4 weighted events per 10 s, longest silence 7.9 s |
| variety | 8.3 | 42 source recordings, 40 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 18.7 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.1 dBTP |
| loudness | 10.0 | final -16.1 LUFS (the author's own balance is kept) |
| balance | 10.0 | median event peak +1 dB vs the original around it, big sounds +2 dB (whole-track gap +2 LU) (22 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 3 of 43 sounds sit more than 30 dB under the film's own sound in the mix (median -2 dB, after the ducking) |
| speech | 5.5 | 3 sound(s) in 3 moment(s) are within 3 dB of the voice or above it (1 above) even after ducking |
| low_end | 5.5 | 3 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 1.1 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 46 sounds lose more than 6 dB; the film loses 0.1 LU in mono against 0.0 LU for the original (+0.1 added) |

**FIX**: lowest axis 5.5 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. speech: 1 sound(s) around 2:03.00 ('hit x1.10' +13.2 dB vs the voice); lower them, shorten them, move into a pause (--voice-depth deep ducks by about 24 dB in speech: check the LUFS of *_sfx_ducked.wav before you use it)
2. low end: 'hit' at 1:37.43 piles onto the bass already there (-24 dB); lower it 1 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'thump' at 1:43.50 piles onto the bass already there (-30 dB); lower it 1 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.07s  'whoosh': brought 6 dB up to the perceived level of its role; the first sound of the film: the hook. Listen for: a thin recording lifted that far can turn harsh: is it clean? / does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.07s  'riser': its attack was moved 350 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  3.   27.83s  'hit x0.90': the highest peak of the film (-2 dBFS before the master); 1 sound(s) on top of the voice, -1.9 dB against it. Listen for: is it big without hurting on headphones, and does the music under it pump? / is every word still understood?
  4.   46.23s  the busiest two seconds (4 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  5.  2:03.00  'hit x1.10': 1 sound(s) on top of the voice, +13.2 dB against it. Listen for: is every word still understood?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 4

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.07s |
| sync | 10.0 | 41/41 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 46 cues for 46 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 8.0 | 3.4 weighted events per 10 s, longest silence 7.9 s |
| variety | 8.3 | 42 source recordings, 40 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 18.6 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.2 dBTP |
| loudness | 10.0 | final -16.1 LUFS (the author's own balance is kept) |
| balance | 7.0 | median event peak +2 dB vs the original around it, big sounds +2 dB (whole-track gap +2 LU) (21 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 3 of 43 sounds sit more than 30 dB under the film's own sound in the mix (median -2 dB, after the ducking) |
| speech | 7.0 | 2 sound(s) in 2 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 8.5 | 1 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 1.2 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 46 sounds lose more than 6 dB; the film loses 0.1 LU in mono against 0.0 LU for the original (+0.1 added) |

**FIX**: lowest axis 7.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. pacing: nothing happens between 1:11.17 and 1:19.03 (7.9 s)
2. balance: sounds sit +2 dB over the original around them: they bury the voice/music, lower with --sfx-trim-db or --voice-safe
3. hierarchy: 'whoosh' at 24.43s is 13 dB quieter (perceived level) than the other whoosh sounds: a thin recording, pick a fuller one (search.py --role whoosh --sheet) or raise it

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.07s  'whoosh': brought 6 dB up to the perceived level of its role; the first sound of the film: the hook. Listen for: a thin recording lifted that far can turn harsh: is it clean? / does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.07s  'riser': its attack was moved 350 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  3.   27.83s  'hit x0.90': 1 sound(s) on top of the voice, -1.9 dB against it; the highest peak of the film (-2 dBFS before the master). Listen for: is every word still understood? / is it big without hurting on headphones, and does the music under it pump?
  4.   34.00s  'glitch': the quietest by perceived loudness among the sounds that are not ticks. Listen for: can it be heard at all?
  5.   46.23s  the busiest two seconds (4 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 5

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.07s |
| sync | 10.0 | 43/43 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 48 cues for 48 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 8.3 | 3.5 weighted events per 10 s, longest silence 7.4 s |
| variety | 8.4 | 44 source recordings, 42 families in 48 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 18.9 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.3 dBTP |
| loudness | 10.0 | final -16.2 LUFS (the author's own balance is kept) |
| balance | 10.0 | median event peak +0 dB vs the original around it, big sounds +0 dB (whole-track gap +4 LU) (21 event(s) on speech left to the speech axis) |
| audibility | 8.7 | 4 of 44 sounds sit more than 30 dB under the film's own sound in the mix (median -4 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 7.0 | 2 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 1.4 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 48 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 7.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. low end: 'hit' at 1:37.43 piles onto the bass already there (-33 dB); lower it 4 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
2. low end: 'hit x0.80' at 1:50.53 piles onto the bass already there (-27 dB); lower it 5 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. hierarchy: 'whoosh' at 24.43s is 13 dB quieter (perceived level) than the other whoosh sounds: a thin recording, pick a fuller one (search.py --role whoosh --sheet) or raise it

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.07s  'whoosh': brought 6 dB up to the perceived level of its role; the first sound of the film: the hook. Listen for: a thin recording lifted that far can turn harsh: is it clean? / does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.07s  'riser': its attack was moved 350 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  3.   34.00s  'glitch': the quietest by perceived loudness among the sounds that are not ticks. Listen for: can it be heard at all?
  4.   46.23s  the busiest two seconds (4 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  5.  1:11.17  'hit x1.20': the highest peak of the film (-2 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  -> /private/tmp/claude-501/s/038967627487/scratchpad/sfxwork/result/listen.wav: the 5 in this order, 3 s each

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 6

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.07s |
| sync | 10.0 | 43/43 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 48 cues for 48 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 8.3 | 3.5 weighted events per 10 s, longest silence 7.4 s |
| variety | 8.4 | 44 source recordings, 42 families in 48 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 18.6 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.3 dBTP |
| loudness | 10.0 | final -16.2 LUFS (the author's own balance is kept) |
| balance | 10.0 | median event peak +0 dB vs the original around it, big sounds +0 dB (whole-track gap +4 LU) (21 event(s) on speech left to the speech axis) |
| audibility | 8.7 | 4 of 44 sounds sit more than 30 dB under the film's own sound in the mix (median -4 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 10.0 | 0 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 1.5 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 48 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**PASS**: lowest axis 8.3 (every axis must reach 8; ok to show)

Nothing blocks showing it. If there is time, the cheapest polish:
1. hierarchy: 'whoosh' at 24.43s is 13 dB quieter (perceived level) than the other whoosh sounds: a thin recording, pick a fuller one (search.py --role whoosh --sheet) or raise it
2. hierarchy: 'hit x1.10' at 2:03.60 is 9 dB quieter (perceived level) than the other hit sounds: a thin recording, pick a fuller one (search.py --role hit --sheet) or raise it

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.07s  'whoosh': brought 6 dB up to the perceived level of its role; the first sound of the film: the hook. Listen for: a thin recording lifted that far can turn harsh: is it clean? / does it land with the picture at once, and is it clearly there under the music or the voice?
  2.   13.07s  'riser': its attack was moved 350 ms so that it lands on the moment. Listen for: does the lead-in still read as part of the sound?
  3.   34.00s  'glitch': the quietest by perceived loudness among the sounds that are not ticks. Listen for: can it be heard at all?
  4.   46.23s  the busiest two seconds (4 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  5.  1:11.17  'hit x1.20': the highest peak of the film (-2 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  -> /private/tmp/claude-501/s/038967627487/scratchpad/sfxwork/result/listen.wav: the 5 in this order, 3 s each

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).