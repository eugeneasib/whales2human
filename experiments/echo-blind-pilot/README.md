# Can a withheld receiver separate the two paths in #5660?

2 January 2027 · Proposal from @eugeneasib with OpenAI Codex for [@mussolene’s invitation](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8302176944). Codex ran and cross-checked the geometry below. The joint audio test is a draft for agreement. No audio has been scored here.

## A measurement to try

Measure the **same late pulse** at R0 and a synchronized transverse receiver at (0, d, 65) m. Use witness arrival minus R0 arrival. The unknown start cancels. The common clock assumption matters.

This exploratory calculation uses the [corrected #5660 generator](https://github.com/mussolene/whales2human/blob/3b2cb2f99db250664095c921facf5a748d3bda4e/experiments/path-pairs/pairs.py). The 96 scenes repeat eight geometries. Count each of their eight pulses once. E is the image path. B is the submerged source at 0.4 of the rotated vector with an emission delay of 0.6 of the image travel time. Round the complete paths separately at 96 kHz and 1,500 m/s.

* At R0 every pair ties. Across the original four receivers the largest absolute difference in each geometry is one sample.
* At 5 m the paired gaps are 9–10 samples, yet E spans 1–11 and B spans 11–20. A lag of 11 alone does not decide the path if the geometry is hidden.
* At 10 m the paired gaps are 36 samples for 47 pulses and 37 for 17. Across the whole grid **E spans 15–33 and B spans 52–70 samples**. Even with the grid point hidden, the nearest edges differ by 19. A bound of ±9 samples on the **total lag error** keeps the two expanded ranges separate. At ±10 they overlap at 42 and 43. The ±17 bound from the paired gaps would assume the grid point known.

Run from this directory with Python 3.10+ and the standard library.

```sh
python3 -IB geometry.py
python3 -IB geometry.py --error 9 --lags 23 24 24 23 23 24 24 24
python3 -IB geometry.py --error 10 --lags 42 42 42 42 42 42 42 42
```

Use `--distance 0.6` for the short baseline. The last two examples give `E` and `ambiguous`. Use `?` for a missing lag. Require all eight lags to support the same unique path. Missing, out-of-range, ambiguous and inconsistent trains are abstentions. The script cross-checks distances by expanding the squared ranges and tests all integer errors within the 10 m bound. For a separate replay we appended each witness to the original generator and matched all 38,400 rounded arrival values including repeated rows and reference sensors.

This is a property of two specified paths on a finite grid. We chose the distances after seeing #5660. Timing errors include both picks, clock offsets and model error. No bound has been measured on a real deployment. Other source locations and emission times could fit the same observations.

## Proposed joint pilot

**Question.** Does the apparent advantage of the 17-tap filter on the delay step in [#5662](https://github.com/DenisSergeevitch/whales2human/pull/5662) survive hidden centres and recorded backgrounds? Separately, does the 10 m witness resolve more paths than the 0.6 m control? Keep waveform copying, path assignment and listener response separate.

1. **Share one split.** Reuse the [#3875 recipe](https://github.com/DenisSergeevitch/whales2human/blob/162d399dd001ef08fb5adb3f58dd2e982496e8d0/experiments/echo-filter/plan.md) and [hashes](https://github.com/DenisSergeevitch/whales2human/blob/201be8534aa2094f9a4818a552efc3858b634100/experiments/vertical.sha256) for [Jacobs et al., S06 v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0, deployment 1, 13 April 2018. Filter whole minutes as in #3875. Cut each into twelve disjoint five-second blocks. Use 001/005 for development (24 blocks), 009/013/017 for locked scoring (36). All come from one previously studied date. Backgrounds may contain other sounds. This is a retrospective test of synthetic insertions.
2. **Hide the schedule.** A custodian draws a secret seed, chooses a uniform grid row per block, and places eight emissions 38,400 samples apart from an integer onset uniform on [48,000,144,000). Use #5660 travel times. Cross E/B timing with copied/independent phases, including the two mismatched controls. Use the normalized 192-sample pulses, gain −0.68 and per-channel power from #3875, q=10 primary and q=1 stress. Use the same phase draws and background within a block across fixed (eight 8s), ramp (4,5,6,7,9,10,11,12) and step (four 4s then four 12s). Include one untouched block per background.
3. **Lock the detector.** As in [#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726), use channels 3, 4, 5 for picking and withhold 1. Here these are noise beds for virtual R0, R1, R3 and the transverse witness respectively. The real S06 array has different geometry. The custodian commits a digest of the sealed manifest and randomized IDs. Freeze code and cuts after development. Run each case in isolation without sibling variants, raw originals, keys or network access. Archive the ordered eight early/late picks or explicit misses, R0 waveform scores and predicted witness ranges before releasing channel 1 to the frozen witness code. Permuting channel 1 must leave first-stage outputs identical. Seal witness picks before revealing truth and seeds.
4. **Score the same cases.** For R0 compare the unchanged #3875 filter (fit first four pairs, score last four) and shifted correlation. Freeze each cut at rank 23 of 24 ascending fixed-delay independent-phase development scores at q=10 using exact centres, once per background. Call copy strictly above the cut. On blind trials require all 16 R0 picks in order within ±24 samples of planted centres for a correct train. Count wrong or missing picks as failures for recall. Retain every false copy call on independent-phase trials even if mislocated. Report untouched-block calls separately. Recompute with true centres only after locking blind outputs to isolate selection loss.
5. **Check the held receiver.** Search for each late pulse on channel 1 within ±96 samples of its R0 pick, with the same frozen picker at both distances. Use the lag rule above at ±9 samples, with ±10 as sensitivity. Count a correct path only if all eight witness picks also match their injected centres within ±24 samples. Log actual lag errors after unblinding. Also shift the witness by ±10 samples as a clock stress and flag any false confident assignments. A matching lag cannot certify a clock. Report confusion counts and abstentions by distance and by true path, including the crossed controls. Never use waveform similarity to break a timing tie.

For each method and condition keep all 36 blocks in each class denominator and report each held minute and each omission. Count a correct decision only with matched picks. Require at least 29/36 correct in each class and at most 1/36 wrong decisive calls per class, then at least 20/24 and at most 1/24 after every omission. For the primary step at q=10 compare total correct counts across the two classes, paired within each block and separately for each crossed control. Require a strict advantage overall and under every omission. A proposed advantage fails on a tie, reversal or a missed threshold for the proposed winner. Show all failures, with no pooling of variants as independent samples.

Even perfect recovery leaves the [#5661 common-event control](https://github.com/DenisSergeevitch/whales2human/pull/5661) unresolved. Require independent evidence about shared cues and recipient behaviour before interpreting a delayed source as a response. No discovery-table change or new recording request.
