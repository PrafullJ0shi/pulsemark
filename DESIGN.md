# Design

pulsemark is a measurement tool. Its figures and pages should read like a short methods
section: exact, quiet, and with every number traceable to a command.

## Principles

1. The signal is the subject. Plots show the ECG in ink and the detected beats in the accent
   colour; reference annotations are hollow marks in muted grey.
2. One accent colour, used only for "what pulsemark found".
3. Every number in the docs is produced by `pulsemark bench` and saved in `docs/results/`.
4. No claim of clinical use. The limits section is as visible as the results.

## Tokens

| Role | Light | Dark | Use |
|---|---|---|---|
| paper | `#FAF9F6` | `#14161A` | background |
| ink | `#1B1D22` | `#ECEAE5` | text, ECG trace |
| muted | `#5B606B` | `#A2A6AF` | axes, reference marks |
| rule | `#DAD7CF` | `#2C2F36` | grid lines |
| accent | `#A3263A` | `#F08A9A` | detected beats |

No gradients, shadows, glows or emoji.

## Type

- **Newsreader** (OFL) for titles in the banner and figures.
- **IBM Plex Mono** (OFL) for numbers, axis labels and code.
