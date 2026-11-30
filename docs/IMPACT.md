# Who benefits, and who could be harmed

## Who benefits

- **Students and researchers** who need a readable, dependency-light R-peak detector with a
  reproducible benchmark, rather than a black box.
- **Builders of low-cost heart-rate tools** (single-lead chest straps, open hardware ECG
  boards) who need to know how often a simple detector is wrong before they rely on it.
- **Anyone checking another detector**: `pulsemark bench` scores any function with the
  signature `f(signal, fs) -> indices` on the same 48 records.

## Who could be harmed, and how

- **Patients, if it were used for diagnosis.** It is not a medical device, has not been
  validated for clinical use, and must not be used to make decisions about anyone's care.
- **People with arrhythmias.** It does worst on ventricular flutter (record 207) and on
  leads with tall T waves (record 114). In those cases it reports extra beats, so a heart
  rate computed from it would be too high exactly when the rhythm is abnormal.
- **People whose ECGs look different from the dataset.** MIT-BIH was recorded in the 1970s
  from 47 adults at one hospital in Boston. Children, other populations, wearable dry
  electrodes and motion-heavy recordings are not represented, and accuracy there is unknown.
- **Paced patients.** Pacemaker spikes are in 4 records; results on them are included but
  pacing artefacts were not specifically handled.

## What the project does about it

- Reports every record, including the failures, and shows a failure in the README.
- States the evaluation rules exactly so others can re-run them.
- Prints no diagnosis and no rhythm label; it only marks beats and computes rate.
