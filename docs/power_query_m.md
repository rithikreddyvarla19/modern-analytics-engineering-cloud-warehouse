# Power Query / M Examples

## Snowflake Connection

```powerquery
let
    Source = Snowflake.Databases("xy12345.us-east-1.snowflakecomputing.com", "ANALYTICS_WH"),
    Database = Source{[Name="ANALYTICS_WAREHOUSE",Kind="Database"]}[Data],
    Marts = Database{[Name="MARTS",Kind="Schema"]}[Data],
    Profitability = Marts{[Name="FCT_CUSTOMER_PROFITABILITY",Kind="Table"]}[Data],
    Typed = Table.TransformColumnTypes(
        Profitability,
        {
            {"INVOICE_DATE", type date},
            {"DUE_DATE", type date},
            {"INVOICE_AMOUNT", Currency.Type},
            {"COST_AMOUNT", Currency.Type},
            {"GROSS_MARGIN", Currency.Type},
            {"OPEN_AR", Currency.Type}
        }
    )
in
    Typed
```

## Finance Reconciliation Helper

```powerquery
let
    InvoiceRevenue = #"Fact Customer Profitability",
    GLSummary = #"Finance GL Summary",
    InvoiceByMonth = Table.Group(
        InvoiceRevenue,
        {"invoice_month", "region"},
        {{"invoice_revenue", each List.Sum([invoice_amount]), Currency.Type}}
    ),
    Joined = Table.NestedJoin(
        InvoiceByMonth,
        {"invoice_month", "region"},
        GLSummary,
        {"fiscal_month", "region"},
        "gl",
        JoinKind.LeftOuter
    ),
    Expanded = Table.ExpandTableColumn(Joined, "gl", {"gl_revenue"}, {"gl_revenue"}),
    Variance = Table.AddColumn(
        Expanded,
        "revenue_variance",
        each [invoice_revenue] - [gl_revenue],
        Currency.Type
    )
in
    Variance
```

TODO: wire a Power BI parameter for warehouse name so dev and prod reports can share the same Power Query logic.
