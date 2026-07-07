# Power BI DAX Measures

Recommended model tables:

- `Fact Customer Profitability`
- `Fact Pipeline`
- `Marketing ROI`
- `Dim Account`
- `Dim Date`

```DAX
Won Bookings :=
SUMX (
    FILTER ( 'Fact Pipeline', 'Fact Pipeline'[stage] = "Closed Won" ),
    'Fact Pipeline'[amount]
)

Weighted Pipeline :=
SUMX (
    'Fact Pipeline',
    'Fact Pipeline'[amount] * 'Fact Pipeline'[probability]
)

Win Rate :=
DIVIDE (
    CALCULATE ( DISTINCTCOUNT ( 'Fact Pipeline'[opportunity_id] ), 'Fact Pipeline'[stage] = "Closed Won" ),
    CALCULATE ( DISTINCTCOUNT ( 'Fact Pipeline'[opportunity_id] ), 'Fact Pipeline'[stage] IN { "Closed Won", "Closed Lost" } )
)

Invoice Revenue :=
SUM ( 'Fact Customer Profitability'[invoice_amount] )

Open AR :=
SUM ( 'Fact Customer Profitability'[open_ar] )

Gross Margin :=
SUM ( 'Fact Customer Profitability'[gross_margin] )

Gross Margin % :=
DIVIDE ( [Gross Margin], [Invoice Revenue] )

Customer Profitability Tier :=
SWITCH (
    TRUE (),
    [Gross Margin %] >= 0.45, "High Margin",
    [Gross Margin %] >= 0.28, "Core",
    [Gross Margin %] > 0, "Watch",
    "Negative"
)

Marketing Cost :=
SUM ( 'Marketing ROI'[marketing_cost] )

Marketing Sourced Pipeline :=
SUM ( 'Marketing ROI'[sourced_pipeline_amount] )

Campaign ROI :=
DIVIDE ( SUM ( 'Marketing ROI'[won_bookings_amount] ), [Marketing Cost] )

Cost Per Opportunity :=
DIVIDE ( [Marketing Cost], SUM ( 'Marketing ROI'[sourced_opportunities] ) )
```

Modeling note: keep AR and pipeline in separate fact tables. Combining them in one table creates duplicate invoice dollars when an opportunity has multiple campaign touches.
