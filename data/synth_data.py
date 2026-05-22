"""
Synthetic knowledge base generator.

Generates 15 realistic Markdown documents for a fictional sustainability
consulting firm ("Verdant Edge Consulting") plus a metadata.json index,
all written to ./raw relative to this script.

Categories:
    - faq     : company FAQs
    - service : service descriptions
    - sop     : standard operating procedures
    - guide   : technical guides

No external dependencies - only the standard library (os, json).

Usage:
    python data/synth_data.py
"""

import json
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")


DOCUMENTS = [
    # -------------------------------------------------------------------------
    # Company FAQs
    # -------------------------------------------------------------------------
    {
        "filename": "company-overview.md",
        "title": "About Verdant Edge Consulting",
        "type": "faq",
        "tags": ["company", "about", "overview"],
        "date": "2024-03-12",
        "content": """# About Verdant Edge Consulting

Verdant Edge Consulting is a boutique sustainability advisory firm founded in 2017. We help mid-market and enterprise organizations across manufacturing, retail, financial services, and logistics translate climate ambition into measurable operational outcomes.

## Our mission

We exist to make rigorous, defensible sustainability practice accessible to organizations that do not have a large internal ESG team. Every engagement we deliver is designed to leave the client more self-sufficient than we found them.

## What we do

Our work spans four practice areas:

- **Measurement** - greenhouse gas (GHG) inventories aligned with the GHG Protocol, including Scope 1, 2, and 3.
- **Disclosure** - voluntary and regulatory reporting (CDP, GRI, CSRD/ESRS, SEC climate rules, TCFD).
- **Strategy** - science-based target setting, transition planning, and net-zero roadmaps.
- **Implementation** - supplier engagement, energy procurement, and product-level footprinting.

## Who we work with

Most of our clients are organizations between 500 and 50,000 employees that are either preparing for first-time mandatory disclosure or maturing an existing program. We also support private equity sponsors during diligence and value-creation planning.

## How we are different

- **Engineer-led teams.** Every senior consultant has a quantitative background; we do not subcontract calculation work.
- **Methodology transparency.** Clients receive the underlying models, not just slide decks.
- **Tool-agnostic.** We integrate with whichever platform the client already uses (Watershed, Persefoni, Sphera, Workiva, or spreadsheets) rather than forcing a switch.

## Locations

Verdant Edge has offices in Boston, Amsterdam, and Singapore, with practitioners credentialed to operate in 28 countries. Project staffing is matched to client time zone and regulatory jurisdiction.

For partnership or career inquiries, contact `hello@verdantedge.example`.
""",
    },
    {
        "filename": "pricing-engagement-faq.md",
        "title": "Pricing and Engagement Models FAQ",
        "type": "faq",
        "tags": ["pricing", "engagement", "contracts", "faq"],
        "date": "2025-09-04",
        "content": """# Pricing and Engagement Models FAQ

## How do you price engagements?

We use three engagement models depending on the work:

- **Fixed-fee projects** for well-scoped deliverables such as a baseline GHG inventory, a CDP submission, or a CSRD gap assessment. Fixed-fee proposals include a defined scope, deliverables, and schedule.
- **Retainers** for ongoing support such as quarterly reporting, supplier engagement programs, or fractional sustainability leadership. Retainers are sized in hours per month.
- **Time and materials** for exploratory or rapidly evolving work, billed in 15-minute increments against a not-to-exceed ceiling.

## What is a typical project size?

A first-time Scope 1 + 2 inventory for a mid-market client typically runs USD 35,000 to 75,000. A full Scope 3 screening adds USD 25,000 to 60,000 depending on category complexity. CSRD readiness assessments range from USD 40,000 to 120,000.

## Do you offer discounts for non-profits or B Corps?

Yes. Registered non-profits and Certified B Corporations receive a 15% discount on fixed-fee work. The discount cannot be combined with other promotions.

## How are change orders handled?

If the scope changes materially (new entities, new reporting standard, new data sources), we issue a written change order before continuing work. No change order is invoiced without client signature.

## What expenses are billable?

Travel, third-party data licenses (for example, ecoinvent or Exiobase), and external assurance fees are pass-through at cost. We do not mark up expenses.

## What are your payment terms?

Net 30 from invoice date. We invoice monthly for retainers and at milestone completion for fixed-fee work. Late balances over 60 days may pause delivery until cleared.

## Can we cancel an engagement early?

Yes. Either party may terminate with 30 days written notice. The client is responsible for work performed up to the termination date, and we deliver a structured handover at no additional cost.
""",
    },
    {
        "filename": "client-onboarding-faq.md",
        "title": "Client Onboarding FAQ",
        "type": "faq",
        "tags": ["onboarding", "clients", "faq"],
        "date": "2025-06-21",
        "content": """# Client Onboarding FAQ

## What happens after we sign the SOW?

Within five business days of signature, you will receive:

1. An onboarding email from your assigned Engagement Lead with introductions.
2. A secure client workspace (SharePoint or Google Drive, depending on your IT preference).
3. A pre-kickoff data request list tailored to the engagement scope.
4. A calendar invite for the kickoff workshop.

## Who will we work with day-to-day?

Every engagement has three named roles:

- **Engagement Lead** - senior consultant accountable for delivery and your primary point of contact.
- **Project Manager** - owns timeline, status reporting, and your data request tracker.
- **Subject Matter Specialists** - pulled in for specific topics (Scope 3 categories, energy procurement, assurance support, etc.).

You will meet all three during the kickoff workshop.

## What do we need to provide before kickoff?

For a typical carbon inventory engagement we ask for:

- Organizational chart and list of operational sites.
- Utility bills or meter data covering the reporting year.
- Fuel and refrigerant purchase records.
- Travel and expense system extracts.
- Procurement spend by category.

Do not worry if some of this is incomplete - the kickoff workshop will produce a tailored plan for filling gaps.

## How long does onboarding take?

Onboarding (signature to kickoff) usually takes two to three weeks. The largest variable is internal coordination on your side to assemble the data team.

## How do you handle our data?

All client data is stored in an access-controlled workspace with named permissions. We sign mutual NDAs by default and can accommodate stricter data residency or on-premise requirements on request. See the Data Privacy FAQ for full detail.

## Who do we contact if something feels off?

Every client has a direct line to a Verdant Edge Partner outside the delivery team. Their contact details are included in the onboarding email and re-stated at the kickoff workshop.
""",
    },
    {
        "filename": "data-privacy-faq.md",
        "title": "Data Privacy and Confidentiality FAQ",
        "type": "faq",
        "tags": ["privacy", "confidentiality", "data", "faq", "compliance"],
        "date": "2026-02-10",
        "content": """# Data Privacy and Confidentiality FAQ

## How is client data classified?

All information received from a client is treated as Confidential by default. Material non-public information (for example, unannounced acquisitions, pre-disclosure financial data, or pending regulatory matters) is additionally tagged as Restricted and limited to the named delivery team.

## Where is client data stored?

Client data is stored in tenant-isolated workspaces on Microsoft 365 (EU or US region, selected at onboarding) or on Google Workspace. We do not store client data on consultant laptops; local copies are working drafts only and are deleted at engagement close.

## Who has access?

Access is granted on a least-privilege basis. Only members of the named delivery team have access to the client workspace. Access reviews are performed monthly by the Engagement Lead and quarterly by the Information Security Officer.

## Do you use client data to train AI models?

No. We do not use client data to train, fine-tune, or evaluate any machine learning model, internal or external. When we use generative AI tools internally (for drafting or summarization), we use enterprise tiers with no-training contractual commitments and we redact client identifiers before use.

## How long do you retain data after a project ends?

By default we retain engagement records for seven years to satisfy professional standards and assurance traceability. Clients may request earlier deletion in writing, subject to overriding legal or audit retention requirements.

## What happens in the event of a data incident?

Verdant Edge follows a documented incident response plan with a 24-hour notification commitment to affected clients. Notifications include scope of data involved, root cause analysis, and remediation steps.

## Do you sign NDAs?

Yes. Our master services agreement includes mutual confidentiality. We also sign client-supplied NDAs and can accommodate sector-specific requirements (HIPAA, FINRA, ITAR) where applicable.

## Are you certified?

We maintain ISO/IEC 27001 certification and complete an annual SOC 2 Type II audit. Reports are available under NDA on request.
""",
    },
    # -------------------------------------------------------------------------
    # Services
    # -------------------------------------------------------------------------
    {
        "filename": "service-ghg-inventory.md",
        "title": "Service: GHG Emissions Inventory",
        "type": "service",
        "tags": ["ghg", "emissions", "scope-1", "scope-2", "scope-3", "service"],
        "date": "2025-01-15",
        "content": """# Service: GHG Emissions Inventory

## Overview

A GHG emissions inventory is the foundation of any credible climate program. Verdant Edge delivers inventories aligned with the GHG Protocol Corporate Standard and Scope 2 Guidance, suitable for voluntary disclosure (CDP, GRI), regulatory reporting (CSRD, SEC), and third-party assurance.

## Scope of work

A standard inventory covers:

- **Scope 1** - direct emissions from owned or controlled sources (stationary combustion, mobile combustion, refrigerants, process emissions).
- **Scope 2** - indirect emissions from purchased electricity, steam, heat, and cooling, calculated under both location-based and market-based methods.
- **Scope 3** - up to all 15 categories, scoped based on materiality screening.

## Methodology

We follow a five-step process:

1. **Organizational boundary setting** using either operational or financial control consolidation.
2. **Activity data collection** via a structured data request, supplier surveys, and ERP extracts.
3. **Emission factor selection** from authoritative sources (EPA, DEFRA, IEA, ecoinvent) with documented rationale.
4. **Calculation** in a transparent, auditable workbook or in the client's existing platform.
5. **Quality review** by an independent senior reviewer before delivery.

## Deliverables

- Inventory workbook with full calculation lineage.
- Methodology memo documenting boundaries, data sources, factors, and assumptions.
- Executive summary deck with year-over-year trends and hotspots.
- Disclosure-ready outputs formatted for CDP, GRI, or CSRD.
- Assurance support package if external verification is planned.

## Timeline

A first-time Scope 1 + 2 inventory typically takes 8 to 12 weeks. A full Scope 3 inventory adds 6 to 16 weeks depending on category count and data maturity.

## What we need from you

Utility data, fuel and refrigerant records, fleet logs, business travel extracts, employee commute survey (optional), and procurement spend by category. We provide templates for each.

## Common follow-on work

Most clients move from inventory to target setting (SBTi) and supplier engagement within 6 to 12 months of their first baseline.
""",
    },
    {
        "filename": "service-esg-reporting.md",
        "title": "Service: ESG Reporting and Disclosure",
        "type": "service",
        "tags": ["esg", "reporting", "csrd", "gri", "cdp", "service"],
        "date": "2025-11-08",
        "content": """# Service: ESG Reporting and Disclosure

## Overview

Verdant Edge supports clients across the full disclosure lifecycle: framework selection, gap assessment, data assembly, narrative drafting, and assurance readiness. We work across voluntary frameworks and mandatory regulations in the EU, UK, US, and APAC.

## Frameworks we support

- **CSRD / ESRS** - double materiality assessment, gap analysis, and full report drafting.
- **GRI Standards** - universal and topic-specific disclosures.
- **CDP** - climate change, water security, and forests questionnaires.
- **TCFD / ISSB (IFRS S1 and S2)** - governance, strategy, risk, metrics and targets.
- **SEC Climate Disclosure Rule** - readiness assessment and Scope 1 + 2 disclosure support.
- **Sector frameworks** - SASB, SBTi FLAG, PCAF for financial institutions.

## Typical engagements

- **Gap assessment** - benchmark current disclosure against a target framework and produce a remediation roadmap. 4 to 6 weeks.
- **Double materiality assessment** - stakeholder interviews, impact and financial scoring, and ESRS topic prioritization. 8 to 12 weeks.
- **Annual reporting cycle support** - end-to-end drafting and project management for a single reporting year. 4 to 6 months.

## Methodology

We start by mapping reporting obligations to your operational footprint, then build a single source-of-truth data model that feeds multiple frameworks. This avoids the common failure mode of running parallel, inconsistent reporting workstreams.

## Deliverables

- Reporting roadmap and disclosure calendar.
- Data point inventory with owners, frequency, and source systems.
- Drafted disclosures in the required format (XBRL tagging available for CSRD).
- Internal controls documentation to support reasonable or limited assurance.

## Assurance readiness

We do not provide assurance ourselves (independence rules). We do prepare clients to pass limited and reasonable assurance engagements by Big Four and specialist verifiers, including documentation, walkthrough rehearsals, and PBC list preparation.

## Common pitfalls we help avoid

Inconsistent boundaries between frameworks, missing source documentation, unjustified emission factor choices, and narrative claims that cannot be substantiated by underlying data.
""",
    },
    {
        "filename": "service-net-zero-strategy.md",
        "title": "Service: Net-Zero Strategy and Roadmapping",
        "type": "service",
        "tags": ["net-zero", "strategy", "sbti", "decarbonization", "service"],
        "date": "2025-04-22",
        "content": """# Service: Net-Zero Strategy and Roadmapping

## Overview

Setting a target is the easy part. Verdant Edge helps clients build a defensible, costed pathway from today's baseline to a science-aligned net-zero position, with annual milestones and clear ownership.

## When this service is right for you

You have a published or pending climate commitment (SBTi near-term, net-zero, or a board-level pledge) and need a concrete plan to deliver it. You may also be facing investor or customer pressure to show transition credibility.

## What we deliver

1. **Baseline and projection** - establish current emissions and a business-as-usual trajectory under reasonable growth assumptions.
2. **Abatement opportunity assessment** - catalog technology, operational, and procurement levers by scope and business unit.
3. **Marginal abatement cost curve (MACC)** - rank levers by cost per tonne of CO2e abated and total volume available.
4. **Pathway modeling** - build one or more scenarios that meet near-term and long-term targets, including required capital, OPEX impact, and dependency on residual offsets.
5. **Implementation roadmap** - milestones, owners, governance cadence, and KPIs.

## SBTi alignment

For clients committing through the Science Based Targets initiative, we structure the pathway to satisfy near-term (5-10 year), long-term, and FLAG (where applicable) criteria. We support the validation submission and respond to SBTi reviewer questions.

## Governance design

A net-zero plan only works if it is owned. We help establish:

- A Climate Steering Committee with named executives.
- Capital allocation gates that include a shadow carbon price.
- An internal reporting cadence tied to existing financial close.

## Timeline

A first-pass strategy typically takes 12 to 20 weeks. Ongoing implementation support is usually delivered on a retainer.

## Pricing

Fixed-fee for the initial strategy. Retainer-based for ongoing roadmap stewardship, target revalidation, and progress reporting.
""",
    },
    {
        "filename": "service-supply-chain-decarb.md",
        "title": "Service: Supply Chain Decarbonization",
        "type": "service",
        "tags": ["supply-chain", "scope-3", "decarbonization", "procurement", "service"],
        "date": "2025-08-30",
        "content": """# Service: Supply Chain Decarbonization

## Overview

For most clients, Scope 3 is the largest and least understood share of their footprint. Purchased goods and services (Category 1), capital goods (Category 2), and use of sold products (Category 11) typically dominate. Verdant Edge helps clients move from spend-based estimates to supplier-specific data and from measurement to actual reductions.

## Three-phase approach

### Phase 1: Measure

We replace generic, spend-based emission factors with supplier-specific or product-specific data where it matters. Priority suppliers are selected using a 2x2 of emissions intensity and strategic importance.

### Phase 2: Engage

We design a supplier engagement program with three tracks:

- **Disclosure track** - request standardized GHG data from priority suppliers via CDP Supply Chain, the WBCSD PACT methodology, or a custom template.
- **Capability track** - provide training, templates, and office hours to suppliers that need help measuring their own footprint.
- **Action track** - co-develop reduction projects with the largest suppliers (energy efficiency, electrification, material substitution).

### Phase 3: Procure differently

We support buyers in embedding climate criteria into RFPs, contracts, and supplier scorecards. This includes drafting carbon clauses, designing weighted scoring, and training category managers.

## Deliverables

- Supplier segmentation and engagement plan.
- Templates for data request, supplier capability assessment, and reduction project proposals.
- Carbon clause library for procurement contracts.
- Quarterly supplier dashboard with disclosure rates and emissions intensity trends.

## Sector experience

We have led supply chain programs in apparel, food and beverage, construction materials, electronics, and pharmaceuticals. Sector-specific factors and benchmarks are part of every engagement.

## Typical results

Clients typically reach 60-80% Scope 3 coverage by supplier-specific data within 24 months of program launch, and 8-15% absolute reductions in priority categories within 36 months.
""",
    },
    # -------------------------------------------------------------------------
    # Standard Operating Procedures
    # -------------------------------------------------------------------------
    {
        "filename": "sop-client-data-collection.md",
        "title": "SOP: Client Data Collection for Carbon Inventories",
        "type": "sop",
        "tags": ["sop", "data-collection", "process", "carbon"],
        "date": "2024-10-05",
        "content": """# SOP: Client Data Collection for Carbon Inventories

## Purpose

This SOP standardizes how Verdant Edge requests, receives, validates, and stores client activity data for GHG inventory engagements. It applies to all carbon inventory and footprinting projects.

## Roles

- **Project Manager (PM)** - owns the data request tracker.
- **Analyst** - performs initial validation.
- **Senior Reviewer** - signs off on completeness before calculation begins.
- **Client Data Lead** - single named contact on the client side.

## Procedure

### 1. Issue the data request

- Use the current data request template from `/templates/data-request/`.
- Tailor the template to the engagement scope by removing categories outside boundary.
- Issue the request within five business days of kickoff. Include due dates, file formats, and the upload location.

### 2. Track responses

- Log every submission in the data request tracker with timestamp, source system, and submitter name.
- Mark items as Received, In Review, Validated, or Blocked. Never delete a row; status changes only.

### 3. Validate on intake

For each dataset received, the Analyst confirms:

- File integrity (no corruption, expected row count).
- Period coverage (matches the inventory reporting year).
- Units are stated and consistent.
- Identifiers (site code, supplier ID) match the master site list.

Validation findings are recorded in the dataset metadata sheet.

### 4. Escalate gaps

If a data gap cannot be closed within two weeks of identification, escalate to the Engagement Lead with three options: (a) request from an alternative source, (b) apply a documented estimation method, or (c) descope. Estimation choices require client sign-off in writing.

### 5. Lock the dataset

Once the Senior Reviewer confirms completeness, the dataset is moved to the `locked` folder and version-stamped. Any subsequent change requires a documented change control entry.

## Records

The data request tracker, validation log, and change control log are retained for the engagement records retention period (seven years).
""",
    },
    {
        "filename": "sop-internal-qa-review.md",
        "title": "SOP: Internal QA Review of ESG Deliverables",
        "type": "sop",
        "tags": ["sop", "qa", "review", "esg", "quality"],
        "date": "2025-05-14",
        "content": """# SOP: Internal QA Review of ESG Deliverables

## Purpose

To ensure every deliverable leaving Verdant Edge meets our quality bar before reaching the client. This SOP applies to all written deliverables: inventory workbooks, methodology memos, disclosure drafts, strategy documents, and presentation decks.

## Review levels

There are three review levels. The Engagement Lead selects the appropriate level based on deliverable risk:

- **Level 1 - Peer review.** Any analyst-produced calculation or draft.
- **Level 2 - Senior review.** All client-facing deliverables.
- **Level 3 - Partner review.** Final disclosure drafts, assurance-bound calculations, and any deliverable for a regulated filing (CSRD, SEC, etc.).

## Review checklist

Every reviewer at every level checks the following before sign-off:

1. **Boundary statement** matches the engagement charter.
2. **Calculation lineage** - every number can be traced to a source file in the locked folder.
3. **Emission factors** - every factor has a citation including source, version, and unit.
4. **Units and significant figures** - consistent throughout, with appropriate precision for the input quality.
5. **Narrative claims** - every quantitative claim in prose is supported by a workbook reference.
6. **Confidentiality markings** - documents are watermarked Confidential where required.
7. **Spelling and formatting** - run the standard template formatter and spellcheck.

## Documenting the review

The reviewer records findings in the deliverable review log with one of three dispositions: Approved, Approved with comments, or Returned. Returned deliverables cannot be reissued without addressing every comment.

## Timing

- Level 1 - 24 hours from request.
- Level 2 - 48 hours from request.
- Level 3 - 72 hours from request; schedule with the Partner in advance for tight deadlines.

## Escalation

If reviewer and author disagree on a methodology choice, the matter is escalated to the Methodology Council, which meets weekly and rules in writing.
""",
    },
    {
        "filename": "sop-project-kickoff.md",
        "title": "SOP: Project Kickoff and Charter",
        "type": "sop",
        "tags": ["sop", "project-management", "kickoff", "charter"],
        "date": "2024-07-18",
        "content": """# SOP: Project Kickoff and Charter

## Purpose

To make sure every Verdant Edge engagement starts with a shared understanding of scope, roles, timeline, and risks. This SOP applies to every new engagement, regardless of size.

## When to run kickoff

Kickoff is scheduled within 15 business days of SOW signature. It cannot be skipped, even for repeat clients or short engagements; a 90-minute compressed version exists for engagements under USD 25,000.

## Inputs

Before kickoff, the Engagement Lead prepares:

- Engagement charter draft (template `/templates/charter.docx`).
- Preliminary risk register with at least five entries.
- Data request list tailored to scope.
- Proposed governance cadence (status meeting frequency, steering committee composition).

These are circulated to the client at least three business days before the kickoff workshop.

## Kickoff workshop agenda

The workshop runs 2 to 3 hours and follows this agenda:

1. Introductions and team structure (15 min).
2. Walkthrough of charter: scope, deliverables, out-of-scope items (45 min).
3. Timeline and milestones (20 min).
4. Data collection plan and named data owners (30 min).
5. Risk register review and additions (20 min).
6. Communication plan and tool stack (15 min).
7. Decisions log and action items (15 min).

## Outputs

Within three business days of the workshop, the Project Manager issues:

- Final signed charter (electronic signature acceptable).
- Updated risk register with any new entries.
- Action item tracker with owners and due dates.
- Confirmed meeting series in both calendars.

## Sign-off

The charter is countersigned by the Engagement Lead and the client's Project Sponsor. No billable delivery work proceeds before sign-off; preparation work is permitted.
""",
    },
    {
        "filename": "sop-emission-factor-management.md",
        "title": "SOP: Emission Factor Selection and Versioning",
        "type": "sop",
        "tags": ["sop", "emission-factors", "carbon", "methodology"],
        "date": "2026-01-09",
        "content": """# SOP: Emission Factor Selection and Versioning

## Purpose

To ensure that every emission factor used in a Verdant Edge calculation is appropriate, current, documented, and reproducible. This SOP applies to all carbon accounting work products.

## Authoritative sources

The default hierarchy of sources, in order of preference:

1. **Country- and grid-specific** - national inventory factors (EPA eGRID, DEFRA, ADEME, IEA national factors).
2. **Supplier-specific** - primary data from a supplier, verified or under verification.
3. **Process LCA databases** - ecoinvent (current version), GaBi, Exiobase for spend-based fallbacks.
4. **Industry averages** - sector-specific studies from peer-reviewed or governmental sources.

Off-list sources require Methodology Council approval before use.

## Selection rules

- Match the geography of the activity (consumption location for electricity, production location for goods).
- Match the reporting year. If a current-year factor is unavailable, use the most recent prior-year factor and document the lag in the methodology memo.
- Prefer Well-to-Wheel over Tank-to-Wheel for fuels unless the framework requires otherwise.
- Always record the global warming potential (GWP) set used. We default to IPCC AR6 100-year unless the framework specifies AR5.

## Versioning

Each project workbook contains an Emission Factors sheet with columns for: factor value, unit, source, source version, source URL or DOI, GWP set, date retrieved, and retriever initials. No factor may be hard-coded into a formula.

## Annual refresh

The Methodology Council reviews the firm-wide default factor library every January and June. Updates are released as a versioned factor pack. Active projects continue to use the factor pack version locked at their baseline year.

## Disputes and changes

Any mid-project factor change requires a change control entry citing the source, rationale, and quantitative impact on results.
""",
    },
    # -------------------------------------------------------------------------
    # Technical guides
    # -------------------------------------------------------------------------
    {
        "filename": "guide-scope3-categories.md",
        "title": "Technical Guide: GHG Protocol Scope 3 Categories Explained",
        "type": "guide",
        "tags": ["scope-3", "ghg-protocol", "technical", "guide", "categories"],
        "date": "2025-03-25",
        "content": """# Technical Guide: GHG Protocol Scope 3 Categories Explained

## Overview

Scope 3 covers indirect emissions in a company's value chain that are not from purchased energy. The GHG Protocol defines 15 categories: 8 upstream and 7 downstream. Most companies are only material in 4 to 7 of them. This guide summarizes each category and the typical calculation approach.

## Upstream categories

1. **Purchased goods and services** - cradle-to-gate emissions of bought inputs. Often the largest category. Methods: supplier-specific (best), average product LCA, spend-based (default fallback).
2. **Capital goods** - same as Category 1 but for fixed assets. Treated separately because of timing differences.
3. **Fuel- and energy-related activities** - upstream emissions of fuels and electricity not already in Scope 1 or 2 (extraction, refining, T&D losses).
4. **Upstream transportation and distribution** - third-party transport of inputs and finished goods, when paid for by the reporting company.
5. **Waste generated in operations** - end-of-life treatment of operational waste.
6. **Business travel** - air, rail, hotel, and rental car.
7. **Employee commuting** - including teleworking emissions if material.
8. **Upstream leased assets** - assets the company leases as lessee, when not consolidated in Scope 1 or 2.

## Downstream categories

9. **Downstream transportation and distribution** - paid for by another party.
10. **Processing of sold products** - emissions from further processing by customers.
11. **Use of sold products** - in-use emissions of products sold. Often the largest category for energy-using product manufacturers (vehicles, appliances, fuels).
12. **End-of-life treatment of sold products**.
13. **Downstream leased assets** - lessor view.
14. **Franchises** - franchisee operations under the brand.
15. **Investments** - the focus of PCAF methodology for financial institutions.

## Materiality screening

A pragmatic first-pass uses spend-based estimates across all 15 categories, then prioritizes the categories that cumulatively cover 95% of total Scope 3. Companies should re-screen materiality every three years or after a major business change.
""",
    },
    {
        "filename": "guide-sbti-submission.md",
        "title": "Technical Guide: SBTi Target Submission Process",
        "type": "guide",
        "tags": ["sbti", "targets", "technical", "guide", "submission"],
        "date": "2026-03-02",
        "content": """# Technical Guide: SBTi Target Submission Process

## Overview

The Science Based Targets initiative (SBTi) validates corporate climate targets against criteria aligned with 1.5C pathways. This guide outlines the end-to-end submission process for near-term and net-zero targets under the Corporate Net-Zero Standard.

## Step 1: Commit (optional but common)

Companies submit a commitment letter signaling intent to set a target within 24 months. The commitment is published on the SBTi website. Commitment is not required to validate, but it secures the company's place in the queue.

## Step 2: Develop the target

Choose target type and ambition:

- **Near-term targets** must cover at least 95% of Scope 1 + 2 and, if Scope 3 is at least 40% of total, at least 67% of Scope 3.
- **Net-zero targets** require deep decarbonization (typically 90% reduction) by 2050 at the latest, with permanent removal of residual emissions.
- **FLAG targets** are required for companies in Forest, Land and Agriculture-intensive sectors.

Targets must use one of the accepted methods: absolute contraction (default), sector-specific pathway (SDA), or the SBTi sector tool where available.

## Step 3: Prepare submission package

The package includes:

- Completed target submission form (current Excel template).
- Baseline inventory documentation, third-party verified where required.
- Boundary justification (legal entities included/excluded).
- Scope 3 screening and category materiality analysis.
- Net-zero pathway model if submitting a net-zero target.

## Step 4: Submit and pay

Submissions are made through the SBTi portal. Validation fees scale with company size and target type and are paid before review begins.

## Step 5: Review and iteration

Initial review takes approximately 30 business days. Reviewers issue a Findings Report. Companies typically have one round of revisions; substantive changes may require a re-submission.

## Step 6: Publication

Validated targets are published on the SBTi target dashboard within 30 days. Companies must report progress annually thereafter and revalidate at least every five years.

## Common rejection reasons

Boundary inconsistencies, insufficient Scope 3 coverage, baseline outside the allowed window, and ambition below the minimum threshold for the chosen pathway.
""",
    },
    {
        "filename": "guide-csrd-esrs.md",
        "title": "Technical Guide: CSRD and ESRS Reporting Requirements",
        "type": "guide",
        "tags": ["csrd", "esrs", "eu", "technical", "guide", "regulation"],
        "date": "2026-04-15",
        "content": """# Technical Guide: CSRD and ESRS Reporting Requirements

## Overview

The Corporate Sustainability Reporting Directive (CSRD) requires in-scope companies to publish detailed sustainability information in their management report, using the European Sustainability Reporting Standards (ESRS), with limited assurance from year one and reasonable assurance later.

## Who is in scope

CSRD applies in waves:

- **Wave 1** - companies already subject to NFRD (large EU public-interest entities with more than 500 employees).
- **Wave 2** - other large EU undertakings meeting two of: more than 250 employees, more than EUR 50m turnover, more than EUR 25m balance sheet.
- **Wave 3** - listed SMEs (with opt-out option).
- **Wave 4** - non-EU parent companies with significant EU turnover and an EU subsidiary or branch.

Exact first-reporting years depend on the most recent EU schedule; check the current Omnibus revisions before scoping.

## Double materiality

ESRS requires double materiality assessment: a topic is material if it has either (a) material impact on people or environment (impact materiality), or (b) material financial effect on the company (financial materiality). Both must be assessed; either threshold triggers disclosure.

## Standard structure

ESRS is organized as:

- **Cross-cutting**: ESRS 1 (general principles), ESRS 2 (general disclosures, always mandatory).
- **Topical Environment**: E1 Climate, E2 Pollution, E3 Water and marine, E4 Biodiversity, E5 Resource use and circular economy.
- **Topical Social**: S1 Own workforce, S2 Workers in the value chain, S3 Affected communities, S4 Consumers.
- **Topical Governance**: G1 Business conduct.

Only ESRS 2 is universally mandatory; topical standards apply where material.

## Key data points

Each ESRS standard contains datapoints flagged as mandatory or conditional. ESRS E1 alone has more than 200 datapoints covering transition plan, targets, energy mix, Scope 1-3 emissions, and internal carbon pricing.

## Tagging and format

The report must be machine-readable in XHTML with iXBRL tags applied to ESRS datapoints. Tagging is performed against the ESRS taxonomy published by EFRAG.

## Assurance

Year-one assurance is limited, performed by an auditor or accredited Independent Assurance Services Provider. The European Commission may transition to reasonable assurance once feasibility is established.
""",
    },
]


def _word_count(text: str) -> int:
    """Return a rough word count for a string (whitespace-split)."""
    return len(text.split())


def main() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    metadata = []
    for doc in DOCUMENTS:
        out_path = os.path.join(OUTPUT_DIR, doc["filename"])
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(doc["content"])

        metadata.append(
            {
                "filename": doc["filename"],
                "title": doc["title"],
                "type": doc["type"],
                "tags": doc["tags"],
                "date": doc["date"],
                "word_count": _word_count(doc["content"]),
            }
        )

    metadata_path = os.path.join(OUTPUT_DIR, "metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Generated {len(DOCUMENTS)} documents in {OUTPUT_DIR}")
    print(f"Metadata index written to {metadata_path}")
    print()
    print("Word counts per document:")
    for entry in metadata:
        print(f"  {entry['filename']:<38} {entry['word_count']:>4} words  [{entry['type']}]")


if __name__ == "__main__":
    main()
