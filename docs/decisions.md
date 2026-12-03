# Decisions — ExpenseFlow

## Decision 1 — Choosing Flask as the Backend Framework

- **Chose:** Python with Flask as the backend framework.
- **Rejected:** Django and other larger backend frameworks.
- **Why:** Flask provided the flexibility to build the application incrementally. It allowed me to understand routing, authentication, database integration and business logic without introducing unnecessary framework complexity. It was suitable for the size and requirements of ExpenseFlow.

## Decision 2 — Choosing MySQL-Compatible Relational Database Storage

- **Chose:** MySQL-compatible relational database storage using SQLAlchemy.
- **Rejected:** MongoDB and other NoSQL database solutions.
- **Why:** ExpenseFlow contains related entities such as users, expense reports, expense items, approvers and payment records. A relational database was appropriate because these entities require structured relationships, consistency and reliable record management.

## Decision 3 — Using a Single Flask Application

- **Chose:** A single Flask application containing the Employee, Approver and Finance modules.
- **Rejected:** Developing separate applications or independent microservices for each role.
- **Why:** All three roles operate on the same expense reimbursement workflow and share the same database. A single application simplified communication, authentication, deployment and maintenance. Separate services would have introduced unnecessary complexity for the project's current requirements.

## Decision 4 — Choosing Server-Side Rendering for the Frontend

- **Chose:** HTML, CSS and Jinja templates integrated with Flask.
- **Rejected:** A separate React or Angular frontend.
- **Why:** The application primarily consists of dashboards, forms, tables and workflow-related pages. Flask's Jinja templating provided sufficient functionality without requiring a separate frontend build system or API layer.

## Decision 5 — Separating Receipt Storage from Database Records

- **Chose:** Supabase Storage for uploaded receipt files, with receipt references maintained in the application database.
- **Rejected:** Storing uploaded receipt files directly in the database or relying on the local application filesystem.
- **Why:** Receipt files and structured application records have different storage requirements. Separating file storage reduces database overhead and avoids depending on the temporary filesystem of the hosting environment. A private bucket and signed URLs also provide controlled receipt access.

## Decision 6 — Choosing Cloud Hosting and a Persistent Cloud Database

- **Chose:** Render for application hosting and TiDB Cloud for the production database.
- **Rejected:** Running the application exclusively on the local computer or relying on a local MySQL database for the live application.
- **Why:** The application needed to be accessible through a public URL and usable from different computers. Cloud hosting and a persistent cloud database allow the application and its data to remain available independently of the development computer.

The application was connected to TiDB Cloud using environment-based database configuration and SSL. Flask-Migrate and Alembic were used to apply the existing database migrations to the cloud database.

## Decision 7 — Reconsidering the Receipt Storage Approach

- **Chose:** Initially, receipt handling was implemented using the application's local file storage approach. Later, it was changed to Supabase Storage.
- **Rejected:** Continuing to rely on local application storage for permanent receipt files.
- **Why:** During deployment planning, it became clear that the hosting environment's local filesystem should not be treated as permanent storage for uploaded receipts. Files needed to remain accessible independently of application restarts and deployments.

