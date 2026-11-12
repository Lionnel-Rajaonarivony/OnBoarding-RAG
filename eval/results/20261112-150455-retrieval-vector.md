# Evaluation report 20261112-150455-retrieval-vector

```
raw      retrieval: hit@6 = 90%  MRR = 0.82  (n=29)
planned  retrieval: hit@6 = 93%  MRR = 0.84  (n=29)

score gate (MIN_SCORE=0.71): in-scope wrongly gated 0/29, out-of-scope gated 5/5

by category (planned hit / raw hit):
  beginner             6/6  6/6
  brochure             3/3  3/3
  how-to               7/7  7/7
  configuration        4/4  4/4
  mobile-portal        2/2  2/2
  follow-up            1/1  1/1
  versions-compliance  2/3  1/3
  identifier           2/3  2/3
```

## beg-01 [beginner] rank 1

**Q:** What is CCLAS EL?

Queries: `What is CCLAS EL?` / `CCLAS EL definition` / `CCLAS EL overview` / `CCLAS EL features`

Gate score: 0.792

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.792 | vector | yes | What is CCLAS EL |
| 2 | 0.768 | vector | yes | What is CCLAS EL |
| 3 | 0.751 | vector |  | What's New in CCLAS EL 2? |
| 4 | 0.737 | vector |  | What's New in CCLAS EL 3? |
| 5 | 0.766 | vector |  | Overview (CCLAS EL Mobile User Guide) |
| 6 | 0.753 | vector |  | Overview (CCLAS EL Client Web Portal User Guide) |

## beg-02 [beginner] rank 5

**Q:** Who are the typical users of CCLAS?

Queries: `Who are the typical users of CCLAS?` / `CCLAS typical users` / `CCLAS user demographics` / `CCLAS user profiles`

Gate score: 0.72

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.72 | vector |  | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 2 | 0.704 | vector |  | CCLAS Brochure, page 13 |
| 3 | 0.705 | vector |  | Logging In To a Laboratory (Operations > General Operations) |
| 4 | 0.668 | vector |  | Registering for CCLAS EL Mobile (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.698 | vector | yes | CCLAS Brochure, page 1 |
| 6 | 0.694 | vector |  | CCLAS EL 3.0.3 (What\u0027s New in CCLAS EL 3?) |

## beg-03 [beginner] rank 1

**Q:** Where can I get help or support for CCLAS EL?

Queries: `Where can I get help or support for CCLAS EL?` / `CCLAS EL support` / `CCLAS EL help resources` / `CCLAS EL training and videos`

Gate score: 0.802

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.802 | vector | yes | Getting Help for CCLAS EL |
| 2 | 0.753 | vector |  | What is CCLAS EL |
| 3 | 0.724 | vector |  | Back to Basics (Knowledge Base > Knowledge Base—Videos) |
| 4 | 0.79 | vector | yes | Getting Help for CCLAS EL |
| 5 | 0.783 | vector |  | Overview (CCLAS EL Mobile User Guide) |
| 6 | 0.726 | vector |  | CCLAS EL 2.50 Application Server and Database Upgrade Guide (CCLAS EL Installation Guides) |

## beg-04 [beginner] rank 1

**Q:** I'm new to CCLAS. Are there training videos I can watch?

Queries: `I'm new to CCLAS. Are there training videos I can watch?` / `What is CCLAS` / `CCLAS training videos` / `CCLAS help and support`

Gate score: 0.735

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.735 | vector | yes | Back to Basics (Knowledge Base > Knowledge Base—Videos) |
| 2 | 0.762 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 3 | 0.744 | vector |  | Getting Help for CCLAS EL |
| 4 | 0.728 | vector | yes | Metallurgical Registration (Knowledge Base > Knowledge Base—Videos > Velox Training) |
| 5 | 0.743 | vector |  | What is CCLAS EL |
| 6 | 0.742 | vector |  | Getting Help for CCLAS EL |

## beg-05 [beginner] rank 1

**Q:** Is there a tutorial that walks through setting up a job all the way to registering it?

Queries: `Is there a tutorial that walks through setting up a job all the way to registering it?` / `CCLAS job setup tutorial` / `CCLAS job registration process` / `CCLAS training and videos`

Gate score: 0.788

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.788 | vector | yes | End to end example of job configuration to registration (Knowledge Base > Knowledge Base—Tutorials) |
| 2 | 0.763 | vector |  | Create a job from scratch (Operations > Registration > Maintaining Jobs) |
| 3 | 0.806 | vector |  | Registering Jobs via the Client Web Portal (CCLAS EL Client Web Portal User Guide) |
| 4 | 0.726 | vector |  | Back to Basics (Knowledge Base > Knowledge Base—Videos) |
| 5 | 0.786 | vector |  | Configuring the Job Application (Configuration > Application Configuration) |
| 6 | 0.756 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |

## beg-06 [beginner] rank 2

**Q:** What are the main benefits of CCLAS for a laboratory?

Queries: `What are the main benefits of CCLAS for a laboratory?` / `CCLAS laboratory benefits` / `CCLAS main advantages` / `CCLAS features for laboratories`

Gate score: 0.809

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.809 | vector |  | CCLAS Brochure, page 12 |
| 2 | 0.712 | vector | yes | CCLAS Brochure, page 2 |
| 3 | 0.819 | vector |  | CCLAS Brochure, page 4 |
| 4 | 0.768 | vector |  | What is CCLAS EL |
| 5 | 0.787 | vector |  | Giving Time Back to Your Scientists – How CCLAS Automates Laboratory Workflows (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 6 | 0.705 | vector |  | CCLAS Brochure, page 13 |

## bro-01 [brochure] rank 1

**Q:** How did Iluka Resources benefit from CCLAS?

Queries: `How did Iluka Resources benefit from CCLAS?` / `CCLAS benefits Iluka Resources` / `Iluka Resources case study CCLAS` / `CCLAS customer success story Iluka Resources`

Gate score: 0.839

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.839 | vector | yes | CCLAS Brochure, page 6 |
| 2 | 0.776 | vector | yes | CCLAS Brochure, page 9 |
| 3 | 0.716 | vector |  | CCLAS Brochure, page 7 |
| 4 | 0.763 | vector |  | CCLAS Brochure, page 8 |
| 5 | 0.676 | vector |  | Turning Data Into Dollars (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 6 | 0.627 | vector |  | CCLAS Brochure, page 2 |

## bro-02 [brochure] rank 1

**Q:** What problems did Iluka have before adopting CCLAS?

Queries: `What problems did Iluka have before adopting CCLAS?` / `Iluka adoption challenges` / `CCLAS benefits` / `Iluka case study`

Gate score: 0.79

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.79 | vector | yes | CCLAS Brochure, page 7 |
| 2 | 0.708 | vector |  | CCLAS Brochure, page 12 |
| 3 | 0.707 | vector |  | CCLAS Brochure, page 6 |
| 4 | 0.726 | vector |  | CCLAS Brochure, page 9 |
| 5 | 0.641 | vector |  | CCLAS Brochure, page 8 |
| 6 | 0.7 | vector |  | CCLAS Brochure, page 13 |

## bro-03 [brochure] rank 1

**Q:** What results did Rio Tinto get from CCLAS?

Queries: `What results did Rio Tinto get from CCLAS?` / `CCLAS results` / `Rio Tinto CCLAS` / `CCLAS use case`

Gate score: 0.823

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.823 | vector | yes | CCLAS Brochure, page 14 |
| 2 | 0.748 | vector |  | CCLAS Brochure, page 9 |
| 3 | 0.775 | vector |  | CCLAS Brochure, page 10 |
| 4 | 0.745 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 5 | 0.811 | vector | yes | CCLAS Brochure, page 13 |
| 6 | 0.711 | vector |  | CCLAS Brochure, page 12 |

## ops-01 [how-to] rank 1

**Q:** How can I change my password in CCLAS EL?

Queries: `How can I change my password in CCLAS EL?` / `change password in CCLAS EL` / `CCLAS EL password management` / `CCLAS EL user account settings`

Gate score: 0.854

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.854 | vector | yes | Changing Your Password (Operations > General Operations) |
| 2 | 0.778 | vector |  | Password requirements (Operations > General Operations > Changing Your Password) |
| 3 | 0.775 | vector |  | Program Settings - CCLAS (Appendices > Appendix—Program Settings) |
| 4 | 0.816 | vector |  | Logging In (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.759 | vector |  | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 6 | 0.794 | vector | yes | CCLAS EL New Password Form (Screens—CCLAS 3 > CCLAS Log In) |

## ops-02 [how-to] rank 1

**Q:** What rules must a new password follow?

Queries: `What rules must a new password follow?` / `CCLAS password policy` / `password requirements CCLAS` / `CCLAS password rules`

Gate score: 0.781

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.781 | vector | yes | Password requirements (Operations > General Operations > Changing Your Password) |
| 2 | 0.767 | vector | yes | Password requirements (Operations > General Operations > Changing Your Password) |
| 3 | 0.747 | vector |  | Changing Your Password (Operations > General Operations) |
| 4 | 0.746 | vector |  | Changing Your Password (Operations > General Operations) |
| 5 | 0.735 | vector |  | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 6 | 0.748 | vector |  | CCLAS EL 3.0.4 (What\u0027s New in CCLAS EL 3?) |

## ops-03 [how-to] rank 1

**Q:** How do I register samples by sample type?

Queries: `How do I register samples by sample type?` / `registering samples by sample type in CCLAS` / `sample registration process in CCLAS` / `CCLAS sample type classification`

Gate score: 0.837

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.837 | vector | yes | Register samples by type (Operations > Registration > Registering Samples by Type) |
| 2 | 0.848 | vector | yes | Registering Samples by Type (Operations > Registration) |
| 3 | 0.771 | vector |  | CONFIG—IdentRulesEdit Form (Screens—CCLAS 2 > CONFIG) |
| 4 | 0.818 | vector | yes | Update a sample of a specific type (Operations > Registration > Registering Samples by Type) |
| 5 | 0.807 | vector |  | Maintaining Jobs (Operations > Registration) |
| 6 | 0.797 | vector |  | Registering Jobs via the Client Web Portal (CCLAS EL Client Web Portal User Guide) |

## ops-04 [how-to] rank 1

**Q:** How can I see and change the status of a job?

Queries: `How can I see and change the status of a job?` / `CCLAS job status` / `CCLAS job management` / `CCLAS job lifecycle`

Gate score: 0.817

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.817 | vector | yes | Viewing and Updating Job Status (Operations > Reporting) |
| 2 | 0.774 | vector |  | PROFILE—Status Form (Screens—CCLAS 2 > PROFILE) |
| 3 | 0.725 | vector |  | Managing the Database Connection and Security (Configuration > Environment and Connection Setup) |
| 4 | 0.728 | vector |  | Archiving Jobs (Operations > Archiving and Retrieving Jobs) |
| 5 | 0.801 | vector | yes | View and update the status of a job (Operations > Reporting > Viewing and Updating Job Status) |
| 6 | 0.755 | vector |  | Reviewing Job Status and Reports via the Client Web Portal (CCLAS EL Client Web Portal User Guide) |

## ops-05 [how-to] rank 1

**Q:** How do I produce a revenue report?

Queries: `How do I produce a revenue report?` / `CCLAS revenue report generation` / `CCLAS financial reporting` / `CCLAS data analysis`

Gate score: 0.844

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.844 | vector | yes | Create the revenue report (Operations > Invoicing and Finance > Generating Financial Reports) |
| 2 | 0.795 | vector |  | REVENUE—Revenue Form (Screens—CCLAS 2 > REVENUE) |
| 3 | 0.74 | vector |  | Reporting (Operations) |
| 4 | 0.756 | vector |  | What is CCLAS EL |
| 5 | 0.844 | vector | yes | Create the revenue report (Operations > Invoicing and Finance > Generating Financial Reports) |
| 6 | 0.698 | vector |  | CCLAS Brochure, page 12 |

## ops-06 [how-to] rank 1

**Q:** How do I set waiting times on an analysis?

Queries: `How do I set waiting times on an analysis?` / `waiting times in CCLAS` / `analysis settings in CCLAS` / `CCLAS configuration options`

Gate score: 0.756

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.756 | vector | yes | Setting Waiting Times on Analysis (Operations > Batch Operations) |
| 2 | 0.7 | vector |  | CCLAS Brochure, page 13 |
| 3 | 0.786 | vector |  | Program Settings—GLOBALSETTINGS for CCLASMGR (Appendices > Appendix—Program Settings) |
| 4 | 0.746 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 5 | 0.753 | vector | yes | Set Samples to a Batching Waiting State (Operations > Batch Operations > Setting Waiting Times on Analysis) |
| 6 | 0.694 | vector |  | BATCH—Waiting Form (Screens—CCLAS 2 > BATCH) |

## ops-07 [how-to] rank 1

**Q:** How do I create an invoice for a job?

Queries: `How do I create an invoice for a job?` / `How to create an invoice in CCLAS` / `Job invoice creation in CCLAS` / `CCLAS invoice template`

Gate score: 0.869

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.869 | vector | yes | Create an invoice for one job (Operations > Invoicing and Finance > Generating Invoices) |
| 2 | 0.802 | vector |  | INVOICE—EditInvoice Form (Screens—CCLAS 2 > INVOICE) |
| 3 | 0.82 | vector |  | INVOICE—InvoiceSelectJob Form (Screens—CCLAS 2 > INVOICE) |
| 4 | 0.807 | vector |  | Invoice Templates (Configuration > Reporting Configuration > Configuring Reports) |
| 5 | 0.803 | vector |  | INVOICE—Jobs Form (Screens—CCLAS 2 > INVOICE) |
| 6 | 0.776 | vector |  | CLIENT—ClientEdit Form (Screens—CCLAS 2 > CLIENT) |

## cfg-01 [configuration] rank 1

**Q:** How do I add a new staff member to CCLAS EL?

Queries: `How do I add a new staff member to CCLAS EL?` / `add new staff member to CCLAS EL` / `CCLAS EL` / `CCLAS EL staff management`

Gate score: 0.84

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.84 | vector | yes | Adding a New Staff Member to CCLAS EL (Knowledge Base > Knowledge Base—Videos > Frequently Asked Questions) |
| 2 | 0.786 | vector |  | What is CCLAS EL |
| 3 | 0.776 | vector | yes | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 4 | 0.788 | vector | yes | Maintain staff accounts (3.0.6) (Configuration > User Access and Menu Configuration > Maintaining Staff Accounts) |
| 5 | 0.788 | vector |  | CCLAS EL 3.0.6 (What\u0027s New in CCLAS EL 3?) |
| 6 | 0.775 | vector |  | What is CCLAS EL |

## cfg-02 [configuration] rank 1

**Q:** How are staff roles maintained?

Queries: `How are staff roles maintained?` / `staff roles maintenance` / `CCLAS staff role management` / `CCLAS user roles`

Gate score: 0.83

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.83 | vector | yes | Maintaining Staff Roles (Configuration > User Access and Menu Configuration) |
| 2 | 0.796 | vector |  | STAFF—StaffEdit Form (Screens—CCLAS 2 > STAFF) |
| 3 | 0.736 | vector |  | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 4 | 0.811 | vector | yes | Maintain staff roles (Configuration > User Access and Menu Configuration > Maintaining Staff Roles) |
| 5 | 0.796 | vector | yes | Maintaining Staff Roles (Configuration > User Access and Menu Configuration) |
| 6 | 0.81 | vector | yes | Maintain staff roles (Configuration > User Access and Menu Configuration > Maintaining Staff Roles) |

## cfg-03 [configuration] rank 1

**Q:** How do I set up pricing schedules?

Queries: `How do I set up pricing schedules?` / `pricing schedules` / `setup pricing schedules CCLAS` / `CCLAS pricing configuration`

Gate score: 0.84

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.84 | vector | yes | Maintain pricing schedules (Configuration > Pricing Configuration > Maintaining Pricing Schedules) |
| 2 | 0.742 | vector | yes | Access a custom form from the Pricing node (Configuration > Pricing Configuration > Maintaining Pricing Schedules) |
| 3 | 0.834 | vector | yes | Maintain pricing schedules (Configuration > Pricing Configuration > Maintaining Pricing Schedules) |
| 4 | 0.727 | vector |  | CONFIG—PriceSaveAs Form (Screens—CCLAS 2 > CONFIG) |
| 5 | 0.782 | vector | yes | Maintaining Pricing Schedules (Configuration > Pricing Configuration) |
| 6 | 0.751 | vector |  | CONFIG—PriceEdit Form (Screens—CCLAS 2 > CONFIG) |

## cfg-04 [configuration] rank 1

**Q:** How do I configure a connection to a laboratory instrument?

Queries: `How do I configure a connection to a laboratory instrument?` / `configure a connection to a laboratory instrument` / `CCLAS connection settings` / `instrument connection configuration`

Gate score: 0.783

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.783 | vector | yes | Configuring Instrument Connections (Configuration > Test Configuration > Instrument Automation) |
| 2 | 0.762 | vector |  | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 3 | 0.76 | vector |  | Maintain instruments (Configuration > Test Configuration > Maintaining Instruments) |
| 4 | 0.747 | vector | yes | Configuring Instrument Connections (Configuration > Test Configuration > Instrument Automation) |
| 5 | 0.76 | vector |  | Configuring the Language and Database Connection for V2 (Configuration > Environment and Connection Setup) |
| 6 | 0.738 | vector |  | Configuring the Setup Application (Configuration > Application Configuration) |

## mob-01 [mobile-portal] rank 1

**Q:** How do I track samples with the CCLAS EL Mobile app?

Queries: `How do I track samples with the CCLAS EL Mobile app?` / `CCLAS EL Mobile app` / `track samples with CCLAS EL Mobile app` / `CCLAS EL Mobile app features`

Gate score: 0.886

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.886 | vector | yes | Tracking Samples (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 2 | 0.814 | vector | yes | CCLAS EL —Mobile App (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 3 | 0.812 | vector | yes | Overview (CCLAS EL Mobile User Guide) |
| 4 | 0.856 | vector | yes | Tracking Samples (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.798 | vector | yes | Downloading CCLAS EL Mobile (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 6 | 0.775 | vector |  | What is CCLAS EL |

## mob-02 [mobile-portal] rank 4

**Q:** Can clients register jobs online themselves?

Queries: `Can clients register jobs online themselves?` / `client online registration` / `job registration process` / `client self-service portal`

Gate score: 0.727

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.727 | vector |  | Maintaining Jobs (Operations > Registration) |
| 2 | 0.735 | vector |  | Maintain clients (Configuration > Registration Configuration > Maintaining Clients) |
| 3 | 0.799 | vector |  | Maintaining Jobs (Operations > Registration) |
| 4 | 0.711 | vector | yes | Client Web Portal (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 5 | 0.696 | vector |  | Registration (Operations) |
| 6 | 0.722 | vector |  | Maintain clients (Configuration > Registration Configuration > Maintaining Clients) |

## mob-03 [follow-up] rank 1

**Q:** And how do I connect it to CCLAS EL first?

Queries: `And how do I connect the CCLAS EL Mobile app to CCLAS EL first?` / `CCLAS EL Mobile app connection process` / `CCLAS EL Mobile app setup` / `CCLAS EL Mobile app configuration`

Gate score: 0.826

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.826 | vector | yes | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 2 | 0.782 | vector |  | CCLAS EL —Mobile App (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 3 | 0.797 | vector |  | Synchronising the Configuration (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 4 | 0.801 | vector |  | Accessing the Main Menu (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.791 | vector | yes | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 6 | 0.767 | vector |  | Overview (CCLAS EL Mobile User Guide) |

## ver-01 [versions-compliance] MISS

**Q:** What is new in CCLAS EL 3.0.6?

Queries: `What is new in CCLAS EL 3.0.6?` / `CCLAS EL 3.0.6 new features` / `CCLAS EL release notes 3.0.6` / `CCLAS EL changelog 3.0.6`

Gate score: 0.846

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.846 | vector |  | What's New in CCLAS EL 3? |
| 2 | 0.825 | vector |  | What's New in CCLAS EL 2? |
| 3 | 0.802 | vector |  | CCLAS EL 3.0.5 (What\u0027s New in CCLAS EL 3?) |
| 4 | 0.8 | vector |  | What is CCLAS EL |
| 5 | 0.792 | vector |  | CCLAS EL 3.0.5 (What\u0027s New in CCLAS EL 3?) |
| 6 | 0.8 | vector |  | CCLAS EL 3.0.6 Application Server Upgrade Guide (CCLAS EL Installation Guides) |

## ver-02 [versions-compliance] rank 1

**Q:** What are the system requirements for CCLAS EL?

Queries: `What are the system requirements for CCLAS EL?` / `CCLAS EL system requirements` / `CCLAS EL documentation` / `CCLAS EL training`

Gate score: 0.849

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.849 | vector | yes | CCLAS EL System Requirements |
| 2 | 0.79 | vector |  | What is CCLAS EL |
| 3 | 0.831 | vector | yes | CCLAS EL System Requirements |
| 4 | 0.782 | vector |  | What is CCLAS EL |
| 5 | 0.776 | vector |  | Overview (CCLAS EL Mobile User Guide) |
| 6 | 0.742 | vector |  | CCLAS EL 3.0.5 (What\u0027s New in CCLAS EL 3?) |

## ver-03 [versions-compliance] rank 2

**Q:** Does CCLAS help a laboratory comply with ISO 17025?

Queries: `Does CCLAS help a laboratory comply with ISO 17025?` / `CCLAS ISO 17025 compliance` / `CCLAS laboratory accreditation` / `ISO 17025 standard`

Gate score: 0.777

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.777 | vector |  | Audit-Ready by Default (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 2 | 0.717 | vector | yes | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 3 | 0.76 | vector |  | CCLAS Brochure, page 4 |
| 4 | 0.77 | vector |  | CCLAS Brochure, page 12 |
| 5 | 0.716 | vector | yes | CCLAS EL Compliance |
| 6 | 0.672 | vector | yes | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |

## id-01 [identifier] rank 1

**Q:** What does the GROUPPRICE_PRICE table contain?

Queries: `What does the GROUPPRICE_PRICE table contain?` / `GROUPPRICE_PRICE table contents` / `GROUPPRICE_PRICE table fields` / `GROUPPRICE_PRICE table data`

Gate score: 0.774

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.774 | vector | yes | GROUPPRICE_PRICE Table (Appendices > Appendix—Database Schema) |
| 2 | 0.761 | vector | yes | GROUPPRICE_PRICE Table (Appendices > Appendix—Database Schema) |
| 3 | 0.772 | vector |  | GROUPPRICE Table (Appendices > Appendix—Database Schema) |
| 4 | 0.762 | vector |  | Maintaining Price Groups (Configuration > Pricing Configuration) |
| 5 | 0.711 | vector |  | Maintain price groups (Configuration > Pricing Configuration > Maintaining Price Groups) |
| 6 | 0.73 | vector |  | CONFIG—GroupPriceEdit Form (Screens—CCLAS 2 > CONFIG) |

## id-02 [identifier] MISS

**Q:** What is the clsBOProduct class in the CCLAS API?

Queries: `What is the clsBOProduct class in the CCLAS API?` / `clsBOProduct class in CCLAS API` / `CCLAS API` / `clsBOProduct class definition`

Gate score: 0.775

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.775 | vector |  | clsBDLab (Appendices > Appendix—CCLAS API > CCLAB01) |
| 2 | 0.75 | vector |  | What is CCLAS EL |
| 3 | 0.704 | vector |  | clsBDProduct (Appendices > Appendix—CCLAS API > CCSCH01) |
| 4 | 0.762 | vector |  | clsBDLob (Appendices > Appendix—CCLAS API > CCLAB01) |
| 5 | 0.749 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 6 | 0.7 | vector |  | Classes and Objects Available from the Report Template (Configuration > Reporting Configuration > Configuring Reports > Job Paperwork Templates) |

## id-03 [identifier] rank 1

**Q:** What are SamTrack script hooks?

Queries: `What are SamTrack script hooks?` / `CCLAS SamTrack script hooks` / `CCLAS script hooks definition` / `CCLAS SamTrack scripting`

Gate score: 0.776

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.776 | vector | yes | SamTrack Script Hooks (Customisation > Application Customisation) |
| 2 | 0.724 | vector |  | SAMPLETRACK—SamTrack Form (Screens—CCLAS 2 > SAMPLETRACK) |
| 3 | 0.747 | vector |  | CCLAS Menu Script Hooks (Customisation > Application Customisation) |
| 4 | 0.77 | vector | yes | SamTrack Script Hooks (Customisation > Application Customisation) |
| 5 | 0.688 | vector |  | CCLAS—Properties Form (Screens—CCLAS 2 > CCLAS) |
| 6 | 0.76 | vector |  | Configuring the SamTrack Application (Configuration > Application Configuration) |

## oos-01 [out-of-scope] OOS

**Q:** How much does a CCLAS licence cost?

Queries: `How much does a CCLAS licence cost?` / `CCLAS licence cost` / `CCLAS pricing` / `CCLAS licensing fees`

Gate score: 0.699

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.699 | vector |  | LICENCE—Licence Form (Screens—CCLAS 2 > LICENCE) |
| 2 | 0.677 | vector |  | CONFIG—PriceSaveAs Form (Screens—CCLAS 2 > CONFIG) |
| 3 | 0.699 | vector |  | Logging In To a Laboratory (Operations > General Operations) |
| 4 | 0.675 | vector |  | CCLAS Brochure, page 9 |
| 5 | 0.698 | vector |  | Managing CCLAS EL Licences (Configuration > Environment and Connection Setup) |
| 6 | 0.674 | vector |  | CONFIG—PriceEdit Form (Screens—CCLAS 2 > CONFIG) |

## oos-02 [out-of-scope] OOS

**Q:** How do I install AssayNet?

Queries: `How do I install AssayNet?` / `What is CCLAS` / `How do I get help with CCLAS` / `How do I install CCLAS`

Gate score: 0.63

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.63 | vector |  | Maintain client quotes (Configuration > Registration Configuration > Maintaining Clients) |
| 2 | 0.762 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 3 | 0.787 | vector |  | Getting Help for CCLAS EL |
| 4 | 0.824 | vector |  | CCLAS EL 2.50 Local Installation and Upgrade Guide (CCLAS EL Installation Guides) |
| 5 | 0.624 | vector |  | Maintain analytes for a product (Configuration > Test Configuration > Maintaining Products) |
| 6 | 0.743 | vector |  | What is CCLAS EL |

## oos-03 [out-of-scope] OOS

**Q:** How do I create a block model in Datamine Studio RM?

Queries: `How do I create a block model in Datamine Studio RM?` / `What is Datamine Studio RM` / `How do I create a block model` / `Datamine Studio RM block model creation`

Gate score: 0.652

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.652 | vector |  | Place Grouping Tags on the Spreadsheet (Configuration > Reporting Configuration > Configuring Reports > Job Paperwork Templates) |
| 2 | 0.659 | vector |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 3 | 0.656 | vector |  | PROFILE—CUIDEdit Form (Screens—CCLAS 2 > PROFILE) |
| 4 | 0.626 | vector |  | BATCH—ProfJobSchemeEditANA Form (Screens—CCLAS 2 > BATCH) |
| 5 | 0.642 | vector |  | Communicating with Datamine Support to Report a Problem (Knowledge Base > Knowledge Base—Videos > Frequently Asked Questions) |
| 6 | 0.636 | vector |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |

## oos-04 [out-of-scope] OOS

**Q:** What is the capital of France?

Queries: `What is the capital of France?` / `CCLAS` / `capital of France` / `France`

Gate score: 0.548

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.548 | vector |  | CLIENT—ClientContactEdit Form (Screens—CCLAS 2 > CLIENT) |
| 2 | 0.759 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 3 | 0.505 | vector |  | STJOBAUDIT Table (Appendices > Appendix—Database Schema) |
| 4 | 0.752 | vector |  | What is CCLAS EL |
| 5 | 0.493 | vector |  | CMSUPPLIER_CONTACT Table (Appendices > Appendix—Database Schema) |
| 6 | 0.556 | vector |  | Setting the Screen Language (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |

## oos-05 [out-of-scope] OOS

**Q:** Who is the CEO of Datamine?

Queries: `Who is the CEO of Datamine?` / `Datamine CEO` / `Datamine leadership` / `Datamine executive team`

Gate score: 0.624

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.624 | vector |  | Copyright and Disclaimer |
| 2 | 0.628 | vector |  | Communicating with Datamine Support to Report a Problem (Knowledge Base > Knowledge Base—Videos > Frequently Asked Questions) |
| 3 | 0.635 | vector |  | Getting Help for CCLAS EL |
| 4 | 0.614 | vector |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 5 | 0.628 | vector |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 6 | 0.597 | vector |  | CCLAS EL System Requirements |
