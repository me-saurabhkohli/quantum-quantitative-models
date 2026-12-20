# QQM confirmatory acquisition checks

Run 2026-12-16 after Saby approved the protocol. Acquisition and identity
checks only: no model was run on confirmatory data and no outcome was analysed.

## Dataset bundle

Source: Nixtla datasetsforecast hierarchical bundle,
`https://nixtla-public.s3.amazonaws.com/hierarchical-data/datasets.zip`
(the `HierarchicalData.source_url` in datasetsforecast).
Downloaded zip: 1,297,274 bytes,
SHA-256 `6512d9aa80f111ee26480bc6f3f4eb3b5655d4ceecc384933100edc85adf704b`.
datasetsforecast latest PyPI version checked: 1.1.0, MIT licence (package
licence only; underlying dataset licences assessed separately below).

## Identity verification (generated)

| Dataset | Rows | Nodes | Bottom | Dates | Missing | Negatives | Max abs identity residual |
|---|---:|---:|---:|---|---:|---:|---:|
| Labour | 514 | 57 | 32 | 1978-02-01 to 2020-11-01 | 0 | 0 | 1.82e-12 |
| TourismLarge | 228 | 555 | 304 | 1998-01-01 to 2016-12-01 | 0 | 0 | 7.28e-12 |
| Traffic | 366 | 207 | 200 | 2008-01-01 to 2008-12-31 | 0 | 0 | 4.55e-13 |

Historical identities hold to floating-point precision in all three datasets.
File hashes are recorded in `identity-checks.json`. Note Labour ends
2020-11-01 in the downloaded bundle; the loader is known to avoid COVID
periods, so the frozen origin rule must respect the actual downloaded range,
not the paper's February 1978 to December 2020 description.

## Licence checks

- **Labour (ABS):** ABS material is provided under Creative Commons
  Attribution 4.0 International, with listed exceptions (coat of arms, logo,
  trade-marked material, unit record data, third-party content). Labour Force
  API records also list CC-BY 4.0. Conclusion: usable with ABS attribution and
  change indication; keep attribution in the replication package.
- **TourismLarge (Tourism Research Australia / Austrade):** TRA reports state
  Commonwealth material is licensed CC BY 4.0 with exceptions, and TRA survey
  datasets are recorded CC-BY in research-data registries. The exact licence
  attaching to this preprocessed 1998-2016 bundle was not proven from a primary
  dataset page in this check. Conclusion: analysis may proceed; redistribution
  stays limited to download scripts, hashes, and aggregate results until the
  exact dataset licence is confirmed.
- **Traffic:** identity verified, but bound semantics and underlying licence
  were not verified in this check. Traffic stays excluded from the confirmatory
  run unless both are verified before pre-registration. No bound is assumed.

## Chronos checkpoint pin

Model: `amazon/chronos-t5-base`, Apache-2.0.
Pinned revision: `ad294eaacead15db499b740ea4122266dd2a81a2`
(last modified 2025-11-21 per Hugging Face API, checked 2026-12-16).
`model.safetensors`: 805,530,528 bytes,
SHA-256 `44a2eef44aa13d9048a625ea289beb1ea5d709d7b2044f72134c974132644bf2`.
Full API metadata saved in `chronos-api.json`. Weights were not downloaded and
no inference smoke test was run: torch/chronos/transformers are not installed
in this environment. Smoke test remains a pre-registration gate and must use
pilot-format data only, at the pinned revision, verifying the safetensors hash
after download.

## Remaining gates

1. TourismLarge exact dataset licence confirmation for redistribution
   (analysis and aggregate reporting may proceed without it).
2. Chronos environment install, pinned download, hash verification, and
   pilot-format smoke test.
3. Frozen origin/horizon rule respecting actual dataset ranges, especially
   Labour ending 2020-11-01 and TourismLarge's 228 months against the
   240-paired-vector minimum per dataset/horizon: TourismLarge cannot supply
   240 monthly origins, so its precision limitation must be declared in the
   pre-registration or the unit definition revised before outcomes are seen.
4. Timestamped pre-registration before confirmatory generation.
