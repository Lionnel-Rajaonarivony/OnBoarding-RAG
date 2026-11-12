# Evaluation report 20261112-145645-retrieval-hybrid

```
raw      retrieval: hit@6 = 93%  MRR = 0.84  (n=29)
planned  retrieval: hit@6 = 100%  MRR = 0.82  (n=29)

score gate (MIN_SCORE=0.71): in-scope wrongly gated 0/29, out-of-scope gated 5/5

by category (planned hit / raw hit):
  beginner             6/6  5/6
  brochure             3/3  3/3
  how-to               7/7  7/7
  configuration        4/4  4/4
  mobile-portal        2/2  1/2
  follow-up            1/1  1/1
  versions-compliance  3/3  3/3
  identifier           3/3  3/3
```

## beg-01 [beginner] rank 1

**Q:** What is CCLAS EL?

Queries: `What is CCLAS EL?` / `CCLAS EL definition` / `CCLAS EL overview` / `CCLAS EL features`

Gate score: 0.792

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.792 | vector | yes | What is CCLAS EL |
| 2 | 0.768 | vector | yes | What is CCLAS EL |
| 3 | 0.727 | vector+keyword |  | What's New in CCLAS EL 3? |
| 4 | 0.641 | keyword |  | CCLAS EL 3.0.6 (What\u0027s New in CCLAS EL 3?) |
| 5 | 0.725 | vector+keyword |  | What's New in CCLAS EL 2? |
| 6 | 0.766 | vector |  | Overview (CCLAS EL Mobile User Guide) |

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

Queries: `Where can I get help or support for CCLAS EL?` / `CCLAS EL support` / `CCLAS EL help resources` / `CCLAS EL training and tutorials`

Gate score: 0.802

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.802 | vector+keyword | yes | Getting Help for CCLAS EL |
| 2 | 0.8 | vector+keyword |  | What is CCLAS EL |
| 3 | 0.79 | vector+keyword | yes | Getting Help for CCLAS EL |
| 4 | 0.722 | vector+keyword |  | CCLAS EL 2.50 Local Installation and Upgrade Guide (CCLAS EL Installation Guides) |
| 5 | 0.715 | keyword |  | Metallurgical Registration (Knowledge Base > Knowledge Base—Videos > Velox Training) |
| 6 | 0.719 | vector+keyword |  | What's New in CCLAS EL 2? |

## beg-04 [beginner] rank 1

**Q:** I'm new to CCLAS. Are there training videos I can watch?

Queries: `I'm new to CCLAS. Are there training videos I can watch?` / `CCLAS training videos` / `CCLAS help and support` / `CCLAS getting started`

Gate score: 0.735

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.728 | vector+keyword | yes | Metallurgical Registration (Knowledge Base > Knowledge Base—Videos > Velox Training) |
| 2 | 0.744 | vector+keyword |  | Getting Help for CCLAS EL |
| 3 | 0.706 | vector+keyword |  | What is CCLAS EL |
| 4 | 0.724 | vector+keyword | yes | Sample Tracking (Knowledge Base > Knowledge Base—Videos > Velox Training) |
| 5 | 0.742 | vector+keyword |  | Getting Help for CCLAS EL |
| 6 | 0.716 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |

## beg-05 [beginner] rank 1

**Q:** Is there a tutorial that walks through setting up a job all the way to registering it?

Queries: `Is there a tutorial that walks through setting up a job all the way to registering it?` / `CCLAS job setup tutorial` / `CCLAS job registration process` / `CCLAS training and videos`

Gate score: 0.788

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.788 | vector | yes | End to end example of job configuration to registration (Knowledge Base > Knowledge Base—Tutorials) |
| 2 | 0.763 | vector |  | Create a job from scratch (Operations > Registration > Maintaining Jobs) |
| 3 | 0.806 | vector |  | Registering Jobs via the Client Web Portal (CCLAS EL Client Web Portal User Guide) |
| 4 | 0.711 | vector+keyword |  | Metallurgical Registration (Knowledge Base > Knowledge Base—Videos > Velox Training) |
| 5 | 0.636 | keyword |  | Locate batching samples by scheme or procedure (Operations > Batch Operations > Creating a Laboratory Batch Job) |
| 6 | 0.778 | vector |  | PROFILE—JobSaveAs Form (Screens—CCLAS 2 > PROFILE) |

## beg-06 [beginner] rank 3

**Q:** What are the main benefits of CCLAS for a laboratory?

Queries: `What are the main benefits of CCLAS for a laboratory?` / `CCLAS laboratory benefits` / `CCLAS features` / `CCLAS training resources`

Gate score: 0.809

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.809 | vector |  | CCLAS Brochure, page 12 |
| 2 | 0.719 | vector+keyword |  | CCLAS Brochure, page 9 |
| 3 | 0.738 | vector+keyword | yes | CCLAS Brochure, page 2 |
| 4 | 0.72 | vector+keyword |  | Metallurgical Registration (Knowledge Base > Knowledge Base—Videos > Velox Training) |
| 5 | 0.697 | vector+keyword |  | What's New in CCLAS EL 3? |
| 6 | 0.695 | vector+keyword |  | Sample Preparation (Knowledge Base > Knowledge Base—Videos > Velox Training) |

## bro-01 [brochure] rank 1

**Q:** How did Iluka Resources benefit from CCLAS?

Queries: `How did Iluka Resources benefit from CCLAS?` / `CCLAS benefits Iluka Resources` / `Iluka Resources case study CCLAS` / `CCLAS customer success story Iluka Resources`

Gate score: 0.839

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.839 | vector+keyword | yes | CCLAS Brochure, page 6 |
| 2 | 0.776 | vector+keyword | yes | CCLAS Brochure, page 9 |
| 3 | 0.715 | vector+keyword |  | CCLAS Brochure, page 8 |
| 4 | 0.724 | vector+keyword |  | CCLAS Brochure, page 7 |
| 5 | 0.661 | vector+keyword |  | CCLAS Brochure, page 2 |
| 6 | 0.648 | vector+keyword |  | CCLAS EL —Mobile App (Knowledge Base > Knowledge Base—Videos > Webinars) |

## bro-02 [brochure] rank 1

**Q:** What problems did Iluka have before adopting CCLAS?

Queries: `What problems did Iluka have before adopting CCLAS?` / `problems Iluka faced before adopting CCLAS` / `CCLAS features and benefits` / `CCLAS user guide or documentation`

Gate score: 0.79

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.79 | vector+keyword | yes | CCLAS Brochure, page 7 |
| 2 | 0.71 | vector+keyword |  | CCLAS Brochure, page 9 |
| 3 | 0.752 | vector+keyword |  | What is CCLAS EL |
| 4 | 0.74 | vector+keyword |  | CCLAS Brochure, page 2 |
| 5 | 0.777 | vector |  | Configuration |
| 6 | 0.721 | vector+keyword |  | CCLAS Brochure, page 8 |

## bro-03 [brochure] rank 1

**Q:** What results did Rio Tinto get from CCLAS?

Queries: `What results did Rio Tinto get from CCLAS?` / `CCLAS results` / `Rio Tinto CCLAS` / `CCLAS user case study`

Gate score: 0.823

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.823 | vector+keyword | yes | CCLAS Brochure, page 14 |
| 2 | 0.748 | vector |  | CCLAS Brochure, page 9 |
| 3 | 0.775 | vector+keyword |  | CCLAS Brochure, page 10 |
| 4 | 0.714 | vector+keyword |  | What is CCLAS EL |
| 5 | 0.811 | vector+keyword | yes | CCLAS Brochure, page 13 |
| 6 | 0.735 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |

## ops-01 [how-to] rank 1

**Q:** How can I change my password in CCLAS EL?

Queries: `How can I change my password in CCLAS EL?` / `change password in CCLAS EL` / `CCLAS EL password management` / `CCLAS EL user account settings`

Gate score: 0.854

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.854 | vector+keyword | yes | Changing Your Password (Operations > General Operations) |
| 2 | 0.778 | vector+keyword |  | Password requirements (Operations > General Operations > Changing Your Password) |
| 3 | 0.775 | vector |  | Program Settings - CCLAS (Appendices > Appendix—Program Settings) |
| 4 | 0.816 | vector+keyword |  | Logging In (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.759 | vector+keyword |  | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 6 | 0.794 | vector+keyword | yes | CCLAS EL New Password Form (Screens—CCLAS 3 > CCLAS Log In) |

## ops-02 [how-to] rank 1

**Q:** What rules must a new password follow?

Queries: `What rules must a new password follow?` / `CCLAS password policy` / `password requirements CCLAS` / `CCLAS password rules`

Gate score: 0.781

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.781 | vector+keyword | yes | Password requirements (Operations > General Operations > Changing Your Password) |
| 2 | 0.767 | vector+keyword | yes | Password requirements (Operations > General Operations > Changing Your Password) |
| 3 | 0.747 | vector+keyword |  | Changing Your Password (Operations > General Operations) |
| 4 | 0.746 | vector+keyword |  | Changing Your Password (Operations > General Operations) |
| 5 | 0.735 | vector+keyword |  | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 6 | 0.748 | vector+keyword |  | CCLAS EL 3.0.4 (What\u0027s New in CCLAS EL 3?) |

## ops-03 [how-to] rank 1

**Q:** How do I register samples by sample type?

Queries: `How do I register samples by sample type?` / `register samples by sample type in CCLAS` / `CCLAS sample registration process` / `sample type classification in CCLAS`

Gate score: 0.837

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.837 | vector | yes | Register samples by type (Operations > Registration > Registering Samples by Type) |
| 2 | 0.835 | vector | yes | Registering Samples by Type (Operations > Registration) |
| 3 | 0.79 | vector |  | Registering Jobs via the Client Web Portal (CCLAS EL Client Web Portal User Guide) |
| 4 | 0.779 | vector |  | CONFIG—IdentRulesEdit Form (Screens—CCLAS 2 > CONFIG) |
| 5 | 0.818 | vector | yes | Update a sample of a specific type (Operations > Registration > Registering Samples by Type) |
| 6 | 0.788 | vector |  | Maintaining Jobs (Operations > Registration) |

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
| 5 | 0.749 | keyword |  | Open a sample (Operations > Registration > Maintaining Jobs) |
| 6 | 0.755 | vector |  | Reviewing Job Status and Reports via the Client Web Portal (CCLAS EL Client Web Portal User Guide) |

## ops-05 [how-to] rank 5

**Q:** How do I produce a revenue report?

Queries: `How do I produce a revenue report?` / `CCLAS revenue report` / `CCLAS reporting features` / `CCLAS user guide`

Gate score: 0.844

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.834 | vector+keyword |  | REVENUE—Revenue Form (Screens—CCLAS 2 > REVENUE) |
| 2 | 0.73 | vector+keyword |  | CCLAS Brochure, page 2 |
| 3 | 0.769 | vector |  | Configuration |
| 4 | 0.78 | vector+keyword |  | REVENUE—Revenue Form (Screens—CCLAS 2 > REVENUE) |
| 5 | 0.725 | vector+keyword | yes | Create the revenue report (Operations > Invoicing and Finance > Generating Financial Reports) |
| 6 | 0.701 | vector+keyword |  | CCLAS Brochure, page 3 |

## ops-06 [how-to] rank 1

**Q:** How do I set waiting times on an analysis?

Queries: `How do I set waiting times on an analysis?` / `waiting times in CCLAS` / `analysis settings in CCLAS` / `CCLAS analysis configuration`

Gate score: 0.756

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.756 | vector+keyword | yes | Setting Waiting Times on Analysis (Operations > Batch Operations) |
| 2 | 0.694 | vector+keyword |  | BATCH—Waiting Form (Screens—CCLAS 2 > BATCH) |
| 3 | 0.786 | vector |  | Program Settings—GLOBALSETTINGS for CCLASMGR (Appendices > Appendix—Program Settings) |
| 4 | 0.765 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 5 | 0.753 | vector+keyword | yes | Set Samples to a Batching Waiting State (Operations > Batch Operations > Setting Waiting Times on Analysis) |
| 6 | 0.681 | vector+keyword |  | Managing CCLAS EL Licences (Configuration > Environment and Connection Setup) |

## ops-07 [how-to] rank 1

**Q:** How do I create an invoice for a job?

Queries: `How do I create an invoice for a job?` / `How to create an invoice in CCLAS` / `Job invoice creation in CCLAS` / `CCLAS invoice template`

Gate score: 0.869

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.869 | vector | yes | Create an invoice for one job (Operations > Invoicing and Finance > Generating Invoices) |
| 2 | 0.802 | vector |  | INVOICE—EditInvoice Form (Screens—CCLAS 2 > INVOICE) |
| 3 | 0.82 | vector+keyword |  | INVOICE—InvoiceSelectJob Form (Screens—CCLAS 2 > INVOICE) |
| 4 | 0.807 | vector |  | Invoice Templates (Configuration > Reporting Configuration > Configuring Reports) |
| 5 | 0.776 | vector |  | CLIENT—ClientEdit Form (Screens—CCLAS 2 > CLIENT) |
| 6 | 0.823 | vector | yes | Create the invoice document (Operations > Invoicing and Finance > Generating Invoices) |

## cfg-01 [configuration] rank 1

**Q:** How do I add a new staff member to CCLAS EL?

Queries: `How do I add a new staff member to CCLAS EL?` / `add staff member to CCLAS EL` / `CCLAS EL staff management` / `CCLAS EL user management`

Gate score: 0.84

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.84 | vector | yes | Adding a New Staff Member to CCLAS EL (Knowledge Base > Knowledge Base—Videos > Frequently Asked Questions) |
| 2 | 0.776 | vector | yes | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 3 | 0.76 | vector |  | What is CCLAS EL |
| 4 | 0.788 | vector | yes | Maintain staff accounts (3.0.6) (Configuration > User Access and Menu Configuration > Maintaining Staff Accounts) |
| 5 | 0.798 | vector |  | CCLAS EL 3.0.6 (What\u0027s New in CCLAS EL 3?) |
| 6 | 0.747 | vector |  | CCLAS EL 3.0.6 (What\u0027s New in CCLAS EL 3?) |

## cfg-02 [configuration] rank 1

**Q:** How are staff roles maintained?

Queries: `How are staff roles maintained?` / `staff roles maintenance` / `CCLAS staff role management` / `CCLAS user roles configuration`

Gate score: 0.83

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.83 | vector+keyword | yes | Maintaining Staff Roles (Configuration > User Access and Menu Configuration) |
| 2 | 0.796 | vector+keyword |  | STAFF—StaffEdit Form (Screens—CCLAS 2 > STAFF) |
| 3 | 0.743 | vector+keyword |  | Application Configuration (Configuration) |
| 4 | 0.811 | vector+keyword | yes | Maintain staff roles (Configuration > User Access and Menu Configuration > Maintaining Staff Roles) |
| 5 | 0.796 | vector+keyword | yes | Maintaining Staff Roles (Configuration > User Access and Menu Configuration) |
| 6 | 0.81 | vector+keyword | yes | Maintain staff roles (Configuration > User Access and Menu Configuration > Maintaining Staff Roles) |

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

Queries: `How do I configure a connection to a laboratory instrument?` / `configure a connection to a laboratory instrument` / `CCLAS connection settings` / `CCLAS instrument integration`

Gate score: 0.783

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.783 | vector | yes | Configuring Instrument Connections (Configuration > Test Configuration > Instrument Automation) |
| 2 | 0.762 | vector |  | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 3 | 0.718 | vector+keyword |  | CCLAS EL and Fusion Integration (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 4 | 0.76 | vector |  | Maintain instruments (Configuration > Test Configuration > Maintaining Instruments) |
| 5 | 0.747 | vector | yes | Configuring Instrument Connections (Configuration > Test Configuration > Instrument Automation) |
| 6 | 0.76 | vector |  | Configuring the Language and Database Connection for V2 (Configuration > Environment and Connection Setup) |

## mob-01 [mobile-portal] rank 1

**Q:** How do I track samples with the CCLAS EL Mobile app?

Queries: `How do I track samples with the CCLAS EL Mobile app?` / `CCLAS EL Mobile app` / `track samples with CCLAS EL Mobile app` / `CCLAS EL Mobile app features`

Gate score: 0.886

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.886 | vector+keyword | yes | Tracking Samples (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 2 | 0.814 | vector+keyword | yes | CCLAS EL —Mobile App (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 3 | 0.7 | keyword |  | CCLAS EL 3.0.6 Local Installation and Upgrade Guide (CCLAS EL Installation Guides) |
| 4 | 0.856 | vector | yes | Tracking Samples (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.812 | vector | yes | Overview (CCLAS EL Mobile User Guide) |
| 6 | 0.758 | keyword |  | CCLAS Brochure, page 5 |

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
| 5 | 0.62 | keyword |  | Configuring the On-line Application (Configuration > Application Configuration) |
| 6 | 0.607 | keyword |  | CCLAS EL 3.0.3 (What\u0027s New in CCLAS EL 3?) |

## mob-03 [follow-up] rank 4

**Q:** And how do I connect it to CCLAS EL first?

Queries: `And how do I connect the CCLAS EL Mobile app to CCLAS EL first?` / `CCLAS EL Mobile app connection process` / `CCLAS EL Mobile app setup` / `CCLAS EL Mobile app configuration`

Gate score: 0.826

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.792 | vector+keyword |  | CCLAS EL 3.0.6 Local Installation and Upgrade Guide (CCLAS EL Installation Guides) |
| 2 | 0.769 | vector+keyword |  | CCLAS EL —Mobile App (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 3 | 0.766 | vector+keyword |  | CCLAS EL 3.0.6 Application Server Upgrade Guide (CCLAS EL Installation Guides) |
| 4 | 0.826 | vector | yes | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.791 | vector | yes | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 6 | 0.797 | vector |  | Synchronising the Configuration (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |

## ver-01 [versions-compliance] rank 1

**Q:** What is new in CCLAS EL 3.0.6?

Queries: `What is new in CCLAS EL 3.0.6?` / `CCLAS EL 3.0.6 new features` / `CCLAS EL release notes 3.0.6` / `CCLAS EL changelog 3.0.6`

Gate score: 0.846

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.8 | vector+keyword | yes | CCLAS EL 3.0.6 (What\u0027s New in CCLAS EL 3?) |
| 2 | 0.806 | vector+keyword |  | What's New in CCLAS EL 3? |
| 3 | 0.8 | vector+keyword |  | CCLAS EL 3.0.6 Application Server Upgrade Guide (CCLAS EL Installation Guides) |
| 4 | 0.799 | vector+keyword | yes | CCLAS EL 3.0.6 (What\u0027s New in CCLAS EL 3?) |
| 5 | 0.793 | vector+keyword |  | What's New in CCLAS EL 2? |
| 6 | 0.8 | vector+keyword |  | What is CCLAS EL |

## ver-02 [versions-compliance] rank 1

**Q:** What are the system requirements for CCLAS EL?

Queries: `What are the system requirements for CCLAS EL?` / `CCLAS EL system requirements` / `CCLAS EL documentation` / `CCLAS EL training`

Gate score: 0.849

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.849 | vector | yes | CCLAS EL System Requirements |
| 2 | 0.79 | vector+keyword |  | What is CCLAS EL |
| 3 | 0.831 | vector | yes | CCLAS EL System Requirements |
| 4 | 0.742 | vector+keyword |  | CCLAS EL 3.0.5 (What\u0027s New in CCLAS EL 3?) |
| 5 | 0.672 | keyword |  | Metallurgical Registration (Knowledge Base > Knowledge Base—Videos > Velox Training) |
| 6 | 0.782 | vector |  | What is CCLAS EL |

## ver-03 [versions-compliance] rank 2

**Q:** Does CCLAS help a laboratory comply with ISO 17025?

Queries: `Does CCLAS help a laboratory comply with ISO 17025?` / `CCLAS ISO 17025 compliance` / `CCLAS laboratory accreditation` / `ISO 17025 standard`

Gate score: 0.777

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.777 | vector+keyword |  | Audit-Ready by Default (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 2 | 0.717 | vector+keyword | yes | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 3 | 0.76 | vector+keyword |  | CCLAS Brochure, page 4 |
| 4 | 0.655 | vector+keyword | yes | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 5 | 0.752 | vector |  | CCLAS Brochure, page 12 |
| 6 | 0.73 | vector+keyword | yes | CCLAS Brochure, page 3 |

## id-01 [identifier] rank 1

**Q:** What does the GROUPPRICE_PRICE table contain?

Queries: `What does the GROUPPRICE_PRICE table contain?` / `GROUPPRICE_PRICE table contents` / `GROUPPRICE_PRICE table fields` / `GROUPPRICE_PRICE table data`

Gate score: 0.774

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.774 | vector+keyword | yes | GROUPPRICE_PRICE Table (Appendices > Appendix—Database Schema) |
| 2 | 0.761 | vector+keyword | yes | GROUPPRICE_PRICE Table (Appendices > Appendix—Database Schema) |
| 3 | 0.772 | vector+keyword |  | GROUPPRICE Table (Appendices > Appendix—Database Schema) |
| 4 | 0.727 | vector+keyword |  | Program Settings - GROUPPRICE (Appendices > Appendix—Program Settings) |
| 5 | 0.709 | vector+keyword |  | Configuring the Setup Application (Configuration > Application Configuration) |
| 6 | 0.727 | vector+keyword |  | Program Settings - GROUPPRICE (Appendices > Appendix—Program Settings) |

## id-02 [identifier] rank 6

**Q:** What is the clsBOProduct class in the CCLAS API?

Queries: `What is the clsBOProduct class in the CCLAS API?` / `clsBOProduct class in CCLAS API` / `CCLAS API` / `clsBOProduct class definition`

Gate score: 0.775

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.764 | vector+keyword |  | clsBDProduct (Appendices > Appendix—CCLAS API > CCSCH01) |
| 2 | 0.75 | vector |  | What is CCLAS EL |
| 3 | 0.775 | vector |  | clsBDLab (Appendices > Appendix—CCLAS API > CCLAB01) |
| 4 | 0.749 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 5 | 0.7 | vector |  | Classes and Objects Available from the Report Template (Configuration > Reporting Configuration > Configuring Reports > Job Paperwork Templates) |
| 6 | 0.74 | keyword | yes | clsBOProduct (Appendices > Appendix—CCLAS API > CCSCH01) |

## id-03 [identifier] rank 1

**Q:** What are SamTrack script hooks?

Queries: `What are SamTrack script hooks?` / `CCLAS SamTrack script hooks` / `CCLAS script hooks definition` / `CCLAS SamTrack scripting`

Gate score: 0.776

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.776 | vector+keyword | yes | SamTrack Script Hooks (Customisation > Application Customisation) |
| 2 | 0.724 | vector+keyword |  | SAMPLETRACK—SamTrack Form (Screens—CCLAS 2 > SAMPLETRACK) |
| 3 | 0.747 | vector |  | CCLAS Menu Script Hooks (Customisation > Application Customisation) |
| 4 | 0.77 | vector+keyword | yes | SamTrack Script Hooks (Customisation > Application Customisation) |
| 5 | 0.64 | keyword |  | User-defined Forms (Customisation > Application Customisation) |
| 6 | 0.76 | vector+keyword |  | Configuring the SamTrack Application (Configuration > Application Configuration) |

## oos-01 [out-of-scope] OOS

**Q:** How much does a CCLAS licence cost?

Queries: `How much does a CCLAS licence cost?` / `CCLAS licence cost` / `CCLAS pricing` / `CCLAS licensing fees`

Gate score: 0.699

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.699 | vector |  | LICENCE—Licence Form (Screens—CCLAS 2 > LICENCE) |
| 2 | 0.677 | vector |  | CONFIG—PriceSaveAs Form (Screens—CCLAS 2 > CONFIG) |
| 3 | 0.699 | vector+keyword |  | Logging In To a Laboratory (Operations > General Operations) |
| 4 | 0.675 | keyword |  | CCLAS Brochure, page 9 |
| 5 | 0.698 | vector+keyword |  | Managing CCLAS EL Licences (Configuration > Environment and Connection Setup) |
| 6 | 0.674 | vector |  | CONFIG—PriceEdit Form (Screens—CCLAS 2 > CONFIG) |

## oos-02 [out-of-scope] OOS

**Q:** How do I install AssayNet?

Queries: `How do I install AssayNet?` / `What is CCLAS` / `How do I get help with CCLAS` / `How do I install CCLAS`

Gate score: 0.63

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.609 | vector+keyword |  | Update the Licence Application (CCLAS EL Installation Guides) |
| 2 | 0.762 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 3 | 0.787 | vector+keyword |  | Getting Help for CCLAS EL |
| 4 | 0.824 | vector+keyword |  | CCLAS EL 2.50 Local Installation and Upgrade Guide (CCLAS EL Installation Guides) |
| 5 | 0.63 | vector |  | Maintain client quotes (Configuration > Registration Configuration > Maintaining Clients) |
| 6 | 0.743 | vector |  | What is CCLAS EL |

## oos-03 [out-of-scope] OOS

**Q:** How do I create a block model in Datamine Studio RM?

Queries: `How do I create a block model in Datamine Studio RM?` / `What is Datamine Studio RM` / `How do I create a block model` / `Datamine Studio RM block model creation`

Gate score: 0.652

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.652 | vector |  | Place Grouping Tags on the Spreadsheet (Configuration > Reporting Configuration > Configuring Reports > Job Paperwork Templates) |
| 2 | 0.659 | vector+keyword |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 3 | 0.656 | vector+keyword |  | PROFILE—CUIDEdit Form (Screens—CCLAS 2 > PROFILE) |
| 4 | 0.626 | vector |  | BATCH—ProfJobSchemeEditANA Form (Screens—CCLAS 2 > BATCH) |
| 5 | 0.587 | keyword |  | Managing CCLAS EL Licences (Configuration > Environment and Connection Setup) |
| 6 | 0.636 | vector+keyword |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |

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
| 1 | 0.624 | vector+keyword |  | Copyright and Disclaimer |
| 2 | 0.628 | vector+keyword |  | Communicating with Datamine Support to Report a Problem (Knowledge Base > Knowledge Base—Videos > Frequently Asked Questions) |
| 3 | 0.635 | vector+keyword |  | Getting Help for CCLAS EL |
| 4 | 0.614 | vector+keyword |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 5 | 0.614 | vector+keyword |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 6 | 0.597 | vector+keyword |  | CCLAS EL System Requirements |
