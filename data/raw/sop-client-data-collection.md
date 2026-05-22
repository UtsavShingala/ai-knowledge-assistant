# SOP: Client Data Collection for Carbon Inventories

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
