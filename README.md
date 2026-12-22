# SWYNEX Cloud Computing Internship — Task 03: Measure Usage and Cost

## Objective
Estimate cost from the supplied fictional practice usage data and set budget limits. This is a local simulation only; it does not deploy to AWS or access a real account.

## Input files
- `input/practice-data-original.csv` — supplied 24-row, 5-field practice dataset; preserved unchanged.
- `input/data-dictionary.csv` — supplied field descriptions.
- `input/mock-input-original.json` — supplied JSON copy of the sample records.
- `input/validation-template-original.csv` — supplied validation template.

## Method and formula
The supplied data dictionary labels `unit_cost` only as a fictional practice value; it does not specify currency or the rate denominator. To make a reproducible worksheet, this project explicitly assumes:

**estimated_cost_cu = (requests / 1,000) × unit_cost**

`CU` means generic cost units, not USD, INR, or an AWS price. `storage_gb` is measured and reported separately but is not monetized because no storage price/rate is supplied. No external price list is used.

## Budget decisions
- Local environment budget: 1,400 CU.
- Preview environment budget: 1,800 CU.
- Combined planning limit: 3,200 CU.
These are project-level demonstration thresholds selected for this exercise, not values supplied by SWYNEX or cloud-provider rates. They can be changed in `src/cost_analysis.py`.

## Results
- Records processed: 24.
- Total requests: 111,757.
- Total storage observed (sum of row values): 164 GB-records. This is a sum of records, not necessarily unique provisioned storage.
- Total estimated cost: 3,015.56 CU.
- Local: 1,292.22 CU against 1,400 CU — within budget.
- Preview: 1,723.34 CU against 1,800 CU — within budget.
- Combined: 3,015.56 CU against 3,200 CU — within budget.

## Validation
See `output/validation-results.csv` and `evidence/validation-log.txt`.
1. Normal supplied input: all 24 records processed.
2. Empty input: rejected before calculation.
3. Constraint violation: synthetic record with `storage_gb=11` rejected; documented per-record ceiling is 10 GB, matching the maximum observed in the supplied sample. This is a validation guardrail for this demo, not a universal cloud limit.

## Reproduce
Requirements: Python 3 and pandas.
```bash
python -m pip install pandas
python src/cost_analysis.py --input input/practice-data-original.csv --output-dir output
```

## Limitations and assumptions
- The fictional dataset is not a real client or production workload.
- Cost is an estimate under the stated CU assumption; it is not an AWS bill or cloud quote.
- The source does not define the unit/currency of `unit_cost`; confirm it with the data owner before real-world use.
- Storage is reported but not priced. Network transfer, compute duration, region, instance type, taxes, discounts, free tier, and support charges are not supplied and are excluded.
- The sum of `storage_gb` is a record-level aggregate and should not be interpreted as deduplicated storage capacity.
- The 10 GB per-record storage validation ceiling is a demo rule derived from the sample's observed maximum.
- The mock JSON and practice CSV contain the same sample values; the CSV is used as the designated calculation input per the task brief.
