# Plan — ExpenseFlow

## 1. How did you break the work into sessions?

I divided the development of ExpenseFlow into smaller sessions, with each session focusing on a particular part of the application.

Rather than trying to build the entire system at once, I followed an incremental development approach.

The work was divided into the following sessions:

**Session 1: Requirement Analysis and Planning**

I started by understanding the expense reimbursement workflow and identifying the three main user roles: Employee, Approver and Finance. I also planned the database structure and application architecture.

**Session 2: Development Environment and Project Setup**

I installed and configured Python, VS Code, Flask, MySQL and Git. I created the project structure and configured the virtual environment.

**Session 3: Database Models and Authentication**

I worked on the database models, user registration, login functionality and role-based access.

**Session 4: Employee Module**

I implemented the employee dashboard, expense report creation, report details and expense item management.

**Session 5: Approval Workflow**

I worked on approver assignments, report review, approval and rejection functionality, comments and report history.

**Session 6: Finance Module**

I implemented finance-related functionality, including approved report processing and payment tracking.

**Session 7: Receipt Management and Improvements**

I integrated receipt uploads and cloud storage using Supabase. I also worked on validation, error handling and other application improvements.

**Session 8: GitHub and Cloud Deployment**

I maintained the GitHub repository, configured Render, created the TiDB Cloud database and applied database migrations.

**Session 9: Live Testing and Final Verification**

I tested the deployed application using separate Employee, Approver and Finance accounts. I verified report submission, approval, payment processing and reimbursement status.

---

## 2. What order did you build in, and why that order?

I followed a dependency-based development order.

The application was built in the following sequence:

1. **Project setup:** The development environment and project structure were established first because all subsequent development depended on them.
2. **Database design:** The database models were created to define how users, expense reports, expense items and workflow records would be stored.
3. **Authentication:** Registration and login were implemented before role-specific functionality because the system needed to identify users and their permissions.
4. **Employee module:** Expense report creation and expense item management were implemented first because employees initiate the reimbursement process.
5. **Approver module:** Approval and rejection functionality was developed after report submission because approvers need submitted reports to review.
6. **Finance module:** Payment tracking was implemented after the approval workflow because only approved reports should proceed to finance processing.
7. **Receipt management:** Receipt upload and access functionality was integrated to support expense documentation.
8. **Deployment:** The application was deployed after the main functionality was implemented and tested locally.
9. **Production testing:** The complete workflow was tested on the live website.

This order helped me build the system around its actual business workflow. Each module depended on the functionality developed before it.

---

## 3. What did you estimate versus what did it actually take?

Initially, I expected the development process to be relatively straightforward because the application appeared to consist mainly of forms, dashboards and database operations.

However, the actual implementation required more work than expected.

| Activity | Initial expectation | Actual experience |
|---|---|---|
| Environment setup | Relatively quick | Required troubleshooting Python, Flask, MySQL and VS Code configuration |
| Database design | Straightforward | Required defining relationships between multiple entities |
| Authentication | Simple login and registration | Required role-based access and separate dashboards |
| Employee module | Basic CRUD operations | Required validation, ownership checks and total calculations |
| Approval workflow | Simple approve/reject functionality | Required report assignments, status transitions and history |
| Finance module | Basic payment status | Required integration with the existing report workflow |
| Receipt storage | Simple file upload | Required cloud storage integration and access control |
| Deployment | Upload application and obtain a link | Required cloud database configuration, environment variables, Gunicorn and migrations |
| Testing | Basic local testing | Required separate cloud accounts and end-to-end workflow verification |

The biggest difference between the initial expectation and actual effort was deployment and integration.

Getting the application to run locally was only one part of the work. Making it work reliably with cloud hosting, a persistent database and external file storage required additional configuration and debugging.

I did not maintain an exact session-by-session time log, so I have not assigned invented hours to individual activities.

---

## 4. What did you cut when you ran short?

As the deadline approached, I prioritised completing and verifying the core reimbursement workflow rather than adding more features.

The main priorities became:

- Employee registration and login.
- Expense report creation and management.
- Expense item validation and calculation.
- Approver assignment and approval/rejection.
- Finance payment processing.
- Persistent cloud database integration.
- Public deployment and live workflow testing.

Some improvements were deferred to keep the project manageable.

**Features and improvements deferred:**

1. A dedicated Android or iOS application.
2. Automated email and notification integrations.
3. Advanced analytics and reporting enhancements.
4. More extensive automated unit and integration testing.
5. Additional UI animations and visual refinements.
6. Direct integration with banking systems for automatic fund transfers.

These were not necessary for demonstrating the main reimbursement workflow.

I chose to prioritise a functioning, deployed application with three working user roles over a larger collection of incomplete features.

---

## 5. Overall Planning Approach

My overall approach was incremental development followed by integration and testing.

I first established the application foundation, then developed the Employee, Approver and Finance modules in dependency order.

After implementing the main functionality, I integrated cloud services, deployed the application and tested the complete reimbursement lifecycle.

One important lesson from this project was that development time should not be allocated only to writing code. Environment configuration, database migrations, deployment, debugging and production testing also require significant time.

The final priority was to deliver a working application that could be accessed through a public URL and used independently of my local development environment.