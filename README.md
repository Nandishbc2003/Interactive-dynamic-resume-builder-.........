# 💼 Job Application Applier v2

### Neat Animated Standard Edition · 60 Features · 40 Aspects · 9 Screens

<p align="center">
  <img src="https://images.unsplash.com/photo-1486312338219-ce68d2c6f44d?auto=format&fit=crop&w=1600&q=80" alt="Job application laptop work" width="100%">
</p>

<p align="center">
  <b>✨ Animated UI</b> · <b>🧭 Flowchart</b> · <b>🖼 Web Images</b> · <b>📊 Tables</b> · <b>🧩 40 Aspects</b> · <b>🤖 Hybrid Runner</b> · <b>🛡 Manual Gate</b>
</p>

---

## 📌 What is this app?

This is a **Streamlit + GitHub deployable** job application applier.

- Upload **Excel or CSV** with job links, company, role and related data
- App cleans links, removes duplicates and detects portal
- Profile vault stores your details, resume text, skills and answer bank
- ATS match checks job description keywords
- Queue builder creates **queue.json**
- Local Playwright runner opens browser and auto-fills forms
- Runner pauses only for **login, captcha, OTP and manual review**
- Results import back into tracker, Kanban and analytics

> Important: Streamlit Cloud runs the dashboard. Auto-fill runs on your own PC through the local runner, because login cookies, captcha and OTP belong to your browser session.

---

## 🧭 Flowchart

```mermaid
flowchart LR
    A["1<br/>Upload Excel"] --> B["2<br/>Map Columns"]
    B --> C["3<br/>Profile Vault"]
    C --> D["4<br/>ATS Match"]
    D --> E["5<br/>Build Queue"]
    E --> F{"Portal type?"}
    F -->|Direct ATS| G["Headless Try"]
    F -->|Login Portal| H["Visible Browser"]
    G --> I{"Captcha OTP Login?"}
    I -->|Yes| H
    I -->|No| J["Fill and Submit"]
    H --> K["User Solves Gate"]
    K --> J
    J --> L["Results CSV"]
    L --> M["Tracker and Analytics"]
```

### Flow explanation points

| Step | Stage | Explanation | User action |
|---:|---|---|---|
| 1 | Upload Excel | Job links, company, role, JD and deadline load | Upload file |
| 2 | Map Columns | RapidFuzz fuzzy mapping fixes different column names | Check mapping |
| 3 | Profile Vault | Name, contact, resume, skills and answers saved | Fill profile |
| 4 | ATS Match | JD keywords score and missing skills shown | Review match |
| 5 | Build Queue | Selected jobs become queue.json | Download queue |
| 6 | Hybrid Runner | Headless for direct ATS, visible for login portals | Run runner.py |
| 7 | Manual Gate | Captcha, OTP, login and review pause safely | Solve and continue |
| 8 | Track Results | Status, follow-up, Kanban and analytics update | Import results |

---

## 🖼 Similar job images from web URLs

Images are loaded from **Unsplash web URLs** in this README. They explain the job application mood visually.

| Image | Use for | Preview |
|---|---|---|
| Laptop Work | Excel upload and runner | <img src="https://images.unsplash.com/photo-1486312338219-ce68d2c6f44d?auto=format&fit=crop&w=600&q=80" width="260"> |
| Finance Analytics | Tracker and analytics | <img src="https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=600&q=80" width="260"> |
| Professional Profile | Candidate profile | <img src="https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=600&q=80" width="260"> |
| Planning Documents | Queue and checklist | <img src="https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?auto=format&fit=crop&w=600&q=80" width="260"> |
| Interview Ready | Follow-up and interview | <img src="https://images.unsplash.com/photo-1521791136064-7986c2920216?auto=format&fit=crop&w=600&q=80" width="260"> |
| Accounting Desk | Finance job applications | <img src="https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=600&q=80" width="260"> |

### Image URL table

| Image | Web URL |
|---|---|
| Laptop Work | https://images.unsplash.com/photo-1486312338219-ce68d2c6f44d?auto=format&fit=crop&w=1200&q=80 |
| Finance Analytics | https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=1200&q=80 |
| Professional Profile | https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=1200&q=80 |
| Planning Documents | https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?auto=format&fit=crop&w=1200&q=80 |
| Interview Ready | https://images.unsplash.com/photo-1521791136064-7986c2920216?auto=format&fit=crop&w=1200&q=80 |
| Accounting Desk | https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=1200&q=80 |

---

## ✨ Animated UI standard

| Animation or visual | Where | Effect |
|---|---|---|
| Gradient hero | Top banner | Professional blue and teal header |
| Metric cards | Sidebar and screens | Clean KPI cards |
| Kanban board | Screen 5 Tracker | HTML, CSS and JS status board |
| Plotly charts | Screen 6 Analytics | Interactive funnel and portal charts |
| Status colors | Tracker and queue | Applied, manual, skipped and follow-up states |
| README hero image | This file | Visual job application banner |
| README image table | This file | Similar images from web URLs |
| Mermaid flowchart | This file | Full hybrid workflow diagram |

---

## 🧩 40 aspects elaborating the full app

| No | Aspect | Group | Open | Main points |
|---:|---|---|---|---|
| 1 | 💼 App Overview | Start | All screens | Excel to queue to runner to tracker |
| 2 | 🏗 Hybrid Architecture | Start | Screen 4 and 8 | Streamlit dashboard plus local Playwright runner |
| 3 | 📥 Excel and CSV Upload | Upload | Screen 1 | Job links, company, role, JD, deadline |
| 4 | 🧲 Fuzzy Column Mapping | Upload | Screen 1 | RapidFuzz fixes column name variations |
| 5 | 🔗 URL Clean and Duplicate Removal | Upload | Screen 1 | Normalised links and duplicate job removal |
| 6 | 🌐 Portal Detection | Upload | Screen 1 | LinkedIn, Naukri, Greenhouse, Lever and more |
| 7 | ⏰ Deadline Urgency and Priority | Upload | Screen 1 | Urgency label and priority score |
| 8 | 🚫 Blacklist Companies | Upload | Screen 1 | Skip unwanted companies automatically |
| 9 | 👤 Profile Vault | Profile | Screen 2 | Name, email, phone, location, LinkedIn |
| 10 | ✅ Profile Completeness Gate | Profile | Sidebar and Screen 4 | Queue blocked when profile is incomplete |
| 11 | 📄 Resume Parsing | Profile | Screen 2 | pypdf and DOCX text extraction |
| 12 | 🔑 Skill Extraction | Profile | Screen 2 | Skills detected from resume text |
| 13 | 🧠 Answer Bank | Profile | Screen 2 | Notice, salary, why role, relocation answers |
| 14 | 🗂 Document Vault List | Profile | Screen 2 | Resume and document readiness list |
| 15 | 🛡 Eligibility and Sensitive Guard | Safety | Screen 2 | Blocks password, OTP, Aadhaar, bank type fields |
| 16 | 🎯 ATS Keyword Score | Match | Screen 3 | JD keyword match percentage |
| 17 | 🧩 Missing Skills List | Match | Screen 3 | Skills to add or learn before applying |
| 18 | ✉️ Cover Letter and Summary | Tailor | Screen 3 | Role and company tailored drafts |
| 19 | 📧 Recruiter Email and Why Company | Tailor | Screen 3 | Email draft and motivation answer |
| 20 | 💰 Salary Notice and File Naming | Tailor | Screen 3 | Clean salary, notice and resume file name |
| 21 | 📋 Queue Builder | Apply | Screen 4 | Selected jobs export to queue.json |
| 22 | 👀 Dry Run and Fill Plan | Apply | Screen 4 | Preview fields before real applying |
| 23 | 🎯 Direct ATS Apply Links | Apply | Screen 1 and 4 | Greenhouse, Lever, Ashby direct form links |
| 24 | 🤖 Headless Possible Portals | Headless | Screen 8 | Greenhouse, Lever, Ashby, Workable, SmartRecruiters |
| 25 | 🖥 Visible Only Portals | Headless | Screen 8 | LinkedIn, Naukri, Indeed, Workday and similar |
| 26 | 🔀 Hybrid Recommended Mode | Headless | Screen 4 and 8 | Headless first, visible fallback on gate |
| 27 | 🎭 Local Playwright Runner | Runner | Local PC | Opens Chromium and fills application forms |
| 28 | 🧱 Iframe and Shadow DOM Filling | Runner | runner.py | Finds fields inside complex page structures |
| 29 | 🏷 Label and Autocomplete Mapping | Runner | runner.py | Matches fields by label, name and autocomplete |
| 30 | 🔽 Dropdown Radio Checkbox Rules | Runner | runner.py | Custom dropdowns and answer rules |
| 31 | ➡️ Multi-Step Next and Popup Tabs | Runner | runner.py | Continue loop and new tab handling |
| 32 | 🔐 Captcha OTP Login Pause | Safety | runner.py | User solves gate, runner does not bypass |
| 33 | ✋ Manual Review Submit Gate | Safety | Screen 4 and runner | Screenshot and review before submit |
| 34 | 🏁 Success and Validation Detection | Runner | runner.py | Applied, validation error or needs manual |
| 35 | 🗃 Tracker and Kanban Board | Track | Screen 5 | Editable status and HTML Kanban |
| 36 | 📅 Follow-Up Notes Interview Stage | Track | Screen 5 | Follow-up plus 7 days and stage notes |
| 37 | 📊 Plotly Analytics | Insight | Screen 6 | Funnel, portal and daily-limit analytics |
| 38 | 📤 Results Import Export Audit | Export | Screen 4 and 7 | results.csv import, Excel export, audit log |
| 39 | 💾 Backup Restore Deploy ZIP | Export | Screen 7 | Full backup and GitHub deploy pack |
| 40 | ☁️ GitHub Streamlit Deploy and Safety | Final | GitHub | app.py deploy, local runner, manual gates |

---

## 🤖 Headless analysis

| Mode | Meaning | Best use |
|---|---|---|
| Headless | Browser runs without visible window | Direct ATS forms with no login |
| Visible | Browser window opens on your PC | Login, captcha, OTP and review |
| Hybrid | Headless first, visible fallback | Recommended for mixed job list |
| Manual | Job needs human checking | Validation error or unknown form |

### Portal mode table

| Portal type | Portals | Mode |
|---|---|---|
| Direct ATS | Greenhouse, Lever, Ashby, Workable, SmartRecruiters | Headless possible |
| Login job portals | LinkedIn, Naukri, Indeed, Foundit, Shine | Visible only |
| Enterprise ATS | Workday | Visible only |
| Startup portals | Wellfound, Instahyre | Visible only |

### Headless safety points

- Headless does **not** bypass captcha.
- Headless does **not** bypass OTP.
- Blocked jobs become **Needs Manual** or reopen visible in hybrid mode.
- Headless inside Streamlit Cloud is **not recommended**.
- Reason: no user session, shared IP, captcha cannot be solved there.
- Best setup: Streamlit Cloud dashboard plus local runner on your PC.

---

## 📊 Screen guide table

| Screen | Purpose | Main output |
|---|---|---|
| 1 Upload & Map | Upload Excel, map columns, clean jobs | Clean job table |
| 2 Profile Vault | Profile, resume, skills, answer bank | Ready candidate profile |
| 3 Match & Tailor | ATS score, missing skills, drafts | Tailored application content |
| 4 Queue & Apply | Queue, dry run, runner download, results import | queue.json and runner pack |
| 4B Apply in Browser | Open apply links from Streamlit | Manual browser apply helper |
| 5 Tracker | Status table and Kanban board | Application pipeline |
| 6 Analytics | Funnel, portal and daily limit charts | Plotly analytics |
| 7 Export & Audit | Excel export, audit log, backup, deploy ZIP | Reports and backup |
| 8 Headless Analysis | Portal mode analysis and health check | Headless or visible decision |

---

## ✅ Feature group summary

| Group | Features | Explanation |
|---|---|---|
| Upload and clean | F01 to F08 | Excel, mapping, URL clean, duplicates, portal, priority |
| Profile and resume | F09 to F16 | Profile vault, resume parse, skills, answer bank, safety |
| Match and tailor | F17 to F24 | ATS score, missing skills, cover letter, email drafts |
| Queue and runner | F25 to F38 | Queue, dry run, auto-fill, upload, captcha and OTP pause |
| Tracker and analytics | F39 to F46 | Kanban, follow-up, funnel, portal analytics, results import |
| Export and backup | F47 to F50 | Excel export, audit log, backup, deploy ZIP |
| v2 advanced runner | F51 to F60 | RapidFuzz, direct ATS, iframe, shadow DOM, hybrid mode |

---

## 📥 Excel format table

| Column | Required | Example |
|---|---|---|
| Company | Yes | ABC Fintech |
| Role | Yes | Accountant |
| Link | Yes | https://www.naukri.com/job-listings-demo |
| Location | Optional | Bengaluru |
| Salary | Optional | 6 LPA |
| Deadline | Optional | 2026-12-31 |
| JD | Recommended | Excel GST TDS accounting |
| Recruiter Email | Optional | recruiter@example.com |
| Priority | Optional | High |
| Status | Optional | Not Applied |
| Notes | Optional | Referral needed |

Column names can vary. RapidFuzz fuzzy mapping tries to match names like Job URL, Apply Link, Company Name and Job Title.

---

## 👤 Profile vault table

| Profile item | Why needed |
|---|---|
| Name | Application form identity |
| Email | Recruiter contact and login hint |
| Phone | OTP and recruiter call |
| Location | City and relocation answers |
| LinkedIn | Profile link field |
| Current role and company | Experience questions |
| Total experience | Eligibility questions |
| Notice period | Joining questions |
| Expected salary | CTC questions |
| Resume file | Upload field |
| Answer bank | Why role, why company, strengths |

Profile completeness gate stops queue creation when important profile items are missing.

---

## 🎭 Local runner workflow

| Step | Action | Output |
|---:|---|---|
| 1 | Open Screen 4 Queue & Apply | Selected jobs ready |
| 2 | Download queue.json | Job queue file |
| 3 | Keep runner.py and queue.json in same folder | Local runner setup |
| 4 | Install local requirements | Playwright ready |
| 5 | Install Chromium | Browser ready |
| 6 | Run python runner.py | Auto-fill starts |
| 7 | Solve login, captcha or OTP when paused | Runner continues |
| 8 | Review before submit if manual gate is on | Safe submission |
| 9 | Import results.csv in Screen 4 | Tracker updated |

### Local runner commands

```bash
pip install -r requirements_local.txt
playwright install chromium
python runner.py
```

Keep these files in the same local folder:

```text
runner.py
queue.json
requirements_local.txt
your_resume.pdf
```

---

## ☁️ GitHub + Streamlit Cloud deploy

| Step | Action |
|---:|---|
| 1 | Create GitHub repo |
| 2 | Upload `app.py` to repo root |
| 3 | Upload `requirements.txt` to repo root |
| 4 | Upload `README.md` to repo root |
| 5 | Optional: upload `sample_jobs.xlsx` |
| 6 | Open share.streamlit.io |
| 7 | Click Create app |
| 8 | Select repo and branch |
| 9 | Main file path: `app.py` |
| 10 | Deploy and open app |

Main file path in Streamlit Cloud:

```text
app.py
```

---

## 📁 Files table

| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard, 60 features, 9 screens |
| `runner.py` | Local Playwright auto-fill runner |
| `requirements.txt` | Streamlit Cloud packages |
| `requirements_local.txt` | Local runner packages including Playwright |
| `README.md` | Neat animated standard guide with 40 aspects |
| `sample_jobs.xlsx` | Sample job upload file |
| `queue.json` | Generated from Screen 4 for local runner |
| `results.csv` | Generated by runner and imported back |

---

## 📦 Requirements table

| Package | Where | Why needed |
|---|---|---|
| streamlit | Cloud and local | Web app UI |
| pandas | Cloud and local | Excel and table handling |
| openpyxl | Cloud and local | Excel read and write |
| pypdf | Cloud and local | Resume PDF parsing |
| python-docx | Cloud and local | Resume DOCX parsing |
| rapidfuzz | Cloud and local | Fuzzy column mapping |
| plotly | Cloud and local | Analytics charts |
| playwright | Local only | Browser auto-fill runner |

### requirements.txt

```text
streamlit>=1.40
pandas>=2.2
openpyxl>=3.1
pypdf>=4.2
python-docx>=1.1
rapidfuzz>=3.9
plotly>=5.22
```

### requirements_local.txt

```text
streamlit>=1.40
pandas>=2.2
openpyxl>=3.1
pypdf>=4.2
python-docx>=1.1
rapidfuzz>=3.9
plotly>=5.22
playwright>=1.45
```

---

## 🚦 Status meaning table

| Status | Meaning | Next action |
|---|---|---|
| Not Applied | Job loaded only | Add to queue |
| Queued | Ready in queue.json | Run runner |
| Applied | Submitted successfully | Follow up after 7 days |
| Needs Manual | Captcha, OTP, login or validation blocked | Open visible and finish |
| Skipped | Duplicate, blacklist or error | Check notes |
| Interview | Recruiter moved stage | Prepare interview |
| Rejected | Closed negative | Archive |
| Offer | Final positive stage | Verify offer letter |

---

## 🛠 Troubleshooting table

| Problem | Reason | Fix |
|---|---|---|
| Excel columns not mapped | Column names very different | Rename to Company, Role, Link, JD |
| Queue not created | Profile incomplete | Fill Profile Vault and resume |
| Runner opens but does not fill | Form labels unknown | Use dry run and fill-plan preview |
| Captcha appears | Portal protection | Solve manually in visible browser |
| OTP appears | Login verification | Enter OTP manually |
| Headless job blocked | Login or validation gate | Use hybrid visible fallback |
| Resume not uploaded | File path missing | Keep resume path correct in profile |
| Results not updated | results.csv not imported | Import in Screen 4 |
| Streamlit deploy error | Wrong main file | Set main file path to app.py |
| Playwright browser missing | Chromium not installed | Run playwright install chromium |

---

## 🚀 Quick start points

1. Deploy `app.py` and `requirements.txt` on Streamlit Cloud.
2. Open **1 Upload & Map** and upload Excel or load demo jobs.
3. Open **2 Profile Vault** and fill profile, resume and answer bank.
4. Open **3 Match & Tailor** and check ATS score for important jobs.
5. Open **8 Headless Analysis** and understand portal mode.
6. Open **4 Queue & Apply**, select jobs and download `queue.json`.
7. On your PC, keep `runner.py` and `queue.json` in same folder.
8. Run local runner commands.
9. Solve login, captcha and OTP only when runner pauses.
10. Review before submit when manual gate asks.
11. Import `results.csv` back into Screen 4.
12. Track follow-up in **5 Tracker** and analytics in **6 Analytics**.

---

## 🛡 Safety notes

- This app does not bypass captcha.
- This app does not bypass OTP.
- This app does not store passwords.
- Sensitive fields like Aadhaar, PAN, bank account, CVV and PIN are guarded.
- Use manual review before submit for important jobs.
- Apply only to genuine jobs and edit answers so every point is true.
- Respect portal rules and daily application limits.
- Headless mode is for direct ATS convenience, not for avoiding portal security.

---

## 📝 v2 upgrades summary

RapidFuzz fuzzy column mapping, pypdf resume parsing, Plotly analytics, direct ATS apply links, profile completeness gate, iframe and shadow-DOM filling, label and autocomplete mapping, custom dropdowns, radio and checkbox rules, multi-step Next loop, popup tab handling, success and validation detection, headless and hybrid modes, Screen 8 headless analysis and health-check self-tests.
