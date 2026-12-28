# Experimental data repository: reflective infrared opening detector

**Digital Systems Design — Group 35**  
**Experimental campaign:** 25 November – 2 December 2026  
**Scope:** characterization and evaluation of the clip-mounted reflective infrared detector for a cardboard medication package, followed by recorded integrated-system functional tests. Dates of the integrated tests are not specified in the workbook.

## 1\. Start here

Please read these documents in order:

1. [Opening\_Detection\_Mechanism.pdf](Opening_Detection_Mechanism.pdf) — original design rationale, physical definition of an opening, proposed detection logic, metrics and validation requirements.
2. [Final\_Sensor\_Experimental\_Report.pdf](Final_Sensor_Experimental_Report.pdf) — experimental methods, quantitative results, threshold selection and limitations.
3. [Group35\_Integrated\_Test\_Results.xlsx](Group35_Integrated_Test_Results%282%29.xlsx) — original integrated-tests record, including the test protocol and recorded opening/disturbance and operating-logic outcomes.
4. This README — instructions for locating and interpreting the original and processed data, including the distinction between the early and final prototypes and the integrated system.

The repository documents the sensor characterization campaign (Phase B) and the subsequent integrated-system functional tests. The integrated workbook is separate evidence about the system-level behaviour of the detector, Node, Hub and reminder/state logic; it is not part of the B09 fixed-threshold dataset. Detection of an opening indicates potential access to medication; it does not demonstrate retrieval or ingestion.

## 2\. Directory organization

|Directory|Contents|
|-|-|
|`01\\\_Optical\\\_Characterization`|Original bench ADC logs (B00 and B01), setup images and photographs.|
|`02\\\_Package\\\_Integration`|Original package-mounted angle and preliminary threshold tests (B03 and B04).|
|`03\\\_Arduino\\\_Video\\\_Experiments`|B05 serial logs, original regular-cycle videos, available transition CSVs and frame contact sheets.|
|`04\\\_Offline\\\_Algorithm\\\_Development`|All processed Phase B bench data, manual annotations, 45° ground truth, aligned ADC samples, B08 algorithm-screening results and replay script.|
|`05\\\_Final\\\_Prototype`|B09 original logs and videos, transition/frame timing data, contact sheets and historical acquisition sketch.|
|`06\\\_Final\\\_Performance\\\_Analysis/01\\\_B09\\\_joint\\\_analysis`|Independent 75° ground truth, threshold-specific aligned datasets and matched events, pooled and per-trial metrics, threshold and synchronization sensitivity sweeps.|
|`07\\\_Excluded\\\_and\\\_Diagnostic\\\_Runs`|Reversed mounting (ALT), preliminary B09-R01, interrupted acquisition and electrical fault recordings. These are retained for transparency, not pooled as valid independent trials.|
|`08\\\_Figures`|Paper-ready figures, additional exploratory plots and the CSV tables used to support plotting. Authoritative numerical analysis tables are in folders 04 and 06.|

`File\\\_source\\\_ledger.csv` maps historical raw filenames to current repository paths.

## 3\. Experiment identifiers and chronology

|Identifier|Date|Experiment and role|
|-|-|-|
|B00|25 Nov|Preliminary receiver characterization; early trace has no confirmed condition. B00 is an administrative label.|
|B01.1|25 Nov|Covered receiver, four dark-baseline recordings.|
|B01.2|25 Nov|Uncovered receiver, three ambient-light recordings; TX off.|
|B01.3|25 Nov|Optical isolation: unshielded, power-off, loose and fixed separators, reflected target, B/C orientation with shortened separator. B: TX towards operator; C: reverse.|
|B01.4|25 Nov|Long (\~4 mm) and short (\~1 mm) separator distance sweeps; original ruler coordinates are not calibrated optical gaps.|
|B03 E1/E2, R01–R05|25 Nov|Static and dynamic package-mounted tests at nominal 0°, 45°, 90°, varying handling and placement. E denotes exploratory acquisition, R denotes run; retain original identifiers despite gaps.|
|B04|25 Nov|Threshold screening during handling. Working threshold 435 (10-bit ADC).|
|Diagnostic fault 1|26 Nov|Common supply conductor instability and reported repair.|
|B05 R02–R05|27 Nov|Arduino Uno video-annotated regular cycles, 45° physical reference. R05 under reduced lighting. ALT reverse orientation excluded. R06 and final fault diagnostic excluded.|
|B08|27 Nov|Offline replay and parameter screening using B05; fixed 430 retained at this development stage.|
|B09 R01–R04|1 Dec|Final soldered ESP32-C3 detector. R01 preliminary and excluded; R02/R03 live threshold 3443; R04 live threshold 3800.|
|B09 joint analysis|2 Dec|Joint replay at 3443 and threshold sweep; 75° physical reference.|
|Integrated tests (P, N, F scenarios)|Date not stated|Recorded positive/negative opening scenarios and end-to-end operating-logic checks, kept separate from B09.|

### B05 recording map (folder 03)

|Run|Raw log in `01\\\_Raw\\\_serial\\\_logs/`|Video in `02\\\_Original\\\_videos/`|Complete evaluated cycles|
|-|-|-|-:|
|R02|`B05\\\_R02\\\_and\\\_ALT\\\_Shared\\\_Recording.txt`|`b05.angles video.mp4`|7|
|R03|`B05\\\_R03\\\_Normal\\\_Light.txt`|`b05.angles video3.mp4`|9|
|R04|`B05\\\_R04\\\_Normal\\\_Light.txt`|`b05.angles video4.mp4`|13|
|R05|`B05\\\_R05\\\_Low\\\_Light.txt`|`b05.angles low light.mp4`|12|

The shared R02 log contains ALT in its early portion, an unaligned middle portion and the valid R02 recording in its late portion. The ALT video is preserved in folder 07. The two orientations are confounded by hand obstruction; the exclusion is a development decision, not an isolated comparison of orientation. Incomplete cycles and initial handling were excluded from matched-duration analysis. The four evaluated runs provide 41 complete matched physical cycles. At threshold 430, the pooled duration MAE is 113.7 ms and sample-state agreement 92.48% (172.4 ms and 91.75% at 435).

### B09 recording map (folder 05)

|Run|Raw log in `01\\\_Raw\\\_serial\\\_logs/`|Video in `02\\\_Original\\\_videos/`|Live threshold|Physical events|
|-|-|-|-:|-:|
|R02|`B09\\\_R02\\\_Threshold\\\_3443.txt`|`video2.mp4`|3443|13|
|R03|`B09\\\_R03\\\_Threshold\\\_3443.txt`|`video3.mp4`|3443|20|
|R04|`B09\\\_R04\\\_Threshold\\\_3800.txt`|`video4.mp4`|3800|22|

R04 was replayed at 3443 using its raw ADC values; it is **not** a live acquisition at 3443. Initial clip stabilization is excluded from the evaluated R04 window (video time <9.5 s). R01 remains in folder 07.

## 4\. Measurement and analysis conventions

* **ADC:** dimensionless digital counts, not measured optical power or flap angle. Arduino Uno uses nominal 10-bit conversion (0–1023), ESP32-C3 12-bit (0–4095). Thresholds cannot be directly compared across devices. Both regular-cycle acquisition stages use nominal 20 Hz (50 ms). Earlier bench logs typically use nominal 10 ms.
* **Decision rule:** OPEN when ADC < threshold; CLOSED otherwise. The reported sensor evaluation uses a single threshold in both directions, without hysteresis, filtering or temporal persistence. This is separate from the proposed access-event state machine in the design document.
* **Physical reference:** independent Tracker annotations identify the first frame at or above the chosen angular boundary during opening, and the first frame below it during closing. OPEN intervals are half-open `\\\[t\\\_open, t\\\_close)`; the rest is CLOSED. The provisional earlier boundary was 45° (B05/B08); the final boundary is 75° (B09), consistent with comfortable access to the tested blister. Angles are projected 2D measurements. A switching-angle estimate is the angle at an estimated digital transition, not independent ground truth.
* **Time:** serial timestamps are elapsed microcontroller milliseconds (or seconds when the column explicitly indicates seconds). Video time is relative to the beginning of each video. B09 uses `video time = elapsed microcontroller time + offset` with R02 +3.910 s, R03 +2.136 s, R04 −0.900 s. Serial rendering and video frame granularity introduce uncertainty. The first change on the last serial-monitor line provided an alignment reference; it does not define the physical opening angle. B05 alignment has a separate run-specific offset recorded in the aligned CSVs.
* **Event matching:** one-to-one temporal overlap between contiguous predicted OPEN intervals and annotated physical OPEN intervals. TP = matched event, FP = unmatched predicted event, FN = unmatched physical event. Fragmentation may generate additional FP events. Sample-level metrics compare individual synchronized states and have their own confusion matrix.
* **Metrics:** event precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN). Sample specificity = TN/(TN+FP). Duration error = predicted minus reference duration; latency = predicted minus reference transition time; positive means late or longer. MAE is the mean absolute error. Duration/latency statistics are conditional on matched events; missed events are not assigned a zero error. B09 duration and latency CSV values are in seconds; B08 final metric values for errors are in milliseconds. B09 `precision`, `recall`, `f1` without the `event\\\_` prefix are sample-level ratios (0–1); `event\\\_\\\*` refers to events.

## 5\. Principal results and interpretation

At the retained threshold of 3443, the joint B09 analysis covers 55 physical events, 53 detected events and 3,715 evaluated samples. There are 51 event TP, two FP, and four FN. Event precision is 96.23%, recall 92.73%, F1 94.44%; sample accuracy is 87.54%.

|Metric|3443 (retained)|3900 (alternative)|
|-|-:|-:|
|Event precision|96.23%|98.21%|
|Event recall|92.73%|100%|
|Event F1|94.44%|99.10%|
|Sample specificity|92.41%|85.25%|
|Matched-event duration MAE|259 ms|309 ms|

The alternative improves event recognition but reduces correct CLOSED-sample classification and increases matched-event duration error. The retained 3443 is an engineering operating point, not an objectively optimal threshold. These repeated development recordings are not independent validation data, and the design targets of recall and F1 ≥95% are not met at 3443. Negative-trial event FPR, the full latency target and six-hour node current consumption were not established by the sensor campaign; see Section 6 for the separate integrated-test evidence. No inference of actual medication ingestion is made.

## 6\. Integrated-system functional tests

**Source:** `Group35\\\_Integrated\\\_Test\\\_Results(2).xlsx` (repository root). The workbook is the original test register; the results below are counted directly from its recorded rows, not from its broken Dashboard formulas. The workbook's Instructions sheet specifies active IR sensing, flap-mounted geometry, an ADC threshold of 3443, the 75° access criterion, predefined ten-second negative-trial observation intervals and separate planned functional, communication, fault and power tests. The actual firmware version, confirmation/rearming durations and accelerated/production timing settings remain unspecified in the workbook.

### 6.1 Opening and disturbance trials

`Opening trials` contains 40 rows (Excel rows 2–41) marked Valid: 20 positive and 20 negative by recorded independent ground truth. Row 42 contains only a note and is not a trial. All 40 rows describe indoor lighting, inserted blister and connection to a PC; numerical supply voltage and distance are blank. They do not establish coverage of the planned lighting, blister-position, voltage or operator variations.

|Scenario|Ground truth|Recorded rows|Correct ID/dose? Yes/No|Reminder/FSM OK? Yes/No|
|-|-|-:|-:|-:|
|P01 — normal opening|OPEN|10|10/0|10/0|
|P04 — opening during handling|OPEN|5|5/0|5/0|
|P04 — opening with small flap held at 90°|OPEN|5|5/0|5/0|
|N01 — static closed, 10 s|CLOSED|10|10/0|10/0|
|N02 — ordinary handling, no valid opening (during scheduled window)|CLOSED|5|0/5|5/0|
|N05 — partial opening below access threshold (during scheduled window)|CLOSED|5|0/5|5/0|
|**Total**|**20 OPEN / 20 CLOSED**|**40**|**30/10**|**40/0**|

### 6.2 Operating logic

`Operating logic` contains 35 listed rows. Thirty rows have a recorded PASS, none have a recorded FAIL, and five F06 rows are unscored (Valid is entered, but Actual result and Result are blank). These five are not counted as either passes or failures.

|Scenario|Recorded outcome|Completed / listed|
|-|-|-:|
|F01 — therapy configuration (scan, pair, schedule)|Correct configuration|5/5 PASS|
|F02 — scheduled wake-up from deep sleep|Wake on schedule|5/5 PASS|
|F04 — delayed response after escalation|TAKEN; escalation stops|5/5 PASS|
|F05 — missed dose|MISSED on Hub|5/5 PASS|
|F06 — opening outside monitoring window|Expected no TAKEN; no result recorded|0/5 scored|
|F09 — box left open|No duplicate|5/5 PASS|
|F10 — repeated opening in the same window|No duplicate dose|5/5 PASS|
|**Total**|**30 PASS, 0 FAIL, 5 unscored**|**30/35 scored**|

### 6.3 Limitations and workbook conventions

* The Dashboard contains invalid `#REF!` references to deleted or unavailable ranges/sheets; its automatic opening, communication, fault and power summaries must not be used. The recorded source rows, not the Dashboard targets or formulas, support the counts above.
* Physical opening, Node detection, Hub receipt and operating-logic latency fields are blank. Detection within 500 ms and end-to-end delivery within 1000 ms are therefore not assessable. Missing observations are not zero latency.
* No separate communication, fault or endurance/power worksheets or quantitative outcomes are supplied in this workbook. The planned communication/fault/power counts and six-hour current targets are not measured results.
* Integrated functional observations and the B09 sensor metrics address different tasks. Keep the 55 B09 physical events, their associated ADC/Tracker data, and the 40 integrated opening/disturbance trial rows separate. Passing a firmware/Hub check is not confirmation of medication retrieval or ingestion.

## 7\. Reproducibility and completeness

* Original measurements are kept as TXT logs and MP4 videos; folder 04 preserves the processed data, manual distance labels, annotated angles and independent crossing timestamps, which cannot all be recovered automatically from the originals. The original source ledger in folder 04 uses historic filenames; `File\\\_source\\\_ledger.csv` maps these to the current names.
* Folder 06 is the authoritative B09 quantitative analysis. `B09\\\_joint\\\_threshold\\\_sweep.csv` has 152 evaluated settings (3300–4050 in steps of five plus 3443). `B09\\\_joint\\\_per\\\_trial\\\_metrics.csv` contains the per-run results; `B09\\\_synchronization\\\_sensitivity.csv` records the common-offset scenario analysis. `B09\\\_R0\\\*\\\_75deg\\\_crossings.csv` are independent physical references. R04 at 3443 is present in joint metrics, but no standalone R04-at-3443 aligned/matched CSV was archived; the original 3800 aligned file and raw log allow replay.
* A duplicate unshielded log (original `20261125-160934`) was removed; it was byte-identical to the retained R02 acquisition (`B01.3\\\_Unshielded\\\_R02.txt`). Original B03-R03 log (`20261125-183418`) was unavailable; `B03\\\_R03.csv` and its capture statistics remain. All other unique identified serial logs (35) are included.
* Nine original videos are included. The early qualitative video and large frame bundles were omitted in the revised submission; the quantitative-evaluation videos, contact sheets, candidate timing tables and manual annotation data remain.
* The original Tracker project files and exact flashed firmware versions are unavailable. `05\\\_Final\\\_Prototype/05\\\_Source\\\_code/B09\\\_historical\\\_user\\\_pasted\\\_sketch.ino` preserves the historical sketch logic; it is not asserted to be the exact working firmware that produced the logs. The design PDF describes proposed logic and requirements, not proof that every requirement was implemented or validated.
* Figures in folder 08 are retained as submitted, including original and revised versions of the ADC traces and threshold trade-off. In figure labels “Trial 1/2/3” correspond to B09-R02/R03/R04 respectively. The latest combined threshold-selection figure uses sample specificity (not sample accuracy). The color bands on the revised trace show agreement/disagreement within physical OPEN spans, not all CLOSED-sample errors.

For evaluating the reported conclusions, use the compiled final report, underlying CSV datasets and integrated workbook. The workbook is preserved as supplied; its source observations are not edited or silently reclassified. Raw logs and independently annotated crossings take precedence if an earlier derived table or historical plot differs.

