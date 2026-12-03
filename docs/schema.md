# Schema — ExpenseFlow

## 1. Table-by-Table Structure

ExpenseFlow uses a relational database with seven application tables. Each table represents a specific entity or activity in the expense reimbursement workflow.

### 1.1 Users Table (`users`)

**Purpose:** Stores the details of all registered users, including Employees, Approvers and Finance personnel.

| Column | Data Type | Constraints / Default |
|---|---|---|
| id | Integer | Primary Key |
| name | String(100) | NOT NULL |
| email | String(120) | UNIQUE, NOT NULL |
| password_hash | String(255) | NOT NULL |
| role | String(20) | NOT NULL, default = employee |
| created_at | DateTime | Default = utc_now |

**Important points:**
- Every user has a unique ID.
- Email addresses cannot be duplicated.
- Passwords are stored as secure password hashes, not plain text.
- The role field distinguishes employees, approvers and finance users.
- The default role for a newly created user is employee.

### 1.2 Expense Reports Table (`expense_reports`)

**Purpose:** Stores the main expense reimbursement reports created by employees.

| Column | Data Type | Constraints / Default |
|---|---|---|
| id | Integer | Primary Key |
| owner_id | Integer | Foreign Key → users.id, NOT NULL |
| title | String(200) | NOT NULL |
| start_date | Date | NOT NULL |
| end_date | Date | NOT NULL |
| status | String(30) | NOT NULL, default = draft |
| total_amount | Numeric(12,2) | NOT NULL, default = 0 |
| created_at | DateTime | Default = utc_now |
| updated_at | DateTime | Default = utc_now, updated on modification |
| submitted_at | DateTime | Nullable |
| approved_at | DateTime | Nullable |
| forwarded_to_finance_at | DateTime | Nullable |
| forwarded_by_id | Integer | Foreign Key → users.id, Nullable |
| paid_at | DateTime | Nullable |
| paid_by_id | Integer | Foreign Key → users.id, Nullable |
| payment_reference | String(120) | Nullable |
| payment_remarks | Text | Nullable |
| archived_at | DateTime | Nullable |

**Important points:**
- `owner_id` identifies the employee who created the report.
- `status` tracks the reimbursement workflow.
- `total_amount` stores the calculated report total.
- `forwarded_by_id` identifies the user who forwarded the report to Finance.
- `paid_by_id` identifies the finance user who recorded the payment.
- Payment reference and remarks provide payment-related information.
- `archived_at` supports report archiving without immediately deleting the record.

### 1.3 Expense Items Table (`expense_items`)

**Purpose:** Stores individual expenses belonging to an expense report.

| Column | Data Type | Constraints / Default |
|---|---|---|
| id | Integer | Primary Key |
| report_id | Integer | Foreign Key → expense_reports.id, NOT NULL |
| expense_date | Date | NOT NULL |
| amount | Numeric(12,2) | NOT NULL |
| category | String(100) | NOT NULL |
| description | Text | Nullable |
| receipt_path | String(255) | Nullable |
| created_at | DateTime | Default = utc_now |

**Important points:**
- Each expense item belongs to one report.
- The amount uses Numeric(12,2) to support monetary values with two decimal places.
- The category identifies the type of expense.
- `receipt_path` stores the reference to the uploaded receipt in external storage.

### 1.4 Report Approvers Table (`report_approvers`)

**Purpose:** Connects expense reports with their assigned approvers.

| Column | Data Type | Constraints / Default |
|---|---|---|
| id | Integer | Primary Key |
| report_id | Integer | Foreign Key → expense_reports.id, NOT NULL |
| approver_id | Integer | Foreign Key → users.id, NOT NULL |
| assigned_at | DateTime | Default = utc_now |

**Important points:**
- This is an association table.
- It connects reports with users who have the approver role.
- A unique constraint on `(report_id, approver_id)` prevents the same approver from being assigned to the same report more than once.

### 1.5 Report History Table (`report_history`)

**Purpose:** Maintains a record of report status changes and workflow events.

| Column | Data Type | Constraints / Default |
|---|---|---|
| id | Integer | Primary Key |
| report_id | Integer | Foreign Key → expense_reports.id, NOT NULL |
| actor_id | Integer | Foreign Key → users.id, NOT NULL |
| old_status | String(30) | Nullable |
| new_status | String(30) | Nullable |
| reason | Text | Nullable |
| created_at | DateTime | Default = utc_now |

**Important points:**
- `actor_id` identifies the user who performed the action.
- `old_status` and `new_status` record status transitions.
- `reason` can store an explanation, such as a rejection reason.
- This table supports the report history timeline.

### 1.6 Report Comments Table (`report_comments`)

**Purpose:** Stores discussions and comments associated with expense reports.

| Column | Data Type | Constraints / Default |
|---|---|---|
| id | Integer | Primary Key |
| report_id | Integer | Foreign Key → expense_reports.id, NOT NULL |
| user_id | Integer | Foreign Key → users.id, NOT NULL |
| comment | Text | NOT NULL |
| created_at | DateTime | Default = utc_now |

**Important points:**
- Multiple users can participate in discussions on a report.
- Each comment is associated with a report and its author.
- The timestamp records when the comment was created.

### 1.7 Report Alerts Table (`report_alerts`)

**Purpose:** Stores alerts associated with reports assigned to approvers.

| Column | Data Type | Constraints / Default |
|---|---|---|
| id | Integer | Primary Key |
| report_id | Integer | Foreign Key → expense_reports.id, NOT NULL |
| approver_id | Integer | Foreign Key → users.id, NOT NULL |
| dismissed_at | DateTime | Nullable |
| reappears_at | DateTime | Nullable |

**Important points:**
- Alerts are associated with both a report and an approver.
- `dismissed_at` records when an alert was dismissed.
- `reappears_at` stores when a dismissed alert can become visible again.
- A unique constraint on `(report_id, approver_id)` prevents duplicate alert records for the same report and approver.

### 1.8 Alembic Version Table (`alembic_version`)

This is a migration-management table rather than an application business table.

It stores the current migration revision so Flask-Migrate and Alembic can determine which database changes have already been applied.

---

## 2. Database Relationships

ExpenseFlow uses one-to-many and many-to-many relationships.

### 2.1 One-to-Many Relationships

**A. User → ExpenseReport (Owner)**

One employee can create multiple expense reports, but each report has one owner.

`User (1) → (Many) ExpenseReport`

Implemented through `ExpenseReport.owner_id`.

**B. ExpenseReport → ExpenseItem**

One report can contain multiple expense items, but each item belongs to one report.

`ExpenseReport (1) → (Many) ExpenseItem`

Implemented through `ExpenseItem.report_id`.

**C. ExpenseReport → ReportHistory**

One report can have multiple history records.

**D. ExpenseReport → ReportComment**

One report can contain multiple comments.

**E. ExpenseReport → ReportAlert**

One report can have multiple alerts, associated with different approvers.

**F. User → ReportHistory**

One user can perform multiple actions recorded in the report history.

**G. User → ReportComment**

One user can create multiple comments.

**H. User → ExpenseReport (Finance)**

One finance user can forward multiple reports and record payments for multiple reports.

These relationships are implemented through `forwarded_by_id` and `paid_by_id`.

### 2.2 Many-to-Many Relationships

**A. ExpenseReport ↔ User (Approver)**

An expense report can be assigned to multiple approvers, and an approver can be assigned to multiple reports.

This relationship is implemented using the `report_approvers` association table.

`ExpenseReport ↔ ReportApprover ↔ User`

**B. ExpenseReport ↔ User (Comments)**

A report can have comments from multiple users, and a user can comment on multiple reports.

This is implemented through the `report_comments` table.

**Important distinction:** The `report_comments` table is not declared as an SQLAlchemy `secondary` many-to-many relationship. It is an association/entity table that also stores the comment text and timestamp.

Similarly, `report_history` connects reports and users while storing additional event information.

---

## 3. Database Constraints and Application-Level Validation

I divided validation responsibilities between the database and Flask application.

### 3.1 Database-Level Constraints

The following constraints are explicitly defined in the SQLAlchemy models:

| Constraint | Implementation | Purpose |
|---|---|---|
| Primary Key | `primary_key=True` | Uniquely identifies each record |
| Foreign Key | `db.ForeignKey()` | Maintains relationships between tables |
| NOT NULL | `nullable=False` | Prevents missing required values |
| UNIQUE | `unique=True` on email | Prevents duplicate user email addresses |
| Composite UNIQUE | ReportApprover | Prevents duplicate report-approver assignments |
| Composite UNIQUE | ReportAlert | Prevents duplicate report-approver alert records |

The database also uses appropriate data types such as Integer, String, Date, DateTime, Numeric and Text.

### 3.2 Application-Level Validation

Some rules depend on the reimbursement workflow and are therefore enforced by the Flask backend.

Examples include:

1. Expense amounts must be positive.
2. Expense dates must fall within the report period.
3. Employees can only modify their own reports.
4. Expense items can only be changed while a report is in Draft status.
5. Only assigned approvers can review their reports.
6. Only users with the appropriate role can access Approver and Finance functionality.
7. Report status transitions must follow the reimbursement workflow.
8. Finance payment processing requires the report to be in the appropriate workflow state.

### 3.3 Why Divide the Responsibility?

The database protects the structural integrity of records, while the Flask application handles business-specific decisions.

For example, a foreign key can ensure that an expense item references an existing report. However, checking whether that report is still in Draft status requires application-level logic.

This approach keeps the database responsible for data consistency and the application responsible for business rules and authorization.

---

## 4. Deliberate Denormalisation

One deliberate denormalisation choice is the `total_amount` field in the `expense_reports` table.

The total could be calculated every time by adding all the amounts in the associated `expense_items` records.

However, ExpenseFlow stores the calculated total directly in the parent report.

**Why did I choose this?**

- It simplifies dashboard calculations.
- It makes report totals readily available.
- It reduces repeated aggregation of expense items.
- It makes it easier to display totals in Employee, Approver and Finance modules.

The `update_total()` method recalculates the total using the expense items:

`total_amount = sum(item.amount for item in items)`

The backend updates this value when expense items are added, edited or deleted.

The trade-off is that the application must maintain consistency between the expense items and the stored report total.

---

## 5. What Would Break First at 100 Times the Data?

If ExpenseFlow grew to 100 times its current data volume, the first concern would likely be database query performance and application response times.

### A. Dashboard Queries

Employee, Approver and Finance dashboards retrieve reports based on ownership, status and assignments.

As the number of records increases, these queries may become slower.

**Improvement:** Add appropriate indexes after examining query execution plans and frequently used filters.

### B. Report History and Comments

Large reports may accumulate many history records and comments.

Loading all records at once could increase response time.

**Improvement:** Introduce pagination and selective loading.

### C. Aggregation and Dashboard Statistics

Calculating report counts and monetary totals across a much larger dataset could become expensive.

**Improvement:** Optimize aggregation queries and consider caching frequently requested statistics.

### D. Concurrent Database Operations

More employees, approvers and finance users would generate simultaneous database requests.

**Improvement:** Monitor database connections, optimize connection pooling and reduce unnecessary transactions.

### E. Receipt Storage

A larger number of uploaded receipts would increase external storage usage and access requests.

**Improvement:** Monitor storage capacity, upload limits and signed URL generation.

### F. Workflow Reliability

More users and reports would increase the number of possible concurrent workflow operations.

**Improvement:** Add comprehensive automated tests and stronger concurrency handling for sensitive status and payment updates.

---

## 6. Overall Schema Design Summary

The ExpenseFlow database is designed around seven main application entities: users, expense reports, expense items, approver assignments, report history, comments and alerts.

The design uses primary keys, foreign keys, uniqueness constraints and required-field constraints to maintain relational integrity.

One-to-many relationships represent ownership and report-related records, while association tables support the assignment of multiple approvers to reports.

The report total is deliberately stored in the parent report as a calculated summary value.

The Flask backend handles business-specific validation, access control and reimbursement workflow rules.

This design provides a structured foundation for the Employee, Approver and Finance modules while leaving room for future improvements in indexing, query optimization, scalability and automated testing.