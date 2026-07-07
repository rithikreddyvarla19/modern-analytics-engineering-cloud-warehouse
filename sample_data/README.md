# Sample Data

Generate realistic local extracts with:

```bash
python src/generate_synthetic_data.py --accounts 3000 --opportunities 18000 --invoices 22000 --touches 50000
```

Files are written to:

```text
sample_data/generated/raw/
├── crm_accounts.csv
├── crm_opportunities.csv
├── erp_invoices.csv
├── finance_gl_summary.csv
└── marketing_touches.csv
```

The data includes stale accounts, late invoices, uneven channel performance, and campaign touches that do not always convert. That is deliberate; clean demo data does not prove the pipeline can survive real source behavior.
