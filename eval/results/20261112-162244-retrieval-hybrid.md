# Evaluation report 20261112-162244-retrieval-hybrid

```
raw      retrieval: hit@6 = 97%  MRR = 0.85  (n=37)
planned  retrieval: hit@6 = 97%  MRR = 0.87  (n=37)

score gate (MIN_SCORE=0.71): in-scope wrongly gated 0/37, out-of-scope gated 6/6

by category (planned hit / raw hit):
  beginner             5/6  5/6
  brochure             3/3  3/3
  how-to               7/7  7/7
  configuration        4/4  4/4
  mobile-portal        2/2  2/2
  follow-up            1/1  1/1
  versions-compliance  3/3  3/3
  identifier           3/3  3/3
  video-only           5/5  5/5
  video+docs           3/3  3/3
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
| 4 | 0.725 | vector+keyword |  | What's New in CCLAS EL 2? |
| 5 | 0.766 | vector |  | Overview (CCLAS EL Mobile User Guide) |
| 6 | 0.753 | vector |  | Overview (CCLAS EL Client Web Portal User Guide) |

## beg-02 [beginner] MISS

**Q:** Who are the typical users of CCLAS?

Queries: `Who are the typical users of CCLAS?` / `CCLAS typical users` / `CCLAS user demographics` / `CCLAS user profiles`

Gate score: 0.72

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.72 | vector |  | Maintaining Staff Accounts (Configuration > User Access and Menu Configuration) |
| 2 | 0.704 | vector |  | CCLAS Brochure, page 13 |
| 3 | 0.705 | vector |  | Logging In To a Laboratory (Operations > General Operations) |
| 4 | 0.668 | vector |  | Registering for CCLAS EL Mobile (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.698 | vector |  | Video transcript: Dion Borg Introduces CCLAS - Datamine's LIMS (0:00-1:46, published 2020) |
| 6 | 0.694 | vector |  | CCLAS EL 3.0.3 (What\u0027s New in CCLAS EL 3?) |

## beg-03 [beginner] rank 1

**Q:** Where can I get help or support for CCLAS EL?

Queries: `Where can I get help or support for CCLAS EL?` / `CCLAS EL support` / `CCLAS EL help resources` / `CCLAS EL training and videos`

Gate score: 0.802

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.802 | vector+keyword | yes | Getting Help for CCLAS EL |
| 2 | 0.8 | vector+keyword |  | What is CCLAS EL |
| 3 | 0.761 | vector+keyword |  | Video transcript: CCLAS EL Velox - Tracking Staff Training (7:47-9:21, published 2020) |
| 4 | 0.79 | vector+keyword | yes | Getting Help for CCLAS EL |
| 5 | 0.722 | vector+keyword |  | CCLAS EL 2.50 Local Installation and Upgrade Guide (CCLAS EL Installation Guides) |
| 6 | 0.783 | vector |  | Overview (CCLAS EL Mobile User Guide) |

## beg-04 [beginner] rank 1

**Q:** I'm new to CCLAS. Are there training videos I can watch?

Queries: `I'm new to CCLAS. Are there training videos I can watch?` / `CCLAS training videos` / `CCLAS help and support` / `CCLAS getting started`

Gate score: 0.788

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.788 | vector+keyword | yes | Video transcript: CCLAS EL Velox - Tracking Staff Training (7:47-9:21, published 2020) |
| 2 | 0.744 | vector+keyword |  | Getting Help for CCLAS EL |
| 3 | 0.706 | vector+keyword |  | What is CCLAS EL |
| 4 | 0.771 | vector+keyword | yes | Video transcript: CCLAS EL Velox - Tracking Staff Training (0:02-1:57, published 2020) |
| 5 | 0.742 | vector+keyword |  | Getting Help for CCLAS EL |
| 6 | 0.696 | vector+keyword | yes | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (0:07-1:37, published 2023) |

## beg-05 [beginner] rank 1

**Q:** Is there a tutorial that walks through setting up a job all the way to registering it?

Queries: `Is there a tutorial that walks through setting up a job all the way to registering it?` / `CCLAS job setup tutorial` / `CCLAS job registration process` / `CCLAS training and videos`

Gate score: 0.788

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.788 | vector+keyword | yes | End to end example of job configuration to registration (Knowledge Base > Knowledge Base—Tutorials) |
| 2 | 0.763 | vector |  | Create a job from scratch (Operations > Registration > Maintaining Jobs) |
| 3 | 0.806 | vector |  | Registering Jobs via the Client Web Portal (CCLAS EL Client Web Portal User Guide) |
| 4 | 0.772 | vector+keyword |  | Video transcript: CCLAS EL Velox - Tracking Staff Training (7:47-9:21, published 2020) |
| 5 | 0.768 | vector+keyword | yes | End to end example of job configuration to registration (Knowledge Base > Knowledge Base—Tutorials) |
| 6 | 0.756 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |

## beg-06 [beginner] rank 2

**Q:** What are the main benefits of CCLAS for a laboratory?

Queries: `What are the main benefits of CCLAS for a laboratory?` / `CCLAS laboratory benefits` / `CCLAS features` / `CCLAS training resources`

Gate score: 0.809

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.799 | vector+keyword |  | Video transcript: CCLAS EL Velox - Sample Storage (6:38-8:28, published 2020) |
| 2 | 0.738 | vector+keyword | yes | CCLAS Brochure, page 2 |
| 3 | 0.761 | vector+keyword |  | Video transcript: CCLAS EL Velox - Tracking Staff Training (0:02-1:57, published 2020) |
| 4 | 0.764 | vector+keyword |  | Video transcript: CCLAS EL Velox - Tracking Laboratory Maintenance (2:00-3:36, published 2020) |
| 5 | 0.77 | vector |  | CCLAS Brochure, page 12 |
| 6 | 0.697 | vector+keyword |  | What's New in CCLAS EL 3? |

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
| 6 | 0.66 | vector |  | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (0:07-1:37, published 2023) |

## bro-02 [brochure] rank 1

**Q:** What problems did Iluka have before adopting CCLAS?

Queries: `What problems did Iluka have before adopting CCLAS?` / `problems Iluka faced before adopting CCLAS` / `CCLAS features and benefits` / `CCLAS user guide or documentation`

Gate score: 0.79

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.79 | vector+keyword | yes | CCLAS Brochure, page 7 |
| 2 | 0.71 | vector+keyword |  | CCLAS Brochure, page 9 |
| 3 | 0.752 | vector+keyword |  | What is CCLAS EL |
| 4 | 0.708 | vector+keyword |  | Video transcript: CCLAS EL Velox - Sample Storage (6:38-8:28, published 2020) |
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
| 4 | 0.735 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 5 | 0.811 | vector+keyword | yes | CCLAS Brochure, page 13 |
| 6 | 0.732 | vector |  | Video transcript: Dion Borg Introduces CCLAS - Datamine's LIMS (1:41-3:16, published 2020) |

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

## ops-05 [how-to] rank 4

**Q:** How do I produce a revenue report?

Queries: `How do I produce a revenue report?` / `CCLAS revenue report generation` / `CCLAS financial reporting` / `CCLAS data analysis`

Gate score: 0.844

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.834 | vector+keyword |  | REVENUE—Revenue Form (Screens—CCLAS 2 > REVENUE) |
| 2 | 0.756 | vector |  | What is CCLAS EL |
| 3 | 0.78 | vector+keyword |  | REVENUE—Revenue Form (Screens—CCLAS 2 > REVENUE) |
| 4 | 0.775 | vector+keyword | yes | Create the revenue report (Operations > Invoicing and Finance > Generating Financial Reports) |
| 5 | 0.751 | vector |  | CCLAS Brochure, page 12 |
| 6 | 0.772 | vector+keyword |  | Revenue Report Templates (Configuration > Reporting Configuration > Configuring Reports) |

## ops-06 [how-to] rank 1

**Q:** How do I set waiting times on an analysis?

Queries: `How do I set waiting times on an analysis?` / `waiting times in CCLAS analysis` / `setting waiting times in CCLAS` / `CCLAS analysis configuration`

Gate score: 0.756

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.756 | vector+keyword | yes | Setting Waiting Times on Analysis (Operations > Batch Operations) |
| 2 | 0.725 | vector+keyword | yes | Set Samples to a Batching Waiting State (Operations > Batch Operations > Setting Waiting Times on Analysis) |
| 3 | 0.765 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 4 | 0.713 | vector+keyword |  | BATCH—Waiting Form (Screens—CCLAS 2 > BATCH) |
| 5 | 0.734 | vector |  | Configuration |
| 6 | 0.737 | vector+keyword | yes | Set Samples to a Batching Ready State (Operations > Batch Operations > Setting Waiting Times on Analysis) |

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
| 1 | 0.83 | vector+keyword | yes | Maintaining Staff Roles (Configuration > User Access and Menu Configuration) |
| 2 | 0.796 | vector+keyword |  | STAFF—StaffEdit Form (Screens—CCLAS 2 > STAFF) |
| 3 | 0.732 | vector+keyword | yes | Maintaining Staff Roles (Configuration > User Access and Menu Configuration) |
| 4 | 0.811 | vector+keyword | yes | Maintain staff roles (Configuration > User Access and Menu Configuration > Maintaining Staff Roles) |
| 5 | 0.726 | vector+keyword |  | CCLAS EL 3.0.6 (What\u0027s New in CCLAS EL 3?) |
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
| 3 | 0.736 | vector+keyword |  | Video transcript: Introduction to Datamine's Laboratory Advisory Services (19:43-21:02, published 2024) |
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
| 3 | 0.794 | vector | yes | Overview (CCLAS EL Mobile User Guide) |
| 4 | 0.833 | vector+keyword |  | Video transcript: Sample Tracking with CCLAS Mobile App | Dion Borg | Datamine Webinar (8:06-9:41, published 2024) |
| 5 | 0.775 | vector |  | What is CCLAS EL |
| 6 | 0.819 | vector+keyword |  | Video transcript: Sample Tracking with CCLAS Mobile App | Dion Borg | Datamine Webinar (15:18-17:12, published 2024) |

## mob-02 [mobile-portal] rank 4

**Q:** Can clients register jobs online themselves?

Queries: `Can clients register jobs online themselves?` / `client online registration` / `job registration process` / `client self-service portal`

Gate score: 0.727

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.727 | vector |  | Maintaining Jobs (Operations > Registration) |
| 2 | 0.735 | vector |  | Maintain clients (Configuration > Registration Configuration > Maintaining Clients) |
| 3 | 0.799 | vector |  | Maintaining Jobs (Operations > Registration) |
| 4 | 0.711 | vector+keyword | yes | Client Web Portal (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 5 | 0.696 | vector |  | Registration (Operations) |
| 6 | 0.722 | vector |  | Maintain clients (Configuration > Registration Configuration > Maintaining Clients) |

## mob-03 [follow-up] rank 1

**Q:** And how do I connect it to CCLAS EL first?

Queries: `And how do I connect the CCLAS EL Mobile app to CCLAS EL first?` / `CCLAS EL Mobile app connection process` / `CCLAS EL Mobile app setup` / `CCLAS EL Mobile app sample tracking feature`

Gate score: 0.826

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.826 | vector | yes | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 2 | 0.769 | vector+keyword |  | CCLAS EL —Mobile App (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 3 | 0.781 | vector |  | Synchronising the Configuration (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 4 | 0.843 | vector |  | Tracking Samples (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 5 | 0.801 | vector |  | Accessing the Main Menu (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |
| 6 | 0.791 | vector | yes | Setting the Connection to CCLAS EL (CCLAS EL Mobile User Guide > Using CCLAS EL Mobile) |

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
| 3 | 0.742 | vector+keyword |  | Video transcript: CCLAS EL Velox - Tracking Staff Training (0:02-1:57, published 2020) |
| 4 | 0.831 | vector | yes | CCLAS EL System Requirements |
| 5 | 0.742 | vector+keyword |  | CCLAS EL 3.0.5 (What\u0027s New in CCLAS EL 3?) |
| 6 | 0.738 | vector+keyword |  | Video transcript: CCLAS EL Velox - Tracking Staff Training (7:47-9:21, published 2020) |

## ver-03 [versions-compliance] rank 2

**Q:** Does CCLAS help a laboratory comply with ISO 17025?

Queries: `Does CCLAS help a laboratory comply with ISO 17025?` / `CCLAS ISO 17025 compliance` / `CCLAS laboratory accreditation` / `ISO 17025 standard`

Gate score: 0.783

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.783 | vector+keyword |  | Video transcript: Dion Borg Introduces CCLAS - Datamine's LIMS (1:41-3:16, published 2020) |
| 2 | 0.717 | vector+keyword | yes | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 3 | 0.76 | vector+keyword |  | CCLAS Brochure, page 4 |
| 4 | 0.777 | vector+keyword |  | Audit-Ready by Default (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 5 | 0.714 | vector+keyword | yes | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 6 | 0.752 | vector |  | CCLAS Brochure, page 12 |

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

## id-02 [identifier] rank 5

**Q:** What is the clsBOProduct class in the CCLAS API?

Queries: `What is the clsBOProduct class in the CCLAS API?` / `clsBOProduct class in CCLAS API` / `CCLAS API` / `clsBOProduct class`

Gate score: 0.775

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.764 | vector+keyword |  | clsBDProduct (Appendices > Appendix—CCLAS API > CCSCH01) |
| 2 | 0.75 | vector |  | What is CCLAS EL |
| 3 | 0.775 | vector |  | clsBDLab (Appendices > Appendix—CCLAS API > CCLAB01) |
| 4 | 0.749 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 5 | 0.74 | keyword | yes | clsBOProduct (Appendices > Appendix—CCLAS API > CCSCH01) |
| 6 | 0.762 | vector |  | clsBDLob (Appendices > Appendix—CCLAS API > CCLAB01) |

## id-03 [identifier] rank 1

**Q:** What are SamTrack script hooks?

Queries: `What are SamTrack script hooks?` / `SamTrack script hooks` / `CCLAS script hooks` / `CCLAS SamTrack integration`

Gate score: 0.776

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.776 | vector+keyword | yes | SamTrack Script Hooks (Customisation > Application Customisation) |
| 2 | 0.748 | vector |  | CCLAS Menu Script Hooks (Customisation > Application Customisation) |
| 3 | 0.71 | vector+keyword |  | SAMPLETRACK—Transport Form (Screens—CCLAS 2 > SAMPLETRACK) |
| 4 | 0.77 | vector+keyword | yes | SamTrack Script Hooks (Customisation > Application Customisation) |
| 5 | 0.693 | vector |  | clsSupport (Appendices > Appendix—CCLAS API > CCSUPP01) |
| 6 | 0.706 | vector+keyword |  | SAMPLETRACK—SamTrack Form (Screens—CCLAS 2 > SAMPLETRACK) |

## vid-01 [video-only] rank 1

**Q:** What is the CCLAS Historical Database (CHD) used for?

Queries: `What is the CCLAS Historical Database (CHD) used for?` / `CCLAS Historical Database (CHD) purpose` / `CCLAS CHD usage` / `CCLAS CHD application`

Gate score: 0.847

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.847 | vector+keyword | yes | Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (11:04-12:42, published 2020) |
| 2 | 0.763 | vector+keyword | yes | Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (15:40-17:12, published 2020) |
| 3 | 0.81 | vector+keyword | yes | Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (0:02-1:44, published 2020) |
| 4 | 0.74 | vector+keyword | yes | Video transcript: CC Webinar 5 - CHD (Power BI Reports) (0:02-2:29, published 2020) |
| 5 | 0.802 | vector+keyword | yes | Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (8:06-9:40, published 2020) |
| 6 | 0.737 | vector+keyword | yes | Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (4:36-6:09, published 2020) |

## vid-02 [video-only] rank 1

**Q:** How can a laboratory keep track of staff training records?

Queries: `How can a laboratory keep track of staff training records?` / `CCLAS staff training records management` / `CCLAS training record tracking` / `CCLAS laboratory staff training compliance`

Gate score: 0.765

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.746 | vector+keyword | yes | Video transcript: CCLAS EL Velox - Tracking Staff Training (6:13-7:52, published 2020) |
| 2 | 0.801 | vector+keyword | yes | Video transcript: CCLAS EL Velox - Tracking Staff Training (0:02-1:57, published 2020) |
| 3 | 0.768 | vector+keyword | yes | Video transcript: CCLAS EL Velox - Tracking Staff Training (7:47-9:21, published 2020) |
| 4 | 0.718 | vector+keyword |  | CCLAS Brochure, page 12 |
| 5 | 0.713 | vector+keyword | yes | Video transcript: CCLAS EL Velox - Tracking Staff Training (1:52-3:37, published 2020) |
| 6 | 0.765 | vector+keyword | yes | Video transcript: CCLAS EL Velox - Tracking Staff Training (9:16-10:41, published 2020) |

## vid-03 [video-only] rank 1

**Q:** Can CCLAS work with robotic sample preparation systems?

Queries: `Can CCLAS work with robotic sample preparation systems?` / `CCLAS compatibility with robotic sample preparation systems` / `CCLAS integration with robotic sample preparation systems` / `CCLAS robotic sample preparation system support`

Gate score: 0.808

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.808 | vector+keyword | yes | Video transcript: Robotics Integration with LIMS Webinar (19:51-21:33, published 2021) |
| 2 | 0.773 | vector+keyword | yes | Video transcript: Robotics Integration with LIMS Webinar (18:22-19:57, published 2021) |
| 3 | 0.768 | vector+keyword | yes | Video transcript: Robotics Integration with LIMS Webinar (21:28-23:07, published 2021) |
| 4 | 0.727 | vector+keyword | yes | Video transcript: Robotics Integration with LIMS Webinar (16:48-18:26, published 2021) |
| 5 | 0.762 | vector |  | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (16:46-18:31, published 2023) |
| 6 | 0.722 | vector+keyword | yes | Video transcript: Robotics Integration with LIMS Webinar (15:10-16:54, published 2021) |

## vid-04 [video-only] rank 1

**Q:** What are Datamine's Laboratory Advisory Services?

Queries: `What are Datamine's Laboratory Advisory Services?` / `Datamine Laboratory Advisory Services` / `Datamine CCLAS` / `Datamine training and support`

Gate score: 0.83

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.83 | vector+keyword | yes | Video transcript: Introduction to Datamine's Laboratory Advisory Services (11:41-13:15, published 2024) |
| 2 | 0.785 | vector |  | Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (1:39-3:24, published 2020) |
| 3 | 0.676 | vector+keyword | yes | Video transcript: Introduction to Datamine's Laboratory Advisory Services (1:33-3:14, published 2024) |
| 4 | 0.819 | vector+keyword | yes | Video transcript: Introduction to Datamine's Laboratory Advisory Services (14:34-16:22, published 2024) |
| 5 | 0.777 | vector |  | Video transcript: Dion Borg Introduces CCLAS - Datamine's LIMS (0:00-1:46, published 2020) |
| 6 | 0.717 | vector |  | Getting Help for CCLAS EL |

## vid-05 [video-only] rank 1

**Q:** Who is the general manager of CCLAS?

Queries: `Who is the general manager of CCLAS?` / `CCLAS general manager` / `CCLAS leadership` / `CCLAS contact information`

Gate score: 0.757

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.757 | vector | yes | Video transcript: Dion Borg - CCLAS General Manager (0:00-1:33, published 2020) |
| 2 | 0.689 | vector | yes | Video transcript: Dion Borg Introduces CCLAS - Datamine's LIMS (0:00-1:46, published 2020) |
| 3 | 0.728 | vector |  | Getting Help for CCLAS EL |
| 4 | 0.74 | vector |  | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (0:07-1:37, published 2023) |
| 5 | 0.709 | vector |  | Getting Help for CCLAS EL |
| 6 | 0.671 | vector |  | CCLAS Brochure, page 12 |

## vid-06 [video+docs] rank 3

**Q:** How are consumables managed in CCLAS EL?

Queries: `How are consumables managed in CCLAS EL?` / `consumables management in CCLAS EL` / `CCLAS EL consumables` / `CCLAS EL management`

Gate score: 0.807

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.807 | vector |  | Maintain consumables (Operations > Consumables > Maintaining Consumables) |
| 2 | 0.765 | vector |  | CONSUMABLES—Consumables Form (Screens—CCLAS 2 > CONSUMABLES) |
| 3 | 0.742 | vector | yes | Video transcript: CCLAS EL Velox - Consumables (3:22-4:55, published 2020) |
| 4 | 0.765 | vector |  | What is CCLAS EL |
| 5 | 0.733 | vector |  | What is CCLAS EL |
| 6 | 0.742 | vector |  | Managing the Database Connection and Security (Configuration > Environment and Connection Setup) |

## vid-07 [video+docs] rank 1

**Q:** How does CCLAS help track instrument calibrations?

Queries: `How does CCLAS help track instrument calibrations?` / `CCLAS instrument calibration tracking` / `CCLAS calibration management` / `CCLAS features for instrument maintenance`

Gate score: 0.849

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.849 | vector+keyword | yes | Video transcript: [WEBINAR] CCLAS EL Velox - Tracking Instrument Calibrations (4:43-6:21, published 2020) |
| 2 | 0.749 | vector+keyword | yes | Video transcript: [WEBINAR] CCLAS EL Velox - Tracking Instrument Calibrations (13:22-14:51, published 2020) |
| 3 | 0.782 | vector |  | Maintaining Instruments (Configuration > Test Configuration) |
| 4 | 0.805 | vector+keyword | yes | Video transcript: [WEBINAR] CCLAS EL Velox - Tracking Instrument Calibrations (7:29-8:54, published 2020) |
| 5 | 0.783 | vector+keyword | yes | Video transcript: [WEBINAR] CCLAS EL Velox - Tracking Instrument Calibrations (0:00-1:47, published 2020) |
| 6 | 0.72 | keyword |  | CCLAS Brochure, page 2 |

## vid-08 [video+docs] rank 1

**Q:** How do I record laboratory maintenance?

Queries: `How do I record laboratory maintenance?` / `record laboratory maintenance in CCLAS` / `CCLAS maintenance recording process` / `CCLAS user manual`

Gate score: 0.827

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.827 | vector | yes | Audit a laboratory maintenance event by maintenance type (Operations > Routine Laboratory Maintenance > Recording and Viewing Historical Laboratory Maintenance) |
| 2 | 0.799 | vector | yes | Video transcript: CCLAS EL Velox - Tracking Laboratory Maintenance (3:31-5:16, published 2020) |
| 3 | 0.742 | vector | yes | Video transcript: CCLAS EL Velox - Tracking Laboratory Maintenance (8:39-10:30, published 2020) |
| 4 | 0.771 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 5 | 0.824 | vector | yes | Audit a laboratory maintenance event by schedule (Operations > Routine Laboratory Maintenance > Recording and Viewing Historical Laboratory Maintenance) |
| 6 | 0.783 | vector |  | LABMAINTENANCE—LabmaintAuditEdit Form (Screens—CCLAS 2 > LABMAINTENANCE) |

## oos-01 [out-of-scope] OOS

**Q:** How much does a CCLAS licence cost?

Queries: `How much does a CCLAS licence cost?` / `CCLAS licence cost` / `CCLAS pricing` / `CCLAS licensing fees`

Gate score: 0.699

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.699 | vector |  | LICENCE—Licence Form (Screens—CCLAS 2 > LICENCE) |
| 2 | 0.677 | vector |  | CONFIG—PriceSaveAs Form (Screens—CCLAS 2 > CONFIG) |
| 3 | 0.699 | vector+keyword |  | Logging In To a Laboratory (Operations > General Operations) |
| 4 | 0.675 | vector |  | CCLAS Brochure, page 9 |
| 5 | 0.698 | vector+keyword |  | Managing CCLAS EL Licences (Configuration > Environment and Connection Setup) |
| 6 | 0.674 | vector |  | CONFIG—PriceEdit Form (Screens—CCLAS 2 > CONFIG) |

## oos-02 [out-of-scope] OOS

**Q:** How do I install AssayNet?

Queries: `How do I install AssayNet?` / `What is CCLAS` / `How do I get help with CCLAS` / `How do I install AssayNet`

Gate score: 0.63

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.609 | vector+keyword |  | Update the Licence Application (CCLAS EL Installation Guides) |
| 2 | 0.762 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 3 | 0.787 | vector+keyword |  | Getting Help for CCLAS EL |
| 4 | 0.63 | vector |  | Maintain client quotes (Configuration > Registration Configuration > Maintaining Clients) |
| 5 | 0.743 | vector |  | What is CCLAS EL |
| 6 | 0.785 | vector+keyword |  | Getting Help for CCLAS EL |

## oos-03 [out-of-scope] OOS

**Q:** How do I create a block model in Datamine Studio RM?

Queries: `How do I create a block model in Datamine Studio RM?` / `block model` / `Datamine Studio RM` / `Datamine Studio RM tutorial`

Gate score: 0.652

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.652 | vector |  | Place Grouping Tags on the Spreadsheet (Configuration > Reporting Configuration > Configuring Reports > Job Paperwork Templates) |
| 2 | 0.631 | vector |  | PROFILE—ProfJobSchemeEditANA Form (Screens—CCLAS 2 > PROFILE) |
| 3 | 0.656 | vector |  | Datamine LIMS Compliance with ISO/IEC 17025:2017 – Clause 7.11.2 (LIMS Compliance) |
| 4 | 0.644 | vector+keyword |  | Configure the test environment (Knowledge Base > Knowledge Base—Tutorials) |
| 5 | 0.642 | vector |  | Communicating with Datamine Support to Report a Problem (Knowledge Base > Knowledge Base—Videos > Frequently Asked Questions) |
| 6 | 0.626 | vector |  | PROCREG_SCHEME Table (Appendices > Appendix—Database Schema) |

## oos-04 [out-of-scope] OOS

**Q:** What is the capital of France?

Queries: `What is the capital of France?` / `CCLAS` / `capital of France` / `France`

Gate score: 0.548

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.548 | vector |  | CLIENT—ClientContactEdit Form (Screens—CCLAS 2 > CLIENT) |
| 2 | 0.759 | vector |  | Configuring the CCLAS Application (Configuration > Application Configuration) |
| 3 | 0.583 | vector |  | Video transcript: Datamine' Laboratory Suite with subtitles in French (2:54-3:15, published 2024) |
| 4 | 0.524 | vector |  | Video transcript: Dion Borg - CCLAS General Manager (0:00-1:33, published 2020) |
| 5 | 0.752 | vector |  | What is CCLAS EL |
| 6 | 0.516 | vector |  | Video transcript: CCLAS EL Velox - Consumables (0:02-1:51, published 2020) |

## oos-05 [out-of-scope] OOS

**Q:** Who is the CEO of Datamine?

Queries: `Who is the CEO of Datamine?` / `Datamine CEO` / `Datamine leadership` / `Datamine executive team`

Gate score: 0.647

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.647 | vector |  | Video transcript: Introduction to Datamine's Laboratory Advisory Services (4:45-6:29, published 2024) |
| 2 | 0.626 | vector |  | Video transcript: CCLAS EL Velox - Consumables (1:45-3:26, published 2020) |
| 3 | 0.65 | vector |  | Video transcript: Introduction to Datamine's Laboratory Advisory Services (1:33-3:14, published 2024) |
| 4 | 0.635 | vector+keyword |  | Getting Help for CCLAS EL |
| 5 | 0.611 | vector |  | Video transcript: Introduction to Datamine's Laboratory Advisory Services (0:05-1:38, published 2024) |
| 6 | 0.626 | vector+keyword |  | Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (1:39-3:24, published 2020) |

## oos-06 [out-of-scope] OOS

**Q:** How do I set up a drillhole database in Datamine Fusion?

Queries: `How do I set up a drillhole database in Datamine Fusion?` / `Datamine Fusion drillhole database setup` / `Datamine Fusion database creation` / `Datamine Fusion user guide`

Gate score: 0.679

| # | score | via | expected | source |
|---|---|---|---|---|
| 1 | 0.644 | vector+keyword |  | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (30:18-31:50, published 2023) |
| 2 | 0.654 | vector+keyword |  | CCLAS EL and Fusion Integration (Knowledge Base > Knowledge Base—Videos > Webinars) |
| 3 | 0.663 | vector+keyword |  | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (2:57-4:23, published 2023) |
| 4 | 0.679 | vector |  | Communicating with Datamine Support to Report a Problem (Knowledge Base > Knowledge Base—Videos > Frequently Asked Questions) |
| 5 | 0.623 | vector+keyword |  | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (1:31-3:02, published 2023) |
| 6 | 0.624 | vector+keyword |  | Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela Datamine (0:07-1:37, published 2023) |
