# Architecture and System Design — ExpenseFlow

## 1. What are the moving pieces, and how do they communicate with each other?

ExpenseFlow follows a client-server architecture. It is a web-based application built using Python Flask, with a cloud-hosted relational database and separate cloud storage for uploaded receipts.

The system consists of the following major components:

### 1.1 Frontend

The frontend is responsible for the user interface and interaction.

It uses:
- HTML for page structure.
- CSS for styling and layout.
- Jinja templates for dynamically displaying information received from the Flask backend.

Different dashboards and pages are displayed depending on the logged-in user's role.

The three main roles are Employee, Approver and Finance.

### 1.2 Backend

The backend is developed using Python and Flask.

It handles:
- User registration and authentication.
- Role-based access control.
- Expense report creation and management.
- Expense item management.
- Report submission and approval.
- Comments and report history.
- Finance payment processing.
- Receipt upload and access management.

Flask routes receive requests from the frontend, execute the required business logic, communicate with the database and return the appropriate response.

Flask-Login manages user authentication and sessions, while Flask-WTF is used for form handling and validation.

### 1.3 Database

ExpenseFlow uses TiDB Cloud, which is compatible with MySQL.

SQLAlchemy is used as the Object Relational Mapper (ORM), allowing the backend to interact with database tables using Python models.

The database stores:
- User accounts and their roles.
- Expense reports.
- Individual expense items.
- Report approver assignments.
- Report comments.
- Report history.
- Report alerts.
- Finance payment information.

Database migrations are managed using Flask-Migrate and Alembic.

### 1.4 Cloud File Storage

Supabase Storage is used for storing expense receipt files.

The application does not depend on its local filesystem for permanent receipt storage.

When a user uploads a receipt, the backend validates the file and uploads it to a private Supabase Storage bucket. Authorized users can access receipts through time-limited signed URLs.

### 1.5 Hosting and Version Control

The application is deployed on Render.

Gunicorn is used as the production WSGI server to run the Flask application.

Git and GitHub are used for version control. Changes are committed to the GitHub repository, and the connected Render service can deploy the updated application from the repository.

### Communication between components

The overall communication flow is:

1. The user interacts with the application through a web browser.
2. The browser sends HTTP requests to the Flask backend hosted on Render.
3. Flask processes the request and applies authentication, authorization and business rules.
4. SQLAlchemy communicates with TiDB Cloud when database operations are required.
5. For receipt operations, Flask communicates with Supabase Storage.
6. Flask returns an HTML page or redirect response to the browser.

---

## 2. Where does each piece run?

The application is divided between the user's browser and cloud-hosted services.

| Component | Where it runs | Responsibility |
|---|---|---|
| Frontend | User's web browser | Displays pages and accepts user input |
| Flask backend | Render | Handles application logic and HTTP requests |
| Gunicorn | Render | Runs the Flask application in production |
| Database | TiDB Cloud | Stores accounts, reports, expenses and workflow records |
| Receipt storage | Supabase Cloud | Stores uploaded receipt files |
| Source code | GitHub | Maintains project code and version history |
| Development environment | Local Windows computer using VS Code | Used for development, debugging and testing |

The important design decision is that the application does not depend on my personal computer to remain online.

Once deployed, the frontend communicates with the cloud-hosted backend, which connects to the cloud database and storage service.

This allows the application to be accessed from different computers and browsers using the same live URL.

---

## 3. What is the request path for one representative user action, end to end?

A representative example is an employee submitting an expense report for approval.

### Step 1: Employee logs in

The employee opens the ExpenseFlow website and enters their email address and password.

The login request is sent to the Flask backend on Render.

Flask verifies the user's credentials against the users table in TiDB Cloud. After successful authentication, Flask-Login maintains the user's authenticated session.

### Step 2: Employee creates an expense report

The employee opens the dashboard and selects the option to create a new expense report.

The browser sends the report information to the Flask backend.

The backend validates the submitted information and creates a new ExpenseReport record in TiDB Cloud.

The report is initially assigned the Draft status.

### Step 3: Employee adds expense items

The employee adds individual expenses to the report.

For each expense item, the backend validates the amount, category, description and date.

It also checks that the expense date falls within the report period and that the amount is positive.

The expense item is then stored in the expense_items table.

The report total is recalculated by the backend.

### Step 4: Employee submits the report

When the employee selects Submit Report, the backend checks that the report belongs to the logged-in employee and is eligible for submission.

The report status changes from Draft to Submitted.

The application also uses its approver assignment and report workflow functionality to make the report available for review.

### Step 5: Approver reviews the report

The approver logs in using their own account.

The backend identifies the user's role and displays the appropriate Approver dashboard.

The approver can view reports assigned to them, inspect expense items and review the submitted information.

The approver can approve or reject the report.

The resulting status and relevant workflow information are stored in TiDB Cloud.

### Step 6: Finance processes the approved report

After approval, the report becomes available for the Finance workflow.

A Finance user logs in and accesses the Finance dashboard.

The finance user reviews the approved report and processes the reimbursement.

The payment information and final status are recorded in the database.

### Step 7: Employee views the final result

The employee can log in again and view the updated report status.

The final payment status, such as Paid, can be viewed through the application.

Because the information is stored in TiDB Cloud, it remains available even when the user logs in from another computer.

### Request flow diagram

```text
             USER / BROWSER
                   |
                   | HTTP Request
                   v
          RENDER - GUNICORN
                   |
                   v
             FLASK BACKEND
                   |
          Authentication and
           Business Validation
                   |
             +-----+------+
             |            |
             v            v
       TiDB CLOUD    SUPABASE STORAGE
       Database      Receipt Files
             |            |
             +-----+------+
                   |
                   v
           Flask Response
                   |
                   v
             USER / BROWSER
```

---

## 4. What did you decide not to build, and why?

During development, I focused on building a functional expense reimbursement workflow rather than introducing unnecessary complexity.

Some features were deliberately kept outside the initial project scope.

### 4.1 No separate mobile application

I decided not to build separate Android or iOS applications.

Instead, ExpenseFlow is accessible through a web browser. This reduced development time and allowed the same application to be accessed from different devices.

### 4.2 No microservices architecture

I did not divide the application into multiple independently deployed services.

A Flask application was sufficient for the current project requirements.

A microservices architecture would introduce additional deployment, communication and maintenance complexity without providing enough benefit for this project.

### 4.3 No direct bank payment integration

The Finance module supports reimbursement processing and payment status tracking.

However, the application does not directly connect to banking systems or automatically transfer money to employees.

Actual financial transfers are outside the current project scope. Finance users update the payment status through the application.

### 4.4 No public receipt storage

I decided against storing receipts in a publicly accessible storage bucket.

Instead, Supabase Storage uses a private bucket, with access provided through signed URLs.

This provides better control over access to uploaded financial documents.

### 4.5 No separate frontend framework

I did not introduce a separate React or Angular frontend.

Flask with Jinja templates, HTML and CSS was sufficient for the required dashboards, forms and workflows.

This kept the application architecture simpler and allowed the frontend and backend to be developed together.

### 4.6 No automatic deployment of database schema changes without review

Database changes are managed through Flask-Migrate and Alembic migrations.

This provides a controlled way to update the database structure rather than relying on uncontrolled changes to production tables.

---

## 5. Overall Architecture Summary

ExpenseFlow uses a cloud-hosted client-server architecture with a Flask backend, a MySQL-compatible TiDB Cloud database and Supabase Storage for receipt management.

The frontend communicates with the backend through HTTP requests. The backend manages authentication, role-based permissions, expense workflows and database operations.

The application supports three major roles:

- Employee: Creates and submits expense reports.
- Approver: Reviews, approves or rejects reports.
- Finance: Processes approved reports and records reimbursement status.

The architecture was selected to keep the application manageable, maintainable and accessible through a public web link.

By separating application hosting, database storage and receipt storage, the system can continue operating independently of the local development computer.