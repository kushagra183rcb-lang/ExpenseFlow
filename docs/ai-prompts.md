# \#AI Prompts and Usage

# 

# AI was used throughout the development of ExpenseFlow as a development assistant for planning, implementation, debugging, database configuration, deployment and documentation.

# 

# The development process was interactive. I provided the project requirements, shared code and error messages, followed the suggested steps, tested the results and requested corrections whenever something did not work as expected.

# 

# The following prompts represent the major stages of AI assistance, in approximately the order they were used.

# 

# \---

# 

# \## 1. Project Planning and Architecture

# 

# \*\*What I was trying to achieve:\*\*  

# Understand the requirements of the expense reimbursement system and decide how to structure the application.

# 

# \*\*Prompt:\*\*

# 

# "Help me build an Expense Reimbursement Management System for a mid-sized company. I want to use Python, Flask and MySQL. Explain the architecture, modules, database tables, user roles and complete development workflow. Guide me step by step."

# 

# \*\*What I got:\*\*

# 

# \- A proposed Flask application architecture.

# \- Database entities for users, expense reports and expense items.

# \- Employee, Approver and Finance roles.

# \- A proposed expense approval and payment workflow.

# \- A suggested project folder structure.

# 

# \*\*What I corrected:\*\*

# 

# I refined the requirements to include report history, comments, approver assignments, finance payment tracking and receipt management. I also asked for implementation in manageable steps rather than generating the entire application at once.

# 

# \---

# 

# \## 2. Development Environment and Flask Setup

# 

# \*\*What I was trying to achieve:\*\*  

# Set up Python, VS Code, Flask, MySQL and the required dependencies.

# 

# \*\*Prompt:\*\*

# 

# "Help me configure Python and Flask in VS Code on Windows. Give me the exact commands to create a virtual environment, install dependencies, configure MySQL and run the application."

# 

# \*\*What I got:\*\*

# 

# \- Virtual environment setup instructions.

# \- Flask installation commands.

# \- Database configuration guidance.

# \- Instructions for running the application locally.

# 

# \*\*What I corrected:\*\*

# 

# Some environment setup steps were initially confusing. I requested individual instructions, executed each command and shared terminal output before proceeding. I also installed Python 3.12.10 for the project environment.

# 

# \---

# 

# \## 3. Flask Backend Development

# 

# \*\*What I was trying to achieve:\*\*  

# Implement the main application functionality and business logic.

# 

# \*\*Prompt:\*\*

# 

# "Help me implement the employee expense report functionality in Flask, including creating reports, adding expense items, editing and deleting items, validating dates and calculating report totals."

# 

# \*\*What I got:\*\*

# 

# \- SQLAlchemy model guidance.

# \- Flask routes and form validation.

# \- Employee dashboard and report details functionality.

# \- Expense item management.

# \- Server-side validation and total recalculation.

# 

# \*\*What I corrected:\*\*

# 

# I tested each feature manually and requested changes whenever routes, templates or form behaviour did not match the intended workflow. I also ensured that employees could only modify their own draft reports.

# 

# \---

# 

# \## 4. Git and GitHub Integration

# 

# \*\*What I was trying to achieve:\*\*  

# Maintain version control and publish the project to GitHub.

# 

# \*\*Prompt:\*\*

# 

# "Teach me the complete Git and GitHub workflow for this project. Explain init, add, commit, push, pull, branches and how to maintain incremental commits."

# 

# \*\*What I got:\*\*

# 

# \- Git repository initialization.

# \- Staging and committing changes.

# \- Connecting the local repository to GitHub.

# \- Pushing changes to the main branch.

# \- Guidance on maintaining meaningful commit messages.

# 

# \*\*What I corrected:\*\*

# 

# I initially needed clarification about the difference between push and pull. I practised the workflow with a smaller project before applying it to ExpenseFlow. I also adopted incremental commits instead of committing all changes together.

# 

# \---

# 

# \## 5. Debugging and Feature Improvements

# 

# \*\*What I was trying to achieve:\*\*  

# Identify and fix problems during development.

# 

# \*\*Prompt:\*\*

# 

# "I will share my Flask code and error messages. Explain the problem, identify the cause and guide me through the correction without unnecessarily changing the existing application structure."

# 

# \*\*What I got:\*\*

# 

# \- Explanations of Python and Flask errors.

# \- Suggested corrections to routes, templates and database operations.

# \- Guidance on authentication, role-based routing and flash messages.

# 

# \*\*What I corrected:\*\*

# 

# I did not accept every suggested change blindly. I compared the suggestions with the existing code, tested the changes locally and requested revisions whenever they introduced unexpected behaviour.

# 

# \---

# 

# \## 6. Cloud Receipt Storage Integration

# 

# \*\*What I was trying to achieve:\*\*  

# Allow expense receipts to be stored online rather than relying on the local application filesystem.

# 

# \*\*Prompt:\*\*

# 

# "Help me integrate Supabase Storage with my Flask expense reimbursement application. Receipts should be uploaded securely, stored in a private bucket and accessible only to authorized users."

# 

# \*\*What I got:\*\*

# 

# \- Supabase project and private bucket configuration guidance.

# \- Flask integration using the Supabase Python library.

# \- Receipt upload and deletion functionality.

# \- Signed URL generation for viewing receipts.

# \- File validation guidance.

# 

# \*\*What I corrected:\*\*

# 

# I tested receipt uploads and viewing locally. I also checked file type and size validation and ensured that receipt access was restricted to authorized users.

# 

# \---

# 

# \## 7. Cloud Database and Deployment

# 

# \*\*What I was trying to achieve:\*\*  

# Deploy ExpenseFlow publicly and connect it to a persistent cloud database.

# 

# \*\*Prompt:\*\*

# 

# "Help me deploy my Flask and MySQL application using Render and TiDB Cloud. Explain the environment variables, database connection, SSL configuration, migrations and deployment process step by step."

# 

# \*\*What I got:\*\*

# 

# \- Render deployment instructions.

# \- Gunicorn configuration.

# \- TiDB Cloud database setup.

# \- Environment variable configuration.

# \- Database migration instructions using Flask-Migrate.

# 

# \*\*What I corrected:\*\*

# 

# The first live login attempt failed because the cloud database did not contain the application tables. Initially, the local migration status and cloud migration status were not clearly distinguished. I corrected this by temporarily configuring the terminal to connect to TiDB, verifying the connection and running `flask db upgrade` against the cloud database.

# 

# Both migrations were then successfully applied.

# 

# \---

# 

# \## 8. Production Testing and Role Configuration

# 

# \*\*What I was trying to achieve:\*\*  

# Verify that all three roles worked correctly on the deployed application.

# 

# \*\*Prompt:\*\*

# 

# "Help me test the complete Employee, Approver and Finance workflow on the live ExpenseFlow website. Guide me through registration, report submission, approval, rejection and payment processing."

# 

# \*\*What I got:\*\*

# 

# \- A step-by-step testing sequence.

# \- Guidance for creating cloud accounts.

# \- SQL commands for assigning Employee, Approver and Finance roles.

# \- Instructions for testing report approval and payment processing.

# 

# \*\*What I corrected:\*\*

# 

# Initially, existing local accounts were not available in the cloud database. I registered new online accounts and assigned the required roles directly in TiDB.

# 

# One suggested Finance email address was incorrect because it did not match the actual registered email. The query returned an empty result. I checked the database records and corrected the email address before updating the role.

# 

# \---

# 

# \## 9. Documentation and Final Submission

# 

# \*\*What I was trying to achieve:\*\*  

# Prepare the project documentation and submission material.

# 

# \*\*Prompt:\*\*

# 

# "Help me prepare a professional project submission document containing the GitHub repository, live application link, technology stack, demo credentials, goal checklist, AI prompts and future improvements."

# 

# \*\*What I got:\*\*

# 

# \- A structured submission document.

# \- Technology stack explanations.

# \- Reviewer instructions.

# \- Testing and future-improvement sections.

# 

# \*\*What I corrected:\*\*

# 

# I reviewed the suggested content against the actual implemented features and testing results. I also identified information that needed to be filled in manually, such as actual demo passwords and development time.

# 

# \---

# 

# \## 10. Example of an Incorrect AI Suggestion and Its Correction

# 

# During cloud deployment, an initial explanation did not clearly distinguish between the local MySQL database and the newly created TiDB Cloud database.

# 

# \*\*What I asked:\*\*

# 

# "Why does the deployed ExpenseFlow application show an Internal Server Error when I try to log in?"

# 

# \*\*What I initially got:\*\*

# 

# The error was traced to a missing `users` table in the cloud database. However, the initial migration checks were not sufficiently explicit about which database the commands were targeting.

# 

# \*\*What I corrected:\*\*

# 

# I inspected the migration history, configured temporary environment variables in PowerShell to point to TiDB Cloud and executed the migration command against the cloud database.

# 

# The migration output confirmed that both database migrations had completed successfully. I then verified the application tables in TiDB Cloud and tested the live application again.

# 

# 

