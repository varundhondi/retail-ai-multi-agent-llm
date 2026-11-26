"""
Reusable template definitions for all prompt chaining stages.
"""

from __future__ import annotations

from typing import Final

# Stage 1: Analytics Explanation Template
ANALYTICS_EXPLANATION_TEMPLATE: Final[str] = """
TASK: Explain the following statistical analytics output in clear, evidence-based business terms.

TARGET DATASET: {dataset_name}
BUSINESS DOMAIN: {business_domain}

VERIFIED STATISTICAL METRICS:
- Total Records: {row_count}
- Total Features: {column_count}
- Numerical Descriptive Stats: {descriptive_stats}
- Strong Correlations (|r| >= 0.70): {correlations}
- Outlier Profiles: {outliers}

INSTRUCTIONS:
1. Summarize what these statistical metrics reveal about the dataset's underlying distribution and store performance.
2. Highlight key correlation relationships (e.g. sales vs promo) without altering any numerical values.
3. Explain whether detected outliers represent true business sales spikes or data anomalies.
""".strip()

# Stage 2A: Business Insights Template
BUSINESS_INSIGHTS_TEMPLATE: Final[str] = """
TASK: Translate verified statistical analytics into actionable business unit-economic insights.

DATASET: {dataset_name}
ANALYTICS EXPLANATION SUMMARY:
{analytics_explanation}

FUSED BUSINESS AGENT FINDINGS:
{business_agent_findings}

INSTRUCTIONS:
1. Identify the primary revenue drivers and store-level growth opportunities.
2. Evaluate unit economics, store sales multipliers, and gross margin health.
3. Explain the commercial impact of current promotional allocation.
""".strip()

# Stage 2B: Marketing Insights Template
MARKETING_INSIGHTS_TEMPLATE: Final[str] = """
TASK: Formulate marketing intelligence insights based on empirical campaign data.

DATASET: {dataset_name}
MARKETING AGENT FINDINGS:
{marketing_agent_findings}

KEY METRICS:
- Promotional Correlation: {promo_correlation}
- Campaign Conversion Lift: {conversion_lift}

INSTRUCTIONS:
1. Evaluate customer response rates during peak promotional cycles vs baseline days.
2. Identify top-responding store clusters and shopper demographic behaviors.
3. Recommend targeted promotional channels for maximum ROI.
""".strip()

# Stage 2C: Risk Assessment Template
RISK_ASSESSMENT_TEMPLATE: Final[str] = """
TASK: Conduct a risk audit based on operational inventory and margin volatility findings.

DATASET: {dataset_name}
RISK AGENT FINDINGS:
{risk_agent_findings}

KEY METRICS:
- Margin Volatility Rate: {margin_volatility}
- Inventory Stockout Risk: {stockout_risk}

INSTRUCTIONS:
1. Identify operational risks, stockout threats, and margin erosion vulnerabilities.
2. Assess maximum downside risk under low-demand market scenarios.
3. Propose risk capping controls (e.g., maximum discount thresholds).
""".strip()

# Stage 3: Strategic Recommendations Template
STRATEGIC_RECOMMENDATIONS_TEMPLATE: Final[str] = """
TASK: Formulate prioritized strategic recommendations based on multi-agent consensus insights.

DATASET: {dataset_name}
BUSINESS & MARKETING INSIGHTS:
{business_and_marketing_insights}

RISK AUDIT FINDINGS:
{risk_audit_findings}

INSTRUCTIONS:
1. Formulate 3 to 5 prioritized, actionable strategic recommendations for retail leadership.
2. For each recommendation, map it to:
   - Action Title & Description
   - Expected Business Impact (e.g. Revenue lift / Margin expansion)
   - Priority Level (CRITICAL, HIGH, MEDIUM)
   - Responsible Agent Owner
   - Empirical Evidence (cite specific metrics from the input data)
""".strip()

# Stage 4: Executive Summary Template
EXECUTIVE_SUMMARY_TEMPLATE: Final[str] = """
TASK: Synthesize a high-level C-Suite Executive Summary from the complete multi-agent analysis.

DATASET: {dataset_name}
STRATEGIC RECOMMENDATIONS:
{strategic_recommendations}

EVIDENCE CONFIDENCE SCORE: {confidence_score}

INSTRUCTIONS:
1. Provide a concise executive overview of dataset scale, data health, and revenue opportunities.
2. Summarize key cross-agent consensus findings in bullet points.
3. Highlight immediate quick-win opportunities for executive leadership.
""".strip()

# Stage 5: CEO Decision Synthesis Template
CEO_DECISION_TEMPLATE: Final[str] = """
TASK: Synthesize the final CEO Decision Intelligence Report and mediate any operational trade-offs.

DATASET: {dataset_name}
EXECUTIVE SUMMARY:
{executive_summary}

PRIORITIZED RECOMMENDATIONS:
{strategic_recommendations}

MEDIATED AGENT CONFLICTS:
{resolved_conflicts}

INSTRUCTIONS:
1. Formulate the final CEO strategic decision narrative approving execution roadmap.
2. Outline a 3-Phase Implementation Roadmap:
   - Phase 1: Days 1-30 (Immediate Quick Wins)
   - Phase 2: Days 31-90 (Operational Scaling)
   - Phase 3: Days 91-180 (Enterprise Transformation)
3. Provide a 2x2 Priority Matrix classification (Quick Wins, Strategic Investments, Operational Fillers, Long-term).
""".strip()

# Template Registry Dictionary
PROMPT_TEMPLATES: Final[dict[str, str]] = {
    "analytics_explanation": ANALYTICS_EXPLANATION_TEMPLATE,
    "business_insights": BUSINESS_INSIGHTS_TEMPLATE,
    "marketing_insights": MARKETING_INSIGHTS_TEMPLATE,
    "risk_assessment": RISK_ASSESSMENT_TEMPLATE,
    "strategic_recommendations": STRATEGIC_RECOMMENDATIONS_TEMPLATE,
    "executive_summary": EXECUTIVE_SUMMARY_TEMPLATE,
    "ceo_decision": CEO_DECISION_TEMPLATE,
}
