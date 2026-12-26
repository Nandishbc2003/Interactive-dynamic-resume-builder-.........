"""
Finance & Accounting Auto Resume Builder v2 - Streamlit, GitHub deployable
Select category + role (200 roles) -> auto summary, skills, keywords, experience,
achievements, projects -> edit -> HTML preview -> PDF/DOCX export.
"""
import io, re, json, zipfile, hashlib, base64, html as html_lib
from collections import Counter
from datetime import date
import pandas as pd
import streamlit as st
from streamlit.components.v1 import html as st_html

st.set_page_config(page_title="Finance Resume Builder", page_icon="🧾", layout="wide")

PALETTES = {
 "Teal Pro": {"a":"#0f2a43","b":"#0e7c66","accent":"#12b886","bg":"#eef6f4"},
 "Executive Navy": {"a":"#0b1f3a","b":"#1d4ed8","accent":"#f59e0b","bg":"#eef3fb"},
 "Royal Purple": {"a":"#2a1454","b":"#7c3aed","accent":"#db2777","bg":"#f4f0fb"},
 "Charcoal Gold": {"a":"#171717","b":"#404040","accent":"#d4af37","bg":"#f7f5ef"},
}
def inject_theme():
    pal = PALETTES.get(st.session_state.get("ui_theme","Teal Pro"), PALETTES["Teal Pro"])
    css = """
<style>
:root{--a:A;--b:B;--accent:ACCENT;--bg:BG}
.stApp{background:var(--bg)}
.block-container{padding-top:1rem;max-width:1340px}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,var(--a),var(--b))}
section[data-testid="stSidebar"] *{color:#fff !important}
section[data-testid="stSidebar"] input,section[data-testid="stSidebar"] [data-baseweb="select"] *{color:#102a2e !important}
.hero{background:linear-gradient(120deg,var(--a),var(--b) 65%,var(--accent));color:#fff;padding:24px 28px;
border-radius:20px;margin-bottom:16px;box-shadow:0 14px 34px rgba(0,0,0,.18)}
.hero h1{margin:0;font-size:31px}.hero p{opacity:.94;margin:7px 0 0}
.badge{display:inline-block;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.35);
padding:3px 10px;border-radius:999px;font-size:12px;margin-left:8px}
div[data-testid="stMetric"]{background:#fff;border:1px solid #dbe7e3;padding:14px;border-radius:16px;
box-shadow:0 6px 18px rgba(20,40,60,.07)}
div[data-testid="stMetricValue"]{color:var(--b);font-weight:800}
.stButton>button,.stDownloadButton>button{border-radius:12px;border:0;font-weight:700;
background:linear-gradient(120deg,var(--b),var(--accent));color:#fff}
input,textarea,[data-baseweb="select"]>div{border-radius:12px !important}
@media(max-width:700px){.hero h1{font-size:23px}.hero{padding:18px}}
</style>
<div class="hero"><h1>🧾 Finance &amp; Accounting Resume Builder <span class="badge">200 roles · 95 features</span></h1>
<p>Select category and role. Auto summary, skills, keywords, experience and achievements build instantly. Edit and export PDF.</p></div>
"""
    for k,v in [("ACCENT",pal["accent"]),("BG",pal["bg"]),("A",pal["a"]),("B",pal["b"])]:
        css = css.replace(k,v)
    st.markdown(css, unsafe_allow_html=True)
inject_theme()

FEATURES = [
"F01 200 finance and accounting role library","F02 Category filter","F03 Role search",
"F04 Seniority level selector","F05 Auto professional summary","F06 ATS keyword recommendations",
"F07 Core skills generator","F08 Tools and software recommendations","F09 Domain skills generator",
"F10 Responsibility bullets generator","F11 Achievement bullets with metrics","F12 Project generator",
"F13 Certification recommendations","F14 Education suggestions","F15 JD paste and keyword extract",
"F16 ATS score vs JD","F17 Missing keyword finder","F18 Resume template selector",
"F19 Color theme selector","F20 One-page and two-page mode","F21 Section show/hide toggles",
"F22 Bullet count control","F23 Dummy standard experience generator","F24 Editable experience companies",
"F25 Editable summary and bullets","F26 Skills multi-select plus custom skills","F27 Profile completeness meter",
"F28 ATS health checker","F29 Keyword density checker","F30 Action verb suggestions",
"F31 Metric achievement generator","F32 Cover letter generator","F33 LinkedIn headline and about generator",
"F34 Role interview questions","F35 Skill-gap learning plan","F36 Compare two roles",
"F37 Recommended roles from your skills","F38 Built-in PDF export","F39 DOCX export",
"F40 TXT and Markdown export","F41 JSON profile export","F42 JSON profile import",
"F43 Live HTML resume preview","F44 Print-friendly HTML download","F45 Photo upload for resume",
"F46 Browser localStorage save/load","F47 Role library CSV download","F48 Category analytics",
"F49 Keyword analytics","F50 GitHub deploy-pack ZIP generator",
"F51 Smart import and restore state sync","F52 Seniority years auto-sync",
"F53 Separate bullets per company","F54 Real template layouts including ATS Plain",
"F55 Font family selector","F56 A4 and Letter page size","F57 Margin density control",
"F58 Section order presets","F59 Custom section builder","F60 Awards hobbies volunteer sections",
"F61 Skill proficiency matrix","F62 Language proficiency","F63 Notice work authorization relocation",
"F64 LinkedIn QR code","F65 Contact validation","F66 Duplicate skill and certification cleanup",
"F67 Page-fit estimator","F68 Word count and reading time","F69 Weak phrase detector",
"F70 Duplicate bullet detector","F71 Keyword stuffing warning","F72 Readability and action verb score",
"F73 One-click JD keyword insertion","F74 Synonym keyword matcher","F75 Company-type tailoring",
"F76 Career transition bridge summary","F77 Fresher academic emphasis mode",
"F78 Career gap explanation generator","F79 Import old resume and extract profile",
"F80 Version snapshots and compare","F81 Clone resume for another role","F82 Bulk PDF ZIP for roles",
"F83 Export all formats ZIP","F84 Cover letter PDF export","F85 Application email generator",
"F86 Follow-up and thank-you email generator","F87 STAR interview answer generator",
"F88 30-60-90 day plan generator","F89 Salary insight estimator","F90 Certification roadmap",
"F91 Four-week skill learning plan","F92 Freelance profile generator","F93 Appraisal self-review generator",
"F94 Promotion readiness checklist","F95 Reset generated content and autosave"]

# ---------------- 200 role database ----------------
ROLE_NAMES = {
"Accounting Core": ["Accountant","Junior Accountant","Senior Accountant","Accounts Executive","Accounts Officer",
"General Ledger Accountant","Bookkeeper","Accounting Assistant","Staff Accountant","Accounting Analyst",
"Balance Sheet Accountant","Fixed Assets Accountant","Revenue Accountant","Lease Accountant",
"Intercompany Accountant","Consolidation Accountant","Financial Accountant","Chief Accountant",
"Accounting Supervisor","Accounting Team Lead"],
"Audit and Assurance": ["Internal Auditor","External Auditor","Audit Associate","Senior Audit Associate",
"Audit Manager","Statutory Auditor","Tax Auditor","Forensic Auditor","IT Auditor","SOX Auditor",
"Compliance Auditor","Risk Auditor","Concurrent Auditor","Stock Auditor","Audit Analyst"],
"Taxation": ["Tax Analyst","Tax Executive","Direct Tax Associate","Indirect Tax Executive","GST Executive",
"GST Consultant","TDS Executive","Income Tax Consultant","International Tax Analyst","Transfer Pricing Analyst",
"Tax Manager","Tax Compliance Officer","VAT Analyst","Customs Duty Analyst","Tax Research Analyst"],
"FP&A and Business Finance": ["Financial Analyst","FP&A Analyst","Senior Financial Analyst","Business Finance Analyst",
"Budget Analyst","Forecasting Analyst","Financial Planning Manager","FP&A Manager","Commercial Finance Analyst",
"Pricing Analyst","Profitability Analyst","Financial Modeller","Strategic Finance Analyst","Revenue Analyst",
"Cost Benefit Analyst"],
"Treasury and Banking": ["Treasury Analyst","Treasury Executive","Cash Management Analyst","Banking Operations Executive",
"Relationship Manager Banking","Credit Analyst Banking","Loan Officer","Branch Operations Manager",
"Trade Finance Executive","Forex Analyst","Liquidity Analyst","Debt Analyst","Treasury Manager",
"Payment Operations Analyst","KYC Analyst"],
"AP AR and Payroll": ["Accounts Payable Executive","AP Analyst","Accounts Receivable Executive","AR Analyst",
"Billing Executive","Collections Executive","Credit Control Executive","Payroll Executive","Payroll Analyst",
"Payroll Manager","Vendor Payments Analyst","Customer Billing Analyst","Order to Cash Analyst",
"Procure to Pay Analyst","Travel and Expense Analyst"],
"Cost and Management Accounting": ["Cost Accountant","Costing Executive","Cost Analyst","Plant Finance Executive",
"Inventory Analyst","BOM Analyst","Standard Costing Analyst","Variance Analyst","Manufacturing Finance Analyst",
"Product Costing Analyst"],
"Financial Reporting and Compliance": ["Financial Reporting Analyst","MIS Executive","MIS Analyst","Reporting Manager",
"Regulatory Reporting Analyst","RBI Reporting Analyst","SEBI Compliance Executive","Compliance Officer",
"Financial Controller","Assistant Controller","Group Reporting Analyst","IFRS Analyst","Ind AS Analyst",
"US GAAP Accountant","Financial Statements Analyst"],
"Risk Credit and Insurance": ["Risk Analyst","Credit Risk Analyst","Operational Risk Analyst","Market Risk Analyst",
"Insurance Underwriter","Claims Analyst","Actuarial Analyst","Fraud Analyst","AML Analyst","Credit Manager",
"Collections Manager","Insurance Finance Executive","Reinsurance Analyst","Risk Manager","Internal Controls Analyst"],
"Investment and Capital Markets": ["Investment Analyst","Equity Research Analyst","Portfolio Analyst","Mutual Fund Analyst",
"Wealth Manager","Financial Advisor","Investment Banking Analyst","Valuation Analyst","M&A Analyst",
"Private Equity Analyst","Venture Capital Analyst","Fixed Income Analyst","Derivatives Analyst",
"Fund Accountant","NAV Analyst"],
"ERP Systems and Finance Analytics": ["Finance Systems Analyst","ERP Finance Consultant","SAP FICO Consultant",
"Oracle Fusion Finance Consultant","NetSuite Consultant","Tally Expert","Zoho Books Consultant",
"Power BI Finance Analyst","Financial Data Analyst","Automation Analyst Finance","RPA Finance Analyst",
"SQL Finance Analyst","Excel Modelling Expert","Finance Transformation Analyst","Master Data Finance Analyst"],
"Operations and Shared Services": ["Finance Operations Executive","Shared Services Analyst","R2R Analyst",
"P2P Team Lead","O2C Team Lead","Record to Report Manager","Finance Process Associate",
"Transaction Processing Executive","Reconciliation Analyst","Bank Reconciliation Executive"],
"Consulting and Advisory": ["Finance Consultant","Accounting Consultant","Virtual CFO Associate","CFO Advisory Analyst",
"Business Valuation Consultant","Due Diligence Analyst","Transaction Advisory Associate","Restructuring Analyst",
"Forensic Accounting Consultant","Finance Trainer"],
"Leadership and Strategy": ["Finance Manager","Senior Finance Manager","Finance Head","Chief Financial Officer",
"VP Finance","Director Finance","Group Financial Controller","Business Unit Finance Head","Plant Finance Head",
"Regional Finance Manager","Corporate Finance Manager","Strategic Finance Manager","Treasury Head",
"Tax Head","Audit Head"],
}

CATEGORY_DATA = {
"Accounting Core": dict(
 keywords=["General Ledger","Journal Entries","Month-End Close","Year-End Close","Trial Balance","Balance Sheet",
 "Profit and Loss","Bank Reconciliation","Ledger Reconciliation","Accruals","Prepaid Expenses","Fixed Assets",
 "Depreciation","Audit Support","Financial Statements"],
 tools=["Tally Prime","SAP","Oracle","Zoho Books","QuickBooks","Advanced Excel","MS Office"],
 resp=["Managed day-to-day accounting, journal entries and ledger scrutiny with high accuracy",
 "Prepared monthly trial balance, profit and loss and balance sheet schedules",
 "Performed bank, vendor and customer reconciliations and cleared open items on time",
 "Supported month-end and year-end close within reporting timelines",
 "Maintained fixed asset register, depreciation and capitalisation records",
 "Coordinated with auditors and provided schedules, vouchers and explanations",
 "Reviewed expense bookings, accruals and prepaid amortisation",
 "Improved accounting documentation and internal control compliance"],
 certs=["Tally Prime Certification","GST Practitioner","CA Inter","CMA Inter","Advanced Excel Certification"],
 projects=["Month-end close tracker reducing close delays","Reconciliation dashboard for open items",
 "Fixed asset register clean-up and verification"]),
"Audit and Assurance": dict(
 keywords=["Internal Audit","Statutory Audit","Audit Planning","Risk Assessment","Internal Controls","SOX",
 "Walkthrough","Control Testing","Sampling","Audit Documentation","Fraud Detection","Compliance Testing",
 "Process Audit","Audit Report","Management Letter"],
 tools=["CaseWare","IDEA","ACL","Advanced Excel","SAP","Power BI","Audit Command Language"],
 resp=["Planned and executed risk-based audits across finance and operations processes",
 "Performed walkthroughs and tested design and operating effectiveness of controls",
 "Identified control gaps, revenue leakage and process improvement opportunities",
 "Prepared audit working papers with clear evidence and conclusions",
 "Discussed observations with process owners and tracked action closure",
 "Performed substantive testing for revenue, expenses, payroll and assets",
 "Reviewed compliance with policies, SOPs and regulatory requirements",
 "Prepared concise audit reports for senior management"],
 certs=["CIA","CISA","CA","DISA","Certified Fraud Examiner"],
 projects=["Continuous auditing dashboard","Control self-assessment framework","Audit observation tracker"]),
"Taxation": dict(
 keywords=["GST","GSTR-1","GSTR-3B","GSTR-9","Input Tax Credit","TDS","TCS","Income Tax","Tax Audit",
 "Advance Tax","Tax Computation","E-Invoicing","E-Way Bill","Transfer Pricing","Tax Notices"],
 tools=["Tally Prime","ClearTax","Zoho Books","SAP","GST Portal","TRACES","Advanced Excel"],
 resp=["Prepared and filed GST returns and reconciled GSTR-2B with purchase register",
 "Handled TDS deduction, payment, return filing and Form 16/16A coordination",
 "Prepared income tax computations and supported tax audit documentation",
 "Reviewed input tax credit eligibility and blocked credit controls",
 "Responded to tax notices with reconciliations and supporting documents",
 "Monitored tax law changes and updated compliance checklists",
 "Performed vendor and customer tax master validation",
 "Supported advance tax estimation and year-end tax provisioning"],
 certs=["GST Practitioner","Taxation Diploma","CA Inter","CMA","Direct Tax Certification"],
 projects=["GST reconciliation automation","TDS compliance calendar","ITC leakage control report"]),
"FP&A and Business Finance": dict(
 keywords=["FP&A","Budgeting","Forecasting","Variance Analysis","Financial Modelling","P&L Analysis",
 "KPI Reporting","Scenario Analysis","Business Partnering","Cost Optimisation","Revenue Forecasting",
 "Cash Flow Forecast","Management Reporting","Board Pack","Unit Economics"],
 tools=["Advanced Excel","Power BI","Tableau","SAP","Oracle Hyperion","Anaplan","SQL"],
 resp=["Built annual budgets, rolling forecasts and monthly outlook models",
 "Analysed actual vs budget variance and explained key business drivers",
 "Prepared management P&L, KPI dashboards and board reporting packs",
 "Partnered with business teams on pricing, margins and cost decisions",
 "Developed scenario and sensitivity models for strategic decisions",
 "Tracked revenue, gross margin and operating expense trends",
 "Automated recurring reports and reduced manual reporting effort",
 "Supported investment appraisal using NPV, IRR and payback analysis"],
 certs=["FMVA","CFA Level 1","CMA","Power BI Certification","Financial Modelling Certification"],
 projects=["Rolling forecast model","Profitability dashboard by product and region",
 "Budget variance early-warning tracker"]),
"Treasury and Banking": dict(
 keywords=["Treasury","Cash Flow","Liquidity","Banking Operations","Working Capital","Fund Flow","Forex",
 "Trade Finance","Letter of Credit","Bank Guarantee","Loan Documentation","KYC","Payments","Collections",
 "Debt Management"],
 tools=["SAP Treasury","Oracle","Advanced Excel","Banking Portals","SWIFT","Power BI"],
 resp=["Monitored daily cash position, liquidity and fund requirements",
 "Prepared cash flow forecasts and working capital analysis",
 "Coordinated banking operations, payments, collections and documentation",
 "Handled loan, LC, BG and trade finance documentation and compliance",
 "Performed bank reconciliations and resolved payment exceptions",
 "Tracked borrowings, interest cost and repayment schedules",
 "Supported KYC, account opening and banking mandate updates",
 "Analysed forex exposure and hedging documentation"],
 certs=["Treasury Management Certification","JAIIB","CAIIB","CFA Level 1","Trade Finance Certification"],
 projects=["Daily liquidity dashboard","Payment exception tracker","Debt repayment calendar"]),
"AP AR and Payroll": dict(
 keywords=["Accounts Payable","Accounts Receivable","Invoice Processing","Vendor Reconciliation","Payment Run",
 "Collections","Ageing Analysis","Credit Control","Payroll Processing","PF","ESI","Professional Tax",
 "Full and Final Settlement","Billing","DSO","DPO"],
 tools=["SAP","Oracle","Tally Prime","Zoho Books","GreytHR","Keka","Advanced Excel"],
 resp=["Processed vendor invoices with 3-way matching and approval controls",
 "Prepared payment runs and resolved vendor queries and reconciliations",
 "Raised customer invoices and followed up collections and ageing",
 "Analysed receivable ageing, DSO and credit exposure",
 "Processed monthly payroll with PF, ESI, PT and TDS compliance",
 "Handled employee reimbursements and full and final settlements",
 "Maintained vendor and customer master data accuracy",
 "Supported audit with AP, AR and payroll schedules"],
 certs=["Payroll Certification","GST Practitioner","Tally Prime","SAP FICO Basics"],
 projects=["AP ageing and payment prioritisation dashboard","Collection follow-up tracker",
 "Payroll variance control checklist"]),
"Cost and Management Accounting": dict(
 keywords=["Cost Accounting","Standard Costing","Variance Analysis","BOM","Inventory Valuation","Product Costing",
 "Marginal Costing","Budgetary Control","Cost Sheet","Overhead Absorption","WIP","Scrap Analysis",
 "Plant Finance","Make or Buy","Break-Even Analysis"],
 tools=["SAP CO","Tally Prime","Advanced Excel","Power BI","Oracle Costing"],
 resp=["Prepared product cost sheets and standard vs actual variance analysis",
 "Analysed material, labour and overhead variances with plant teams",
 "Maintained BOM costing and inventory valuation controls",
 "Supported monthly plant P&L and cost optimisation initiatives",
 "Reviewed WIP, scrap and inventory ageing reports",
 "Performed make-or-buy and break-even analysis for decisions",
 "Coordinated physical stock verification and reconciliation",
 "Prepared cost audit schedules and documentation"],
 certs=["CMA","Cost Audit Certification","SAP CO Certification","Advanced Excel"],
 projects=["Product profitability model","Inventory ageing reduction tracker","Variance dashboard"]),
"Financial Reporting and Compliance": dict(
 keywords=["Financial Reporting","Ind AS","IFRS","US GAAP","MIS Reporting","Consolidation","Regulatory Reporting",
 "Companies Act","Schedule III","Board Reporting","Internal Financial Controls","Disclosure Checklist",
 "Group Reporting","Month-End Close","Audit Coordination"],
 tools=["SAP","Oracle HFM","Hyperion","Advanced Excel","Power BI","CaseWare"],
 resp=["Prepared monthly, quarterly and annual financial statements",
 "Ensured compliance with Ind AS, Schedule III and disclosure requirements",
 "Prepared MIS packs, KPI reports and management commentary",
 "Coordinated consolidation and intercompany eliminations",
 "Supported statutory, internal and tax audit closure",
 "Maintained reporting calendar and control checklists",
 "Analysed balance sheet movements and unusual variances",
 "Improved reporting accuracy through standard templates"],
 certs=["CA","ACCA","IFRS Certification","CMA","Company Secretary Executive"],
 projects=["Reporting calendar automation","Disclosure checklist tracker","MIS dashboard"]),
"Risk Credit and Insurance": dict(
 keywords=["Risk Management","Credit Risk","Operational Risk","Underwriting","Claims","AML","KYC","Fraud Analytics",
 "Internal Controls","Risk Assessment","Credit Appraisal","Portfolio Quality","NPA","Provisioning","Compliance"],
 tools=["Advanced Excel","SQL","Power BI","SAS","Core Banking System","Risk Dashboard"],
 resp=["Assessed credit proposals using financial statements and repayment capacity",
 "Monitored portfolio quality, delinquency and early warning indicators",
 "Performed risk assessments and control testing across processes",
 "Reviewed underwriting and claims documentation for accuracy",
 "Supported AML and KYC checks and suspicious transaction review",
 "Prepared risk dashboards and management reports",
 "Analysed fraud trends and recommended preventive controls",
 "Tracked audit and regulatory action closure"],
 certs=["FRM","Risk Management Certification","AML Certification","Insurance Licentiate","CFA Level 1"],
 projects=["Early warning dashboard","Credit scorecard tracker","Fraud trend analysis"]),
"Investment and Capital Markets": dict(
 keywords=["Equity Research","Valuation","DCF","Financial Modelling","Portfolio Analysis","Mutual Funds",
 "Fixed Income","Derivatives","NAV","Fund Accounting","Investment Banking","M&A","Due Diligence",
 "Market Research","Risk Return Analysis"],
 tools=["Bloomberg","Capital IQ","Advanced Excel","Python","Power BI","Trading Terminal"],
 resp=["Analysed companies, industries and financial statements for investment decisions",
 "Built DCF, trading comparable and transaction comparable valuation models",
 "Tracked portfolio performance, risk and asset allocation",
 "Prepared investment notes, earnings summaries and sector updates",
 "Performed fund accounting, NAV calculation and reconciliation",
 "Supported due diligence, data room and transaction documentation",
 "Monitored market movements and portfolio exposure",
 "Presented investment recommendations with clear rationale"],
 certs=["CFA","NISM Certifications","FMVA","FRM","Investment Banking Certification"],
 projects=["DCF valuation model","Portfolio performance dashboard","Sector research report"]),
"ERP Systems and Finance Analytics": dict(
 keywords=["ERP Implementation","SAP FICO","Oracle Fusion","NetSuite","Chart of Accounts","UAT","Data Migration",
 "Power BI","SQL","Finance Automation","RPA","Master Data","Process Mapping","Dashboarding","System Controls"],
 tools=["SAP FICO","Oracle Fusion","NetSuite","Power BI","SQL","Advanced Excel","UiPath","Python"],
 resp=["Mapped finance processes and configured ERP accounting workflows",
 "Supported chart of accounts, tax codes and master data setup",
 "Performed UAT, data migration validation and user training",
 "Built finance dashboards for P&L, receivables, payables and cash flow",
 "Automated reconciliations and recurring reports using Excel, SQL and BI tools",
 "Resolved ERP finance issues with business and IT teams",
 "Improved system controls and approval workflows",
 "Documented SOPs and process flows for finance operations"],
 certs=["SAP FICO Certification","Oracle Fusion Certification","Power BI PL-300","SQL Certification","NetSuite Certification"],
 projects=["Finance KPI dashboard","Automated bank reconciliation","ERP UAT tracker"]),
"Operations and Shared Services": dict(
 keywords=["Shared Services","R2R","P2P","O2C","Reconciliation","SLA","KPI","Process Improvement","SOP",
 "Month-End Close","Transaction Processing","Quality Control","Root Cause Analysis","Automation"],
 tools=["SAP","Oracle","ServiceNow","Advanced Excel","Power BI","Workflow Tools"],
 resp=["Managed finance operations within SLA and quality targets",
 "Performed reconciliations and cleared open items with root cause analysis",
 "Supported month-end close and reporting activities",
 "Prepared KPI and SLA dashboards for leadership",
 "Documented SOPs and trained team members",
 "Identified automation and process improvement opportunities",
 "Coordinated with business units and auditors",
 "Ensured internal control and compliance adherence"],
 certs=["Lean Six Sigma","SAP FICO Basics","Advanced Excel","Process Excellence Certification"],
 projects=["SLA dashboard","Reconciliation ageing tracker","SOP standardisation"]),
"Consulting and Advisory": dict(
 keywords=["Financial Advisory","Due Diligence","Valuation","Transaction Advisory","Virtual CFO","Business Planning",
 "Working Capital","Fund Raising","Restructuring","Forensic Accounting","Client Management","Proposal Writing"],
 tools=["Advanced Excel","PowerPoint","Tally Prime","Zoho Books","Power BI","Capital IQ"],
 resp=["Advised clients on accounting, tax, compliance and finance processes",
 "Performed financial due diligence and quality of earnings analysis",
 "Built valuation and business plan models for decision making",
 "Supported fund raising, working capital and cash flow planning",
 "Prepared client presentations, proposals and management reports",
 "Identified profit improvement and control strengthening opportunities",
 "Managed multiple client engagements within timelines",
 "Trained finance teams on accounting and reporting best practices"],
 certs=["CA","CMA","CFA","Valuation Certification","Forensic Accounting Certification"],
 projects=["Virtual CFO dashboard","Due diligence report","Working capital improvement plan"]),
"Leadership and Strategy": dict(
 keywords=["Finance Strategy","Business Partnering","P&L Ownership","Budgeting","Forecasting","Cash Flow Management",
 "Working Capital","Fund Raising","Board Reporting","Team Leadership","Internal Controls","Risk Management",
 "Cost Optimisation","M&A","Stakeholder Management"],
 tools=["SAP","Oracle","Power BI","Advanced Excel","Board Reporting Tools"],
 resp=["Led finance function covering accounting, reporting, tax and treasury",
 "Partnered with leadership on strategy, growth and profitability decisions",
 "Owned annual budget, forecast and long-range planning",
 "Strengthened internal controls, governance and compliance",
 "Managed cash flow, working capital and banking relationships",
 "Presented financial performance to board and senior leadership",
 "Led and mentored finance team with clear KPIs",
 "Drove cost optimisation and finance transformation initiatives"],
 certs=["CA","CMA","CFA","MBA Finance","Executive Leadership Program"],
 projects=["Finance transformation roadmap","Working capital improvement program","Board KPI dashboard"]),
}

SENIORITY = {
 "Fresher": dict(years="0-1", tone="motivated and detail-oriented", lead="strong academic foundation and internship exposure"),
 "Junior": dict(years="1-3", tone="detail-oriented and process-driven", lead="hands-on execution experience"),
 "Executive": dict(years="2-5", tone="result-oriented and analytical", lead="end-to-end process ownership"),
 "Senior": dict(years="5-8", tone="analytical and ownership-driven", lead="independent handling and stakeholder coordination"),
 "Lead": dict(years="7-11", tone="process leader and mentor", lead="team guidance, controls and improvement ownership"),
 "Manager": dict(years="8-13", tone="strategic finance manager", lead="team leadership, reporting ownership and business partnering"),
 "Senior Manager": dict(years="11-16", tone="senior finance leader", lead="function leadership, governance and transformation"),
 "Head / VP": dict(years="14+", tone="finance leadership professional", lead="strategy, governance, board reporting and team leadership"),
}
INDUSTRIES = ["Fintech","Manufacturing","Banking and NBFC","IT Services","Retail and E-commerce",
"Healthcare","Consulting","Real Estate","Logistics","Education"]
ACTION_VERBS = ["Managed","Prepared","Analysed","Improved","Automated","Led","Reduced","Increased",
"Reconciled","Delivered","Streamlined","Strengthened","Partnered","Implemented","Monitored"]

def build_role_db():
    db = {}
    for category, roles in ROLE_NAMES.items():
        data = CATEGORY_DATA[category]
        for role in roles:
            role_words = [w for w in re.split(r"[^A-Za-z]+", role) if len(w) > 2]
            db[role] = {"category":category,"keywords":data["keywords"],"tools":data["tools"],
                        "responsibilities":data["resp"],"certs":data["certs"],"projects":data["projects"],
                        "role_words":role_words}
    return db
ROLE_DB = build_role_db()
ALL_KEYWORDS = sorted(set(k for d in CATEGORY_DATA.values() for k in d["keywords"] + d["tools"]))

def generate_summary(role, seniority, years, industry, company_type="", previous_role="", fresher=False):
    info = ROLE_DB[role]; s = SENIORITY[seniority]
    if previous_role and previous_role.lower() != role.lower():
        return (f"Finance professional transitioning from {previous_role} to {role}, bringing transferable strengths in "
                f"{', '.join(info['keywords'][:5]).lower()}. {s['tone'].title()} profile with {years} years of experience "
                f"in {industry.lower()} sector, strong Excel and ERP skills, and a structured learning plan for "
                f"{info['category'].lower()} excellence.")
    if fresher or seniority == "Fresher":
        return (f"Motivated {role} fresher with strong academic foundation in accounting and finance, "
                f"specialising in {', '.join(info['keywords'][:5]).lower()}. Completed academic projects and practical "
                f"training using {', '.join(info['tools'][:3])}. Detail-oriented, quick learner and ready to contribute "
                f"to {company_type.lower() or 'finance'} team with accurate and timely work.")
    company_line = f" Experienced in {company_type.lower()} environment and stakeholder expectations." if company_type else ""
    return (f"{s['tone'].title()} {role} with {years} years of experience in {industry.lower()} sector, "
            f"specialising in {', '.join(info['keywords'][:5]).lower()}. Known for {s['lead']}, "
            f"accurate reporting, strong Excel and ERP skills, and timely compliance. "
            f"Seeking to contribute to {info['category'].lower()} excellence through process improvement, "
            f"data-backed analysis and stakeholder collaboration." + company_line)

def generate_achievements(role, seniority):
    base = [
     "Reduced month-end closing time by 20% through checklist standardisation and early reconciliations",
     "Improved report accuracy to 99%+ by introducing validation checks and review controls",
     "Cleared 90%+ aged reconciliation open items within one quarter",
     "Automated recurring Excel reports, saving 8-10 hours per month",
     "Supported audit closure with zero major observations in assigned areas",
     "Improved on-time compliance filing to 100% across assigned deadlines",
     "Built KPI dashboard used by management for weekly decision making",
     "Reduced manual errors through template standardisation and maker-checker controls"]
    if seniority in ["Manager","Senior Manager","Head / VP","Lead"]:
        base += ["Led a team and improved SLA adherence to 98%+",
                 "Delivered cost optimisation initiatives with measurable P&L impact"]
    return base

def dummy_experience(role, seniority, years, industry, company1, company2):
    try: y = max(0, int(float(str(years).split("-")[0].replace("+",""))))
    except Exception: y = 3
    current = date.today().year
    if y <= 1:
        return [{"title":role+" Intern" if seniority=="Fresher" else role,
                 "company":company1 or "ABC Finance Services Pvt Ltd",
                 "period":f"{current-1} - Present","industry":industry}]
    mid = current - max(1, y//2)
    return [{"title":role,"company":company1 or "ABC Fintech Pvt Ltd",
             "period":f"{mid} - Present","industry":industry},
            {"title":"Senior "+role if seniority in ["Manager","Senior Manager","Head / VP"] else role,
             "company":company2 or "XYZ Business Services Pvt Ltd",
             "period":f"{current-y} - {mid}","industry":industry}]


SYNONYMS = {"GST":["goods and services tax"],"TDS":["tax deducted at source"],
"FP&A":["financial planning and analysis"],"MIS Reporting":["management information system"],
"AP":["accounts payable"],"AR":["accounts receivable"],"R2R":["record to report"],
"P2P":["procure to pay"],"O2C":["order to cash"],"Ind AS":["indian accounting standards"],
"IFRS":["international financial reporting standards"],"AML":["anti money laundering"],
"KYC":["know your customer"],"NAV":["net asset value"],"DCF":["discounted cash flow"]}
WEAK_PHRASES = ["responsible for","worked on","helped in","involved in","duties included",
"various tasks","etc","hardworking","team player","go-getter","synergy","utilized"]
def dedupe(items):
    seen=set(); out=[]
    for x in items:
        k=str(x).strip().lower()
        if k and k not in seen:
            seen.add(k); out.append(str(x).strip())
    return out
def validate_contact(profile):
    issues=[]
    if profile.get("email") and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$",profile["email"]):
        issues.append("Email format looks invalid")
    digits=re.sub(r"\D","",profile.get("phone",""))
    if profile.get("phone") and len(digits)<10:
        issues.append("Phone should have at least 10 digits")
    if profile.get("linkedin") and "linkedin.com" not in profile["linkedin"].lower():
        issues.append("LinkedIn URL should contain linkedin.com")
    if not profile.get("name"): issues.append("Name is missing")
    return issues
def estimate_pages(d, one_page=False):
    chars=len(resume_plain_text(d))
    bullets=sum(len(e.get("bullets",d.get("bullets",[]))) for e in d.get("experience",[]))
    score=chars/5200 + bullets*0.035 + len(d.get("skills",[]))*0.012
    return round(max(0.6,score*(0.88 if one_page else 1.0)),2)
def resume_doctor(d):
    text=resume_plain_text(d); low=text.lower()
    words=len(text.split())
    sentence_text=" ".join([d.get("summary","")]+[b for e in d.get("experience",[]) for b in e.get("bullets",[])]+d.get("achievements",[]))
    sentences=[s for s in re.split(r"[.!?]+",sentence_text) if len(s.split())>2]
    avg_sentence=round(len(sentence_text.split())/max(1,len(sentences)),1)
    bullets=[]
    for e in d.get("experience",[]): bullets += e.get("bullets",[])
    bullets += d.get("achievements",[])
    dup=[b for b,n in Counter([b.lower() for b in bullets]).items() if n>1]
    weak=[w for w in WEAK_PHRASES if w in low]
    verb_hits=sum(1 for b in bullets if b.split() and b.split()[0].lower() in [v.lower() for v in ACTION_VERBS])
    verb_score=round(100*verb_hits/len(bullets)) if bullets else 0
    stuffing=[k for k in d.get("skills",[]) if low.count(k.lower())>4]
    readability=max(0,min(100,round(110-avg_sentence*2.2)))
    return {"words":words,"reading_seconds":round(words/3.3),"avg_sentence_words":avg_sentence,
            "readability":readability,"action_verb_score":verb_score,"weak_phrases":weak,
            "duplicate_bullets":dup,"keyword_stuffing":stuffing}
def salary_insight(role, seniority):
    base={"Fresher":(2.5,4.5),"Junior":(3.5,6),"Executive":(5,9),"Senior":(8,14),
          "Lead":(11,18),"Manager":(14,24),"Senior Manager":(20,35),"Head / VP":(30,60)}
    lo,hi=base.get(seniority,(5,9))
    cat=ROLE_DB[role]["category"]
    mult=1.25 if cat in ["Investment and Capital Markets","Leadership and Strategy"] else \
         1.15 if cat in ["FP&A and Business Finance","ERP Systems and Finance Analytics"] else 1.0
    return round(lo*mult,1),round(hi*mult,1)
def extract_old_resume(upload):
    name=upload.name.lower(); data=upload.getvalue()
    if name.endswith(".pdf"):
        try:
            import PyPDF2
            reader=PyPDF2.PdfReader(io.BytesIO(data))
            return "\n".join((pg.extract_text() or "") for pg in reader.pages)
        except Exception:
            return ""
    if name.endswith(".docx"):
        try:
            import docx
            doc=docx.Document(io.BytesIO(data))
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception:
            return ""
    return data.decode("utf-8",errors="ignore")
def profile_from_text(text):
    emails=re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+",text or "")
    phones=re.findall(r"(?:\+91[\s-]?)?[6-9]\d{9}\b",text or "")
    links=re.findall(r"https?://[^\s]+|linkedin\.com/in/[\w-]+",text or "")
    low=(text or "").lower()
    skills=[k for k in ALL_KEYWORDS if k.lower() in low]
    return {"email":emails[0] if emails else "","phone":phones[0] if phones else "",
            "linkedin":next((x for x in links if "linkedin" in x),""),"skills":skills[:20]}
def make_qr(link):
    if not link: return "",None
    try:
        import qrcode
        img=qrcode.make(link if link.startswith("http") else "https://"+link)
        buf=io.BytesIO(); img.save(buf,format="PNG")
        return base64.b64encode(buf.getvalue()).decode(),buf.getvalue()
    except Exception:
        return "",None
def make_auto_resume(profile, role, seniority, industry, company_type=""):
    info=ROLE_DB[role]; years=SENIORITY[seniority]["years"]
    bullets=info["responsibilities"][:7]
    exp=dummy_experience(role,seniority,years,industry,profile.get("company1",""),profile.get("company2",""))
    if len(exp)>1:
        exp[0]["bullets"]=bullets[:4]; exp[1]["bullets"]=bullets[4:]+info["responsibilities"][7:8]
    else:
        exp[0]["bullets"]=bullets
    contact=" | ".join([x for x in [profile.get("phone"),profile.get("email"),profile.get("location"),profile.get("linkedin")] if x])
    return {"name":profile.get("name") or "Your Name","role":role,"category":info["category"],
      "seniority":seniority,"contact":contact or "your@email.com | Bengaluru",
      "summary":generate_summary(role,seniority,years,industry,company_type),
      "skills":dedupe(info["keywords"][:10]+info["tools"][:4]),"experience":exp,"bullets":bullets,
      "achievements":generate_achievements(role,seniority)[:5],"projects":info["projects"],
      "education":profile.get("education",""),"certifications":info["certs"][:2],
      "languages":profile.get("languages","English"),"photo_b64":"","photo_bytes":None}

def extract_jd_keywords(text):
    low = (text or "").lower()
    return [k for k in ALL_KEYWORDS if k.lower() in low]

def ats_analysis(resume_text, target_keywords):
    low = (resume_text or "").lower()
    def present(k):
        return k.lower() in low or any(s in low for s in SYNONYMS.get(k,[]))
    hit = [k for k in target_keywords if present(k)]
    missing = [k for k in target_keywords if not present(k)]
    score = round(100*len(hit)/len(target_keywords)) if target_keywords else 0
    return score, hit, missing

def lines_to_list(text):
    return [x.strip(" •-") for x in (text or "").splitlines() if x.strip()]


SECTION_ORDERS = {
 "Standard": ["summary","skills","experience","achievements","projects","education","certifications","extras","custom"],
 "Skills First": ["skills","summary","experience","projects","achievements","education","certifications","extras","custom"],
 "Experience First": ["summary","experience","skills","achievements","projects","education","certifications","extras","custom"],
 "Projects First": ["summary","projects","skills","experience","achievements","education","certifications","extras","custom"],
 "Education First": ["summary","education","skills","projects","experience","achievements","certifications","extras","custom"],
}
def ordered_sections(d):
    order=d.get("section_order","Standard")
    if isinstance(order,str): order=SECTION_ORDERS.get(order,SECTION_ORDERS["Standard"])
    return order
def extra_lines(d):
    rows=[]
    if d.get("awards"): rows.append("Awards: "+d["awards"])
    if d.get("hobbies"): rows.append("Interests: "+d["hobbies"])
    if d.get("volunteer"): rows.append("Volunteer: "+d["volunteer"])
    if d.get("languages"): rows.append("Languages: "+d["languages"])
    if d.get("notice"): rows.append("Notice period: "+d["notice"])
    if d.get("work_auth"): rows.append("Work authorization: "+d["work_auth"])
    if d.get("relocation"): rows.append("Relocation: "+d["relocation"])
    return rows
def resume_plain_text(d):
    blocks={}
    blocks["summary"]=["SUMMARY",d.get("summary",""),""]
    prof=d.get("proficiency",{})
    skill_text=", ".join([f"{s} ({prof[s]})" if s in prof else s for s in d.get("skills",[])])
    blocks["skills"]=["SKILLS",skill_text,""]
    exp=["EXPERIENCE"]
    for e in d.get("experience",[]):
        exp.append(f"{e['title']} | {e['company']} | {e['period']}")
        exp += ["- "+b for b in e.get("bullets",d.get("bullets",[]))]
    blocks["experience"]=exp+[""]
    blocks["achievements"]=["ACHIEVEMENTS"]+["- "+a for a in d.get("achievements",[])]+[""]
    blocks["projects"]=["PROJECTS"]+["- "+x for x in d.get("projects",[])]+[""]
    blocks["education"]=["EDUCATION",d.get("education",""),""]
    blocks["certifications"]=["CERTIFICATIONS",", ".join(d.get("certifications",[])),""]
    blocks["extras"]=(["ADDITIONAL INFORMATION"]+extra_lines(d)+[""]) if extra_lines(d) else []
    blocks["custom"]=([d.get("custom_title","CUSTOM SECTION").upper(),d.get("custom_body",""),""] if d.get("custom_body") else [])
    parts=[d.get("name",""),d.get("role",""),d.get("contact",""),""]
    for key in ordered_sections(d): parts += blocks.get(key,[])
    return "\n".join(parts)

def html_preview(d, pal, template):
    esc=html_lib.escape; font=d.get("font_family","Arial")
    if template=="Executive":
        head_bg,head_color,accent="#0b1f3a","#ffffff","#d4af37"
    elif template in ["Classic","Minimal","ATS Plain"]:
        head_bg,head_color,accent="#ffffff",pal["a"],pal["b"]
    else:
        head_bg,head_color,accent=f"linear-gradient(120deg,{pal['a']},{pal['b']})","#ffffff",pal["accent"]
    align="center" if template=="Classic" else "left"
    prof=d.get("proficiency",{})
    if template=="ATS Plain":
        skills=esc(", ".join(d.get("skills",[])))
    else:
        skills="".join(f'<span class="chip">{esc(s)}{" · "+esc(prof[s]) if s in prof else ""}</span>' for s in d.get("skills",[]))
    exp=""
    for e in d.get("experience",[]):
        exp+=(f'<div class="job"><b>{esc(e["title"])}</b> · {esc(e["company"])} <span>{esc(e["period"])}</span></div><ul>')
        exp+="".join(f"<li>{esc(b)}</li>" for b in e.get("bullets",d.get("bullets",[])))+"</ul>"
    blocks={
      "summary":f"<h3>Professional Summary</h3><p>{esc(d.get('summary',''))}</p>",
      "skills":f"<h3>Core Skills and Keywords</h3><div>{skills}</div>",
      "experience":f"<h3>Professional Experience</h3>{exp}",
      "achievements":"<h3>Key Achievements</h3><ul>"+"".join(f"<li>{esc(a)}</li>" for a in d.get("achievements",[]))+"</ul>",
      "projects":"<h3>Projects</h3><ul>"+"".join(f"<li>{esc(x)}</li>" for x in d.get("projects",[]))+"</ul>",
      "education":f"<h3>Education</h3><p>{esc(d.get('education',''))}</p>",
      "certifications":f"<h3>Certifications</h3><p>{esc(', '.join(d.get('certifications',[])))}</p>",
      "extras":("<h3>Additional Information</h3><ul>"+"".join(f"<li>{esc(x)}</li>" for x in extra_lines(d))+"</ul>") if extra_lines(d) else "",
      "custom":(f"<h3>{esc(d.get('custom_title','Custom Section'))}</h3><p>{esc(d.get('custom_body',''))}</p>") if d.get("custom_body") else "",
    }
    body="".join(blocks.get(k,"") for k in ordered_sections(d))
    photo=f'<img src="data:image/png;base64,{d["photo_b64"]}" class="photo">' if d.get("photo_b64") and template!="ATS Plain" else ""
    qr=f'<img src="data:image/png;base64,{d["qr_b64"]}" class="qr">' if d.get("qr_b64") and template!="ATS Plain" else ""
    return f"""
<style>body{{font-family:{font},Arial,sans-serif;background:#e8eef3;margin:0;padding:18px}}
.page{{background:#fff;max-width:820px;margin:auto;border-radius:14px;overflow:hidden;box-shadow:0 12px 34px rgba(0,0,0,.16)}}
.head{{background:{head_bg};color:{head_color};padding:26px 30px;text-align:{align};border-bottom:4px solid {accent}}}
.head h1{{margin:0;font-size:30px}}.head h2{{margin:5px 0;font-size:17px;color:{accent}}}
.head p{{margin:4px 0;opacity:.94;font-size:13px}}
.photo{{width:92px;height:92px;object-fit:cover;border-radius:50%;float:right;margin-left:12px}}
.qr{{width:72px;height:72px;float:right;margin-left:12px;background:#fff;padding:4px;border-radius:8px}}
.body{{padding:24px 30px}}h3{{color:{pal['b']};border-bottom:2px solid {accent};padding-bottom:5px;text-transform:uppercase;font-size:15px;letter-spacing:.6px}}
.chip{{display:inline-block;background:#eef6f4;border:1px solid #cfe6df;color:#0f3d36;border-radius:999px;padding:4px 10px;margin:3px;font-size:12px;font-weight:600}}
li{{margin:5px 0;line-height:1.45;font-size:14px}}p{{line-height:1.55;font-size:14px}}
.job{{margin-top:12px;font-size:15px}}.job span{{float:right;color:#64748b;font-size:13px}}
</style><div class="page"><div class="head">{photo}{qr}<h1>{esc(d.get('name',''))}</h1>
<h2>{esc(d.get('role',''))}</h2><p>{esc(d.get('contact',''))}</p></div>
<div class="body">{body}</div></div>"""

def pdf_bytes(d, pal, template, one_page):
    from reportlab.lib.pagesizes import A4, LETTER
    from reportlab.lib.units import mm
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, HRFlowable
    font_map={"Arial":("Helvetica","Helvetica-Bold"),"Times":("Times-Roman","Times-Bold"),
              "Courier":("Courier","Courier-Bold"),"Georgia":("Times-Roman","Times-Bold")}
    regular,bold=font_map.get(d.get("font_family","Arial"),font_map["Arial"])
    page=LETTER if d.get("page_size")=="Letter" else A4
    density=d.get("density","Normal"); margin={"Compact":12,"Normal":16,"Spacious":20}.get(density,16)
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=page,leftMargin=margin*mm,rightMargin=margin*mm,
        topMargin=12*mm,bottomMargin=12*mm,title=f"{d.get('name','')} - {d.get('role','')}")
    fs=8.8 if one_page or density=="Compact" else 10.2
    if template=="Executive":
        head_bg,head_text,accent=HexColor("#0b1f3a"),white,HexColor("#d4af37")
    elif template in ["Classic","Minimal","ATS Plain"]:
        head_bg,head_text,accent=white,HexColor(pal["a"]),HexColor(pal["b"])
    else:
        head_bg,head_text,accent=HexColor(pal["a"]),white,HexColor(pal["accent"])
    align=TA_CENTER if template=="Classic" else TA_LEFT
    styles={
      "name":ParagraphStyle("name",fontName=bold,fontSize=22,leading=25,textColor=head_text,alignment=align),
      "role":ParagraphStyle("role",fontName=bold,fontSize=12.5,leading=15,textColor=accent,alignment=align),
      "contact":ParagraphStyle("contact",fontName=regular,fontSize=8.8,leading=11,textColor=head_text,alignment=align),
      "h":ParagraphStyle("h",fontName=bold,fontSize=11.5,leading=14,textColor=HexColor(pal["b"]),spaceBefore=10,spaceAfter=4),
      "body":ParagraphStyle("body",fontName=regular,fontSize=fs,leading=fs+3.4,spaceAfter=4),
      "bullet":ParagraphStyle("bullet",fontName=regular,fontSize=fs,leading=fs+3.4,leftIndent=13,bulletIndent=4,spaceAfter=2.5),
      "job":ParagraphStyle("job",fontName=bold,fontSize=fs+0.8,leading=fs+4,spaceBefore=6)}
    def P(text,style="body"):
        return Paragraph(html_lib.escape(str(text)).replace("\n","<br/>"),styles[style])
    header_text=[P(d.get("name",""),"name"),P(d.get("role",""),"role"),P(d.get("contact",""),"contact")]
    def safe_image(data,width_mm):
        try:
            from PIL import Image as PILImage
            im=PILImage.open(io.BytesIO(data)); im.load(); im=im.convert("RGB")
            out=io.BytesIO(); im.save(out,format="PNG"); out.seek(0)
            return Image(out,width=width_mm*mm,height=width_mm*mm)
        except Exception:
            return None
    images=[]
    if d.get("photo_bytes") and template!="ATS Plain":
        im=safe_image(d["photo_bytes"],24)
        if im: images.append(im)
    if d.get("qr_bytes") and template!="ATS Plain":
        im=safe_image(d["qr_bytes"],22)
        if im: images.append(im)
    usable=210-2*margin if page==A4 else 216-2*margin
    if images:
        img_width=27*len(images)
        header=Table([[header_text]+images],colWidths=[(usable-img_width)*mm]+[27*mm]*len(images))
    else:
        header=Table([[header_text]],colWidths=[usable*mm])
    header.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),head_bg),
        ("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),
        ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LINEBELOW",(0,0),(-1,-1),2,accent)]))
    story=[header,Spacer(1,4*mm)]
    def section(title):
        story.append(P(title.upper(),"h")); story.append(HRFlowable(width="100%",thickness=1.1,color=accent))
    def bullets(items):
        for x in items: story.append(Paragraph(html_lib.escape(str(x)),styles["bullet"],bulletText="•"))
    def add_summary(): section("Professional Summary"); story.append(P(d.get("summary","")))
    def add_skills():
        section("Core Skills and Keywords"); prof=d.get("proficiency",{})
        labels=[f"{s} ({prof[s]})" if s in prof else s for s in d.get("skills",[])]
        rows=[labels[i:i+3] for i in range(0,len(labels),3)]
        rows=[r+[""]*(3-len(r)) for r in rows]
        t=Table([[P("• "+s) if s else P("") for s in row] for row in rows],colWidths=[usable/3*mm]*3)
        t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),2)])); story.append(t)
    def add_experience():
        section("Professional Experience")
        for e in d.get("experience",[]):
            story.append(P(f"{e['title']} | {e['company']} | {e['period']}","job"))
            bullets(e.get("bullets",d.get("bullets",[])))
    def add_achievements(): section("Key Achievements"); bullets(d.get("achievements",[]))
    def add_projects(): section("Projects"); bullets(d.get("projects",[]))
    def add_education(): section("Education"); story.append(P(d.get("education","")))
    def add_certs(): section("Certifications"); story.append(P(", ".join(d.get("certifications",[]))))
    def add_extras():
        if extra_lines(d): section("Additional Information"); bullets(extra_lines(d))
    def add_custom():
        if d.get("custom_body"): section(d.get("custom_title","Custom Section")); story.append(P(d["custom_body"]))
    adders={"summary":add_summary,"skills":add_skills,"experience":add_experience,
            "achievements":add_achievements,"projects":add_projects,"education":add_education,
            "certifications":add_certs,"extras":add_extras,"custom":add_custom}
    for key in ordered_sections(d):
        if key in adders: adders[key]()
    doc.build(story); return buf.getvalue()

def cover_letter_pdf(name, role, letter):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=18*mm,bottomMargin=18*mm)
    title=ParagraphStyle("t",fontName="Helvetica-Bold",fontSize=16,leading=20,spaceAfter=10)
    body=ParagraphStyle("b",fontName="Helvetica",fontSize=11,leading=16,spaceAfter=8)
    story=[Paragraph(html_lib.escape(name),title),Paragraph(html_lib.escape("Application for "+role),body),Spacer(1,4*mm)]
    for para in letter.split("\n\n"):
        story.append(Paragraph(html_lib.escape(para).replace("\n","<br/>"),body))
    doc.build(story); return buf.getvalue()

def docx_bytes(d):
    import docx
    doc=docx.Document(); doc.add_heading(d.get("name",""),0); doc.add_heading(d.get("role",""),1)
    doc.add_paragraph(d.get("contact","")); prof=d.get("proficiency",{})
    blocks={
      "summary":("Professional Summary",[d.get("summary","")],False),
      "skills":("Core Skills and Keywords",[", ".join([f"{s} ({prof[s]})" if s in prof else s for s in d.get("skills",[])])],False),
      "achievements":("Key Achievements",d.get("achievements",[]),True),
      "projects":("Projects",d.get("projects",[]),True),
      "education":("Education",[d.get("education","")],False),
      "certifications":("Certifications",[", ".join(d.get("certifications",[]))],False),
      "extras":("Additional Information",extra_lines(d),True),
      "custom":(d.get("custom_title","Custom Section"),[d.get("custom_body","")],False)}
    for key in ordered_sections(d):
        if key=="experience":
            doc.add_heading("Professional Experience",1)
            for e in d.get("experience",[]):
                doc.add_heading(f"{e['title']} | {e['company']} | {e['period']}",2)
                for b in e.get("bullets",d.get("bullets",[])): doc.add_paragraph(b,style="List Bullet")
        elif key in blocks:
            title,items,is_bullet=blocks[key]
            if not any(items): continue
            doc.add_heading(title,1)
            for x in items:
                if x: doc.add_paragraph(x,style="List Bullet" if is_bullet else None)
    buf=io.BytesIO(); doc.save(buf); return buf.getvalue()


def local_storage_html(payload):
    data = json.dumps(payload, default=str).replace("</script>","<\\/script>")
    st_html("""
<style>body{font-family:Arial}button{padding:10px 13px;border:0;border-radius:11px;margin:0 6px 8px 0;
background:linear-gradient(120deg,#0e7c66,#12b886);color:#fff;font-weight:700;cursor:pointer}
textarea{width:100%;height:110px;border:1px solid #cbd5e1;border-radius:12px;padding:10px}
#msg{font-weight:700;color:#0e7c66;margin:7px 0}</style>
<button onclick="saveLS()">💾 Save resume profile to browser</button>
<button onclick="loadLS()">📂 Load from browser</button>
<button onclick="clearLS()">🗑 Clear</button><div id="msg"></div>
<textarea id="box" placeholder="Loaded JSON appears here. Copy and paste in restore box."></textarea>
<script>const PAYLOAD=__DATA__;
function saveLS(){try{localStorage.setItem('finance_resume_builder',JSON.stringify(PAYLOAD));
document.getElementById('msg').innerText='Saved at '+new Date().toLocaleString();}
catch(e){document.getElementById('msg').innerText='Save failed: '+e.message;}}
function loadLS(){let v=localStorage.getItem('finance_resume_builder');
document.getElementById('box').value=v||'';
document.getElementById('msg').innerText=v?'Loaded. Copy JSON and paste below to restore.':'No saved profile found.';}
function clearLS(){localStorage.removeItem('finance_resume_builder');
document.getElementById('box').value='';document.getElementById('msg').innerText='Cleared.';}
</script>""".replace("__DATA__",data), height=250)

# ---------------- Session ----------------
ss = st.session_state
ss.setdefault("ui_theme","Teal Pro")
ss.setdefault("profile",{"name":"","email":"","phone":"","location":"Bengaluru","linkedin":"",
    "education":"M.Com - Karnataka State Open University","cert_custom":"","languages":"English, Hindi, Kannada",
    "company1":"","company2":"","photo_b64":"","photo_bytes":None,
    "notice":"30 days","work_auth":"Authorized to work in India","relocation":"Open to relocation",
    "awards":"","hobbies":"","volunteer":"","custom_title":"Custom Section","custom_body":""})
ss.setdefault("jd_text","")
ss.setdefault("resume_data",None)
ss.setdefault("extra_skills",[])
ss.setdefault("versions",[])
ss.setdefault("autosave",None)
PROFILE_FIELDS=["name","email","phone","location","linkedin","education","languages","company1","company2",
"cert_custom","notice","work_auth","relocation","awards","hobbies","volunteer","custom_title","custom_body"]
for _f in PROFILE_FIELDS:
    ss.setdefault("pf_"+_f, ss["profile"].get(_f,""))
def sync_profile_widgets(profile):
    for _f in PROFILE_FIELDS:
        ss["pf_"+_f]=profile.get(_f,"")

def go_to(target): ss["nav_screen"] = target
st.sidebar.selectbox("🎨 Theme", list(PALETTES.keys()), key="ui_theme")
template = st.sidebar.selectbox("Resume template",["Modern","Classic","Executive","Minimal","ATS Plain"],key="template_name")
screen = st.sidebar.radio("Screens",["1 · Resume Builder","2 · 200 Role Library","3 · ATS & JD Match",
"4 · Career Toolkit","5 · Analytics","6 · Export & Storage","7 · Advanced Tailor Lab",
"8 · Resume Doctor","9 · Versions & Bulk Export","10 · Career Growth Studio"], key="nav_screen")
st.sidebar.metric("Roles loaded", len(ROLE_DB))
st.sidebar.metric("Categories", len(ROLE_NAMES))
with st.sidebar.expander("✅ 95 Features Map (v2)"):
    for f in FEATURES: st.write(f)
pal = PALETTES[ss["ui_theme"]]

# ---------------- 1 Builder ----------------
if screen.startswith("1 ·"):
    st.subheader("1 · Auto Resume Builder")
    c1,c2,c3,c4 = st.columns(4)
    category = c1.selectbox("Select category", list(ROLE_NAMES.keys()),key="builder_category")
    if ss.get("builder_role") not in ROLE_NAMES[category]:
        ss["builder_role"]="Financial Analyst" if "Financial Analyst" in ROLE_NAMES[category] else ROLE_NAMES[category][0]
    role = c2.selectbox("Select role", ROLE_NAMES[category],key="builder_role")
    seniority = c3.selectbox("Seniority level", list(SENIORITY.keys()), index=2,key="builder_seniority")
    industry = c4.selectbox("Industry", INDUSTRIES,key="builder_industry")
    info = ROLE_DB[role]
    years_default = SENIORITY[seniority]["years"]
    st.info(f"Auto recommendations for **{role}**: keywords {', '.join(info['keywords'][:8])} · "
            f"tools {', '.join(info['tools'][:5])} · certifications {', '.join(info['certs'][:3])}")
    left,right = st.columns([1,1.15])
    with left:
        st.write("**Main information**")
        p = ss["profile"]
        p["name"] = st.text_input("Full name",placeholder="Example: Asha Rao",key="pf_name")
        a,b = st.columns(2)
        p["email"] = a.text_input("Email",placeholder="name@email.com",key="pf_email")
        p["phone"] = b.text_input("Phone",placeholder="+91 98765 43210",key="pf_phone")
        a,b = st.columns(2)
        p["location"] = a.text_input("Location",key="pf_location")
        years = b.text_input("Experience years",years_default,key=f"years_{seniority}")
        p["linkedin"] = st.text_input("LinkedIn URL",placeholder="linkedin.com/in/yourname",key="pf_linkedin")
        a,b = st.columns(2)
        p["company1"] = a.text_input("Current / dummy company 1",placeholder="ABC Fintech Pvt Ltd",key="pf_company1")
        p["company2"] = b.text_input("Previous / dummy company 2",placeholder="XYZ Services Pvt Ltd",key="pf_company2")
        p["education"] = st.text_input("Education",key="pf_education")
        p["languages"] = st.text_input("Languages",key="pf_languages")
        photo = st.file_uploader("Photo optional",type=["png","jpg","jpeg"])
        if photo:
            data = photo.getvalue()
            p["photo_bytes"] = data
            p["photo_b64"] = base64.b64encode(data).decode()
        with st.expander("⚙ Advanced resume settings (F55-F64, F75-F78)"):
            company_type=st.selectbox("Company type tailoring",
                ["","MNC","Startup","CA Firm","Bank / NBFC","Manufacturing","Shared Services","Consulting"])
            previous_role=st.text_input("Previous role for career transition, optional","")
            fresher_mode=st.toggle("Fresher academic emphasis mode",seniority=="Fresher")
            a,b=st.columns(2)
            font_family=a.selectbox("Font family",["Arial","Georgia","Times","Courier"])
            page_size=b.selectbox("Page size",["A4","Letter"])
            a,b=st.columns(2)
            density=a.selectbox("Margin density",["Normal","Compact","Spacious"])
            section_order=b.selectbox("Section order",list(SECTION_ORDERS.keys()))
            qr_toggle=st.toggle("Add LinkedIn QR code",False)
            p["notice"]=st.text_input("Notice period",key="pf_notice")
            p["work_auth"]=st.text_input("Work authorization",key="pf_work_auth")
            p["relocation"]=st.text_input("Relocation",key="pf_relocation")
            p["awards"]=st.text_input("Awards",key="pf_awards")
            p["hobbies"]=st.text_input("Hobbies / interests",key="pf_hobbies")
            p["volunteer"]=st.text_input("Volunteer work",key="pf_volunteer")
            p["custom_title"]=st.text_input("Custom section title",key="pf_custom_title")
            p["custom_body"]=st.text_area("Custom section body",key="pf_custom_body",height=80)
            if st.button("↺ Reset generated content for this role"):
                for k in list(ss.keys()):
                    if k.startswith(("summary_","bullets_","ach_","proj_","skills_","certs_")):
                        del ss[k]
                ss["extra_skills"]=[]
                st.rerun()
        issues=validate_contact(p)
        for issue in issues:
            st.warning(issue)
        st.write("**Auto skills and keywords: select what you want**")
        skill_options = list(dict.fromkeys(info["keywords"]+info["tools"]))
        skills = st.multiselect("Skills",skill_options,default=skill_options[:14],
                                key=f"skills_{role}_{seniority}")
        custom = st.text_input("Add custom skills comma separated","")
        if custom:
            skills += [x.strip() for x in custom.split(",") if x.strip()]
        skills=dedupe(skills+ss.get("extra_skills",[]))
        if ss.get("extra_skills"):
            st.caption("JD inserted skills: "+", ".join(ss["extra_skills"]))
        certs = st.multiselect("Certifications",info["certs"],default=info["certs"][:2],
                               key=f"certs_{role}")
        p["cert_custom"] = st.text_input("Other certifications",key="pf_cert_custom")
        if p["cert_custom"]:
            certs += [x.strip() for x in p["cert_custom"].split(",") if x.strip()]
        certs=dedupe(certs)
        proficiency={}
        with st.expander("Skill proficiency matrix, top skills"):
            for s in skills[:6]:
                proficiency[s]=st.selectbox(s,["Expert","Advanced","Intermediate","Basic"],
                    index=1,key=f"prof_{role}_{s}")
        bullet_count = st.slider("Experience bullets",4,10,7)
        one_page = st.toggle("One-page PDF mode",False)
        summary = st.text_area("Auto summary, editable",
            generate_summary(role,seniority,years,industry,company_type,previous_role,fresher_mode),height=120,
            key=f"summary_{role}_{seniority}_{industry}_{years}_{company_type}_{previous_role}_{fresher_mode}")
        bullet_default="\n".join(info["responsibilities"][:bullet_count])
        override=ss.get("bullets_override",{})
        if override.get("role")==role and override.get("text"):
            bullet_default=override["text"]
        bullets_text = st.text_area("Auto experience bullets, editable one per line",
            bullet_default,height=190,
            key=f"bullets_{role}_{bullet_count}_{hashlib.md5(bullet_default.encode()).hexdigest()[:8]}")
        achievements_text = st.text_area("Auto achievements with metrics, editable",
            "\n".join(generate_achievements(role,seniority)[:5]),height=140,
            key=f"ach_{role}_{seniority}")
        projects_text = st.text_area("Auto projects, editable",
            "\n".join(info["projects"]),height=90,key=f"proj_{role}")
    contact = " | ".join([x for x in [p["phone"],p["email"],p["location"],p["linkedin"]] if x])
    all_bullets=dedupe(lines_to_list(bullets_text))
    experience=dummy_experience(role,seniority,years,industry,p["company1"],p["company2"])
    if len(experience)>1:
        split=max(3,(len(all_bullets)+1)//2)
        experience[0]["bullets"]=all_bullets[:split]
        previous=all_bullets[split:]
        if len(previous)<3:
            previous += [x for x in info["responsibilities"] if x not in all_bullets][:3-len(previous)]
        experience[1]["bullets"]=previous
    else:
        experience[0]["bullets"]=all_bullets
    qr_b64,qr_bytes=make_qr(p["linkedin"]) if qr_toggle else ("",None)
    d = {"name":p["name"] or "Your Name","role":role,"category":category,"seniority":seniority,
         "industry":industry,"company_type":company_type,
         "contact":contact or "+91 98765 43210 | your@email.com | Bengaluru",
         "summary":summary,"skills":skills,"proficiency":proficiency,
         "experience":experience,"bullets":all_bullets,
         "achievements":dedupe(lines_to_list(achievements_text)),
         "projects":dedupe(lines_to_list(projects_text)),"education":p["education"],
         "certifications":certs,"languages":p["languages"],
         "notice":p["notice"],"work_auth":p["work_auth"],"relocation":p["relocation"],
         "awards":p["awards"],"hobbies":p["hobbies"],"volunteer":p["volunteer"],
         "custom_title":p["custom_title"],"custom_body":p["custom_body"],
         "font_family":font_family,"page_size":page_size,"density":density,
         "section_order":section_order,"qr_b64":qr_b64,"qr_bytes":qr_bytes,
         "photo_b64":p.get("photo_b64",""),"photo_bytes":p.get("photo_bytes")}
    ss["resume_data"] = d
    ss["autosave"]={"profile":{k:v for k,v in p.items() if k not in ["photo_bytes","photo_b64"]},
                    "role":role,"category":category,"seniority":seniority,"industry":industry,
                    "saved_at":date.today().isoformat()}
    completeness = round(100*sum(bool(x) for x in [p["name"],p["email"],p["phone"],p["location"],
        p["linkedin"],p["education"],skills,summary])/8)
    with right:
        a,b,c = st.columns(3)
        a.metric("Profile completeness",f"{completeness}%")
        target = info["keywords"]+info["tools"]
        score,hit,missing = ats_analysis(resume_plain_text(d),target)
        b.metric("Role keyword score",f"{score}%")
        c.metric("Keywords matched",f"{len(hit)}/{len(target)}")
        if missing: st.caption("Add if true for you: "+", ".join(missing[:8]))
        doctor=resume_doctor(d); pages=estimate_pages(d,one_page)
        a,b,c=st.columns(3)
        a.metric("Estimated pages",pages); b.metric("Word count",doctor["words"])
        c.metric("Readability",f"{doctor['readability']}%")
        if one_page and pages>1.15:
            st.warning("One-page mode may overflow. Reduce bullets, skills or use Compact density.")
        lo,hi=salary_insight(role,seniority)
        st.caption(f"Indicative India salary range for {seniority} {role}: ₹{lo} to ₹{hi} LPA. Market varies by city and company.")
        st.write("**Live HTML preview**")
        st_html(html_preview(d,pal,template),height=920,scrolling=True)
        fname = re.sub(r"[^A-Za-z0-9]+","_",d["name"]).strip("_") or "Resume"
        rname = re.sub(r"[^A-Za-z0-9]+","_",role).strip("_")
        x,y = st.columns(2)
        try:
            x.download_button("⬇ Download PDF Resume",pdf_bytes(d,pal,template,one_page),
                f"{fname}_{rname}.pdf","application/pdf",use_container_width=True)
        except Exception as e:
            x.error(f"PDF error: {e}")
        try:
            y.download_button("⬇ Download DOCX",docx_bytes(d),f"{fname}_{rname}.docx",
                use_container_width=True)
        except Exception as e:
            y.error(f"DOCX error: {e}")
        x.download_button("⬇ Download TXT",resume_plain_text(d),f"{fname}_{rname}.txt",use_container_width=True)
        y.download_button("⬇ Download HTML",html_preview(d,pal,template),f"{fname}_{rname}.html",
                          "text/html",use_container_width=True)

# ---------------- 2 Role Library ----------------
elif screen.startswith("2 ·"):
    st.subheader("2 · 200 Finance and Accounting Roles")
    q = st.text_input("Search role, category or keyword","")
    cat = st.selectbox("Category",["All"]+list(ROLE_NAMES.keys()))
    rows = [{"Role":r,"Category":v["category"],"Top keywords":", ".join(v["keywords"][:6]),
             "Tools":", ".join(v["tools"][:4]),"Certifications":", ".join(v["certs"][:3])}
            for r,v in ROLE_DB.items() if cat=="All" or v["category"]==cat]
    df = pd.DataFrame(rows)
    if q:
        df = df[df.astype(str).apply(lambda col: col.str.contains(q,case=False,na=False)).any(axis=1)]
    st.metric("Roles shown",len(df))
    st.dataframe(df,use_container_width=True,height=620)
    st.download_button("⬇ Download 200 roles CSV",df.to_csv(index=False),"finance_200_roles.csv")

# ---------------- 3 ATS ----------------
elif screen.startswith("3 ·"):
    st.subheader("3 · ATS and JD Match")
    d = ss.get("resume_data")
    if not d:
        st.info("Build resume in Screen 1 first.")
    else:
        ss["jd_text"] = st.text_area("Paste job description here",ss["jd_text"],height=220)
        jd_keys = extract_jd_keywords(ss["jd_text"])
        target = jd_keys or ROLE_DB[d["role"]]["keywords"]
        score,hit,missing = ats_analysis(resume_plain_text(d),target)
        a,b,c = st.columns(3)
        a.metric("ATS keyword score",f"{score}%"); b.metric("Matched",len(hit)); c.metric("Missing",len(missing))
        st.progress(score/100)
        st.write("**Matched keywords:**",", ".join(hit) or "None")
        st.write("**Missing keywords, add only if true:**",", ".join(missing) or "None")
        text = resume_plain_text(d).lower()
        density = pd.DataFrame([{"Keyword":k,"Count":text.count(k.lower())} for k in target])
        st.dataframe(density.sort_values("Count",ascending=False),use_container_width=True)
        checks = {"Name present":d["name"]!="Your Name","Email or phone in contact":"@" in d["contact"] or "+91" in d["contact"],
                  "Skills 10+":len(d["skills"])>=10,"Metrics in achievements":any(any(ch.isdigit() for ch in a) for a in d["achievements"]),
                  "Action verbs used":any(v.lower() in text for v in ACTION_VERBS),
                  "Education present":bool(d["education"])}
        st.write("**ATS health checker**")
        st.dataframe(pd.DataFrame([{"Check":k,"Status":"PASS" if v else "FIX"} for k,v in checks.items()]),
                     use_container_width=True)
        st.write("**Action verbs to use:**",", ".join(ACTION_VERBS))

# ---------------- 4 Toolkit ----------------
elif screen.startswith("4 ·"):
    st.subheader("4 · Career Toolkit")
    d = ss.get("resume_data")
    if not d:
        st.info("Build resume in Screen 1 first.")
    else:
        info = ROLE_DB[d["role"]]
        tab1,tab2,tab3,tab4 = st.tabs(["Cover letter","LinkedIn","Interview Q&A","Compare and recommend"])
        with tab1:
            letter = (f"Dear Hiring Team,\n\nI am applying for the {d['role']} role. {d['summary']}\n\n"
                      f"My strengths include {', '.join(d['skills'][:8])}. "
                      f"I would welcome an opportunity to discuss how I can contribute to your finance team.\n\n"
                      f"Regards,\n{d['name']}\n{d['contact']}")
            st.text_area("Cover letter",letter,height=300)
            st.download_button("⬇ Cover letter TXT",letter,"cover_letter.txt")
        with tab2:
            headline = f"{d['role']} | {', '.join(d['skills'][:5])} | {d['category']}"
            st.text_input("LinkedIn headline",headline)
            st.text_area("LinkedIn About",d["summary"]+"\n\nCore skills: "+", ".join(d["skills"]),height=220)
        with tab3:
            questions = [f"Tell me about your experience relevant to {d['role']}.",
             f"How do you handle {info['keywords'][0].lower()} and {info['keywords'][1].lower()}?",
             "Explain your month-end close process step by step.",
             "How do you ensure accuracy and internal control in your work?",
             f"Which tools have you used: {', '.join(info['tools'][:4])}?",
             "Tell me about a process improvement you delivered with numbers.",
             "How do you handle tight deadlines and audit queries?",
             f"What are your strengths for {d['category']} roles?"]
            for i,q in enumerate(questions,1): st.write(f"**Q{i}.** {q}")
            st.write("**Skill-gap learning plan**")
            missing = [k for k in info["keywords"] if k not in d["skills"]]
            st.dataframe(pd.DataFrame([{"Learn next":k,"Suggested action":"Practice with sample data and add project proof"}
                                       for k in missing[:8]]),use_container_width=True)
        with tab4:
            other = st.selectbox("Compare with role",list(ROLE_DB.keys()))
            a,b = set(info["keywords"]),set(ROLE_DB[other]["keywords"])
            st.write(f"**Common keywords:** {', '.join(sorted(a&b)) or 'None'}")
            st.write(f"**Only in {d['role']}:** {', '.join(sorted(a-b))}")
            st.write(f"**Only in {other}:** {', '.join(sorted(b-a))}")
            my = st.multiselect("Your skills for role recommendation",ALL_KEYWORDS,
                                default=[s for s in d["skills"] if s in ALL_KEYWORDS][:10])
            rec = []
            for r,v in ROLE_DB.items():
                overlap = len(set(my)&set(v["keywords"]+v["tools"]))
                if overlap: rec.append({"Recommended role":r,"Category":v["category"],"Skill match":overlap})
            st.dataframe(pd.DataFrame(rec).sort_values("Skill match",ascending=False).head(15),
                         use_container_width=True)

# ---------------- 5 Analytics ----------------
elif screen.startswith("5 ·"):
    st.subheader("5 · Analytics")
    counts = pd.Series({k:len(v) for k,v in ROLE_NAMES.items()})
    st.write("**Roles by category, total 200**")
    try:
        import plotly.express as px
        st.plotly_chart(px.bar(x=counts.index,y=counts.values,labels={"x":"Category","y":"Roles"}),
                        use_container_width=True)
    except Exception:
        st.bar_chart(counts)
    d = ss.get("resume_data")
    if d:
        info = ROLE_DB[d["role"]]
        st.write(f"**Selected role keyword map: {d['role']}**")
        st.dataframe(pd.DataFrame([{"Keyword":k,"In resume":"Yes" if k in d["skills"] else "No"}
                                   for k in info["keywords"]+info["tools"]]),use_container_width=True)
    all_kw = Counter(k for v in ROLE_DB.values() for k in v["keywords"])
    st.write("**Most common finance keywords across 200 roles**")
    st.bar_chart(pd.Series(dict(all_kw.most_common(15))))

# ---------------- 6 Export & Storage ----------------
elif screen.startswith("6 ·"):
    st.subheader("6 · Export, Local Storage and Deploy Pack")
    d = ss.get("resume_data")
    payload = {"profile":{k:v for k,v in ss["profile"].items() if k not in ["photo_bytes","photo_b64"]},
               "resume_data":{k:v for k,v in (d or {}).items() if k not in ["photo_bytes","photo_b64"]}}
    a,b = st.columns(2)
    a.download_button("⬇ Export profile JSON",json.dumps(payload,indent=2,default=str),"resume_profile.json")
    imp = b.file_uploader("Import profile JSON",type=["json"])
    if imp:
        fh = hashlib.md5(imp.getvalue()).hexdigest()
        if ss.get("last_import") != fh:
            try:
                data = json.loads(imp.getvalue().decode("utf-8"))
                ss["profile"].update(data.get("profile",{}))
                sync_profile_widgets(ss["profile"])
                ss["last_import"] = fh
                st.success("Profile imported and synced. Open Resume Builder.")
                st.rerun()
            except Exception as e:
                st.error(f"Invalid JSON: {e}")
    local_storage_html(payload)
    restore = st.text_area("Paste localStorage JSON to restore",height=120)
    if st.button("Restore pasted JSON") and restore.strip():
        try:
            data = json.loads(restore)
            ss["profile"].update(data.get("profile",{}))
            sync_profile_widgets(ss["profile"])
            st.success("Restored and synced. Open Resume Builder.")
            st.rerun()
        except Exception as e:
            st.error(f"Restore failed: {e}")
    st.divider()
    st.write("**GitHub deploy pack**")
    if st.button("Generate deploy ZIP"):
        buf = io.BytesIO()
        try: app_code = open(__file__,encoding="utf-8").read()
        except Exception: app_code = "# app.py source not readable in this environment"
        with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("app.py",app_code)
            z.writestr("requirements.txt",
                "streamlit>=1.40\npandas>=2.2\nreportlab>=4.2\npython-docx>=1.1\nplotly>=5.22\nPyPDF2>=3.0\nqrcode[pil]>=7.4\n")
            z.writestr("README.md","# Finance Resume Builder\nUpload app.py + requirements.txt to GitHub. "
                       "Deploy on share.streamlit.io with main file app.py.\n")
        st.download_button("⬇ Download GitHub deploy pack",buf.getvalue(),"resume_builder_github_pack.zip")

# ---------------- 7 Advanced Tailor Lab ----------------
elif screen.startswith("7 ·"):
    st.subheader("7 · Advanced Tailor Lab  (F73-F79, F84-F86)")
    d=ss.get("resume_data")
    if not d:
        st.info("Build resume in Screen 1 first.")
    else:
        st.write("**JD keyword insertion**")
        ss["jd_text"]=st.text_area("Paste target JD",ss["jd_text"],height=180,key="tailor_jd")
        jd_keys=extract_jd_keywords(ss["jd_text"])
        score,hit,missing=ats_analysis(resume_plain_text(d),jd_keys or ROLE_DB[d["role"]]["keywords"])
        a,b,c=st.columns(3)
        a.metric("JD match",f"{score}%"); b.metric("Matched",len(hit)); c.metric("Missing",len(missing))
        st.write("**Missing keywords:**",", ".join(missing) or "None")
        x,y=st.columns(2)
        if x.button("➕ Add missing keywords to resume skills"):
            ss["extra_skills"]=dedupe(ss.get("extra_skills",[])+missing)
            st.success("Added. Open Resume Builder and remove any skill that is not true for you.")
        if y.button("Clear inserted JD skills"):
            ss["extra_skills"]=[]; st.success("Cleared inserted skills.")
        st.divider()
        st.write("**Import old resume and extract profile**")
        old=st.file_uploader("Upload old resume PDF, DOCX or TXT",type=["pdf","docx","txt"],key="old_resume")
        if old:
            text=extract_old_resume(old)
            found=profile_from_text(text)
            st.write(found)
            with st.expander("Extracted old resume text"): st.text(text[:6000])
            if st.button("Apply extracted email, phone, LinkedIn and skills"):
                for k in ["email","phone","linkedin"]:
                    if found.get(k): ss["profile"][k]=found[k]
                sync_profile_widgets(ss["profile"])
                ss["extra_skills"]=dedupe(ss.get("extra_skills",[])+found["skills"])
                st.success("Applied and synced. Open Resume Builder.")
        st.divider()
        st.write("**Career gap explanation generator**")
        a,b,c=st.columns(3)
        gap_months=a.text_input("Gap duration","6 months")
        gap_reason=b.selectbox("Reason",["Family responsibilities","Health recovery","Higher studies",
            "Certification preparation","Job search","Personal project"])
        gap_activity=c.text_input("What you did","Completed finance certification and Excel projects")
        gap_text=(f"I took a planned career break of {gap_months} for {gap_reason.lower()}. "
                  f"During this period, I {gap_activity[0].lower()+gap_activity[1:] if gap_activity else 'kept my skills updated'}. "
                  f"I am now fully available and focused on returning to a {d['role']} role.")
        st.text_area("Gap explanation",gap_text,height=100)
        st.divider()
        letter=(f"Dear Hiring Team,\n\nI am applying for the {d['role']} role. {d['summary']}\n\n"
                f"My strengths include {', '.join(d['skills'][:8])}. I would welcome an opportunity to discuss "
                f"how I can contribute to your finance team.\n\nRegards,\n{d['name']}\n{d['contact']}")
        tab1,tab2,tab3=st.tabs(["Cover letter PDF","Application email","Follow-up emails"])
        with tab1:
            st.text_area("Cover letter",letter,height=260,key="tailor_letter")
            st.download_button("⬇ Cover letter PDF",cover_letter_pdf(d["name"],d["role"],letter),
                               "cover_letter.pdf","application/pdf")
        with tab2:
            email=(f"Subject: Application for {d['role']} | {d['name']}\n\nDear Hiring Team,\n\n"
                   f"I am interested in the {d['role']} position. {d['summary']}\n\n"
                   f"Please find my resume attached. I would be glad to discuss my fit for the role.\n\n"
                   f"Regards,\n{d['name']}\n{d['contact']}")
            st.text_area("Application email",email,height=260)
        with tab3:
            follow=(f"Subject: Follow-up on {d['role']} application\n\nDear Hiring Team,\n\n"
                    f"I wanted to follow up on my application for the {d['role']} role submitted recently. "
                    f"I remain very interested and would welcome an opportunity to discuss my experience.\n\n"
                    f"Regards,\n{d['name']}")
            thanks=(f"Subject: Thank you for the interview\n\nDear Interviewer,\n\n"
                    f"Thank you for discussing the {d['role']} role with me. I enjoyed learning about your team "
                    f"and I am excited about the opportunity to contribute.\n\nRegards,\n{d['name']}")
            st.text_area("Follow-up email",follow,height=180)
            st.text_area("Thank-you email",thanks,height=180)

# ---------------- 8 Resume Doctor ----------------
elif screen.startswith("8 ·"):
    st.subheader("8 · Resume Doctor  (F65-F72)")
    d=ss.get("resume_data")
    if not d:
        st.info("Build resume in Screen 1 first.")
    else:
        doctor=resume_doctor(d)
        a,b,c,dcol=st.columns(4)
        a.metric("Words",doctor["words"]); b.metric("Reading time",f"{doctor['reading_seconds']} sec")
        c.metric("Readability",f"{doctor['readability']}%"); dcol.metric("Action verb score",f"{doctor['action_verb_score']}%")
        a,b,c=st.columns(3)
        a.metric("Estimated pages",estimate_pages(d)); b.metric("Avg sentence words",doctor["avg_sentence_words"])
        c.metric("Weak phrases",len(doctor["weak_phrases"]))
        st.write("**Contact validation:**",validate_contact(ss["profile"]) or "All contact checks passed")
        st.write("**Weak phrases found:**",", ".join(doctor["weak_phrases"]) or "None")
        st.write("**Duplicate bullets:**",doctor["duplicate_bullets"] or "None")
        st.write("**Keyword stuffing risk:**",", ".join(doctor["keyword_stuffing"]) or "None")
        replacements={"responsible for":"Managed","worked on":"Delivered","helped in":"Supported",
                      "involved in":"Contributed to","duties included":"Key work included"}
        cleaned=[]
        for e in d["experience"]:
            for bullet in e.get("bullets",[]):
                x=bullet
                for weak,strong in replacements.items():
                    x=re.sub(weak,strong,x,flags=re.I)
                cleaned.append(x)
        cleaned=dedupe(cleaned)
        st.text_area("Cleaned bullets, duplicates removed and weak phrases improved",
                     "\n".join(cleaned),height=220,key="doctor_cleaned")
        if st.button("Apply cleaned bullets to Resume Builder"):
            ss["bullets_override"]={"role":d["role"],"text":"\n".join(cleaned)}
            st.success("Applied. Open Resume Builder to review.")
        st.write("**Doctor suggestions**")
        suggestions=[]
        if doctor["words"]>900: suggestions.append("Resume is long. Reduce bullets or use Compact density.")
        if doctor["words"]<350: suggestions.append("Resume is short. Add projects, achievements and keywords.")
        if doctor["action_verb_score"]<60: suggestions.append("Start more bullets with action verbs like Managed, Reduced, Automated.")
        if not any(any(ch.isdigit() for ch in a) for a in d["achievements"]):
            suggestions.append("Add numbers and metrics to achievements.")
        if len(d["skills"])<10: suggestions.append("Add more relevant skills and tools.")
        if not suggestions: suggestions.append("Resume health looks strong. Tailor keywords for each JD.")
        for s in suggestions: st.write("- "+s)

# ---------------- 9 Versions & Bulk Export ----------------
elif screen.startswith("9 ·"):
    st.subheader("9 · Versions, Clone and Bulk Export  (F80-F83)")
    d=ss.get("resume_data")
    if not d:
        st.info("Build resume in Screen 1 first.")
    else:
        def restore_version(v):
            ss["profile"].update(v.get("profile",{}))
            sync_profile_widgets(ss["profile"])
            ss["builder_category"]=v["category"]; ss["builder_role"]=v["role"]
            ss["builder_seniority"]=v["seniority"]; ss["builder_industry"]=v.get("industry","Fintech")
            ss["nav_screen"]="1 · Resume Builder"
        def switch_role(target):
            ss["builder_category"]=ROLE_DB[target]["category"]; ss["builder_role"]=target
            ss["nav_screen"]="1 · Resume Builder"
        a,b=st.columns([2,1])
        version_name=a.text_input("Version name",f"{d['role']} version {len(ss['versions'])+1}")
        if b.button("💾 Save snapshot"):
            snap={"name":version_name,"role":d["role"],"category":d["category"],
                  "seniority":d["seniority"],"industry":d.get("industry","Fintech"),
                  "profile":{k:v for k,v in ss["profile"].items() if k not in ["photo_bytes","photo_b64"]},
                  "skills":d["skills"],"words":len(resume_plain_text(d).split()),
                  "summary":d["summary"]}
            ss["versions"].append(snap); st.success("Snapshot saved.")
        if ss["versions"]:
            st.dataframe(pd.DataFrame([{k:v[k] for k in ["name","role","category","seniority","words"]}
                                       for v in ss["versions"]]),use_container_width=True)
            names=[v["name"] for v in ss["versions"]]
            a,b=st.columns(2)
            v1=ss["versions"][names.index(a.selectbox("Compare version A",names))]
            v2=ss["versions"][names.index(b.selectbox("Compare version B",names))]
            st.write(f"**Skills only in A:** {', '.join(sorted(set(v1['skills'])-set(v2['skills']))) or 'None'}")
            st.write(f"**Skills only in B:** {', '.join(sorted(set(v2['skills'])-set(v1['skills']))) or 'None'}")
            restore_name=st.selectbox("Restore version",names)
            st.button("Restore selected version",on_click=restore_version,
                      args=(ss["versions"][names.index(restore_name)],))
        st.divider()
        st.write("**Clone resume for another role**")
        target=st.selectbox("Target role",list(ROLE_DB.keys()),key="clone_role")
        cloned=make_auto_resume(ss["profile"],target,d["seniority"],d.get("industry","Fintech"))
        a,b=st.columns(2)
        a.download_button("⬇ Cloned role PDF",pdf_bytes(cloned,pal,template,False),
                          re.sub(r"[^A-Za-z0-9]+","_",target)+".pdf","application/pdf")
        b.button("Open cloned role in Builder",on_click=switch_role,args=(target,))
        st.divider()
        st.write("**Bulk PDF ZIP for selected roles, maximum 10**")
        bulk_roles=st.multiselect("Select roles",list(ROLE_DB.keys()),
                                  default=[d["role"]],max_selections=10)
        if st.button("Generate bulk PDF ZIP") and bulk_roles:
            buf=io.BytesIO()
            with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
                for r in bulk_roles:
                    rd=make_auto_resume(ss["profile"],r,d["seniority"],d.get("industry","Fintech"))
                    z.writestr(re.sub(r"[^A-Za-z0-9]+","_",r)+".pdf",pdf_bytes(rd,pal,template,False))
            st.download_button("⬇ Download bulk resumes ZIP",buf.getvalue(),"bulk_resumes.zip")
        st.write("**Export all formats ZIP**")
        if st.button("Generate all-format ZIP"):
            buf=io.BytesIO()
            with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
                z.writestr("resume.pdf",pdf_bytes(d,pal,template,False))
                z.writestr("resume.docx",docx_bytes(d))
                z.writestr("resume.txt",resume_plain_text(d))
                z.writestr("resume.html",html_preview(d,pal,template))
                z.writestr("profile.json",json.dumps({"profile":{k:v for k,v in ss["profile"].items()
                    if k not in ["photo_bytes","photo_b64"]}},indent=2,default=str))
            st.download_button("⬇ Download all formats ZIP",buf.getvalue(),"resume_all_formats.zip")

# ---------------- 10 Career Growth Studio ----------------
elif screen.startswith("10 ·"):
    st.subheader("10 · Career Growth Studio  (F87-F94)")
    d=ss.get("resume_data")
    if not d:
        st.info("Build resume in Screen 1 first.")
    else:
        info=ROLE_DB[d["role"]]
        tab1,tab2,tab3,tab4=st.tabs(["STAR and 30-60-90","Salary and roadmap","Freelance and appraisal","Promotion checklist"])
        with tab1:
            a,b=st.columns(2)
            situation=a.text_input("Situation","Month-end close was delayed every month")
            task=b.text_input("Task","I owned reconciliation and close checklist")
            action=a.text_input("Action","I automated tracker and cleared aged open items")
            result=b.text_input("Result","Close time reduced by 20% and audit queries dropped")
            star=(f"In my previous role, {situation[0].lower()+situation[1:] if situation else ''}. "
                  f"My responsibility was to ensure {task[0].lower()+task[1:] if task else ''}. "
                  f"I {action[0].lower()+action[1:] if action else ''}. "
                  f"As a result, {result[0].lower()+result[1:] if result else ''}.")
            st.text_area("STAR interview answer",star,height=130)
            plan=pd.DataFrame([
             {"Phase":"First 30 days","Focus":"Learn processes, systems, team and controls",
              "Actions":f"Understand {', '.join(info['keywords'][:3])}, SOPs and reporting calendar"},
             {"Phase":"Next 30 days","Focus":"Own deliverables and improve quality",
              "Actions":f"Handle {', '.join(info['keywords'][3:6])} independently and close open items"},
             {"Phase":"Next 30 days","Focus":"Improve and add value",
              "Actions":"Automate one report, build dashboard and suggest process improvement"}])
            st.dataframe(plan,use_container_width=True)
        with tab2:
            rows=[]
            for level in SENIORITY:
                lo,hi=salary_insight(d["role"],level)
                rows.append({"Seniority":level,"Indicative range LPA":f"{lo} to {hi}"})
            st.dataframe(pd.DataFrame(rows),use_container_width=True)
            st.write("**Certification roadmap**")
            st.dataframe(pd.DataFrame([{"Order":i+1,"Certification":c,
                "Suggested timeline":f"Month {i*3+1} to {i*3+3}"} for i,c in enumerate(info["certs"])]),
                use_container_width=True)
            missing=[k for k in info["keywords"] if k not in d["skills"]][:4]
            st.write("**Four-week skill learning plan**")
            st.dataframe(pd.DataFrame([{"Week":i+1,"Skill":k,
                "Practice":"Learn concepts, do sample exercise, build mini project, add proof to resume"}
                for i,k in enumerate(missing)]),use_container_width=True)
        with tab3:
            freelance=(f"{d['role']} | {', '.join(d['skills'][:6])}\n\n{d['summary']}\n\n"
                       f"Services: {', '.join(info['keywords'][:8])}. Tools: {', '.join(info['tools'][:5])}. "
                       f"Available for freelance accounting, reporting, reconciliation and finance support.")
            st.text_area("Freelance profile",freelance,height=220)
            appraisal=(f"During this review period, I contributed as {d['role']} by delivering accurate and timely work in "
                       f"{', '.join(d['skills'][:5])}. Key achievements: {' '.join(d['achievements'][:3])} "
                       f"Next period, I plan to strengthen {', '.join([k for k in info['keywords'] if k not in d['skills']][:3])} "
                       f"and take higher ownership in process improvement.")
            st.text_area("Appraisal self-review",appraisal,height=220)
        with tab4:
            checks=["Consistently meets deadlines","Handles work independently","Mentors juniors",
                    "Improves processes with measurable impact","Strong stakeholder communication",
                    "Audit and compliance ownership","Advanced Excel or ERP skills","Business understanding beyond accounting"]
            done=0
            for c in checks:
                if st.checkbox(c,key="promo_"+c): done+=1
            st.metric("Promotion readiness",f"{round(100*done/len(checks))}%")
            st.progress(done/len(checks))

