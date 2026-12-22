# Supply Chain & Logistics Intelligence

## Executive Business Insights

Analysis period: January 2015 – January 2018.

### Financial Performance

Recorded net sales reached $33,054,402.38, with a 12.00% margin.

**Recommendation:** Monitor sales growth and margin together.

Priority: High

### Delivery Performance

57.31% of non-canceled orders were late.

**Recommendation:** Investigate delivery scheduling and service-level compliance.

Priority: High

### First Class Audit

All 9,602 eligible First Class orders were exactly one day late.

**Recommendation:** Audit scheduling rules and dataset generation before attributing delays to operations.

Priority: High

### Late Volume

Standard Class accounts for 41.45% of late item records.

**Recommendation:** Prioritize high-volume delay investigations.

Priority: High

### Delay Burden

Second Class accounts for 42.07% of positive item-delay days.

**Recommendation:** Investigate causes of extended delays.

Priority: High

### Product Concentration

8 products generate 84.73% of recorded sales.

**Recommendation:** Review supply continuity for Class A products.

Priority: High

### Recorded Losses

$3,883,547.35 in negative recorded profit.

**Recommendation:** Review loss-making categories and transactions.

Priority: High

### Statistical Evidence

2 of 6 tests remained significant after Holm correction.

**Recommendation:** Prioritize effect sizes and avoid causal claims.

Priority: Medium

### Predictive Intelligence

Gradient Boosting achieved test ROC-AUC 0.7761. Preferred candidate: Gradient Boosting.

**Recommendation:** Validate on independent operational data before deployment.

Priority: Medium

## Analytical Limitations

- Financial totals include canceled records.
- Recorded sales are not recognized accounting revenue.
- The primary item-level late rate excludes canceled items.
- Order-level and item-level metrics are not interchangeable.
- Distinct order and customer counts are non-additive.
- 2018 contains January only.
- Statistical associations do not establish causation.
- Repeated customer orders may violate independence assumptions.
- First Class patterns may reflect dataset-specific rules.
- ML evaluation excludes canceled orders retrospectively.
- Model performance is not externally validated.
- Actual transportation costs and inventory levels are unavailable.
- Recorded negative profit is not necessarily avoidable loss.
- No real-world operational savings have been demonstrated.

## Data Source

DataCo Smart Supply Chain Dataset

https://data.mendeley.com/datasets/8gx2fvg2k6/5