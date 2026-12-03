# \# ExpenseFlow — Project Submission

# 

# \## 1. Links

# 

# \*\*GitHub repository:\*\*  

# https://github.com/kushagra183rcb-lang/ExpenseFlow

# 

# \*\*Live application:\*\*  

# https://expenseflow-joil.onrender.com

# 

# \## 2. Notes for the reviewer

# 

# ExpenseFlow is a web-based employee expense reimbursement management system.

# 

# The application supports three roles:

# \- Employee: Creates expense reports, adds expense items and submits reports.

# \- Approver: Reviews submitted reports and approves or rejects them.

# \- Finance: Processes approved reports and updates payment status.

# 

# \*\*Important deployment note:\*\* The application is hosted on Render's free tier. The service may sleep after inactivity, so the first request may take some time to load.

# 

# The application uses cloud-hosted TiDB for persistent database storage and Supabase Storage for receipt uploads.

# 

# Please allow the initial page to load before concluding that the application is unavailable.

# 

# \## 3. Demo credentials

# 

# | Role | Email | Password |

# |---|---|---|

# | Employee | test1@gmail.com | test1234 |

# | Approver | approver_test@gmail.com | test1234 |

# | Approver | approver2@gmail.com | test1234 |

# | Approver | approver3@gmail.com | test1234|

# | Finance | finance_test@gmail.com | test1234 |

# 

# 

# 

# \## 4. Technology stack

# 

# | Layer | What you used | Why |

# |---|---|---|

# | Frontend | HTML, CSS, Jinja templates | To create interactive, role-specific web pages and dashboards |

# | Backend | Python, Flask | To implement application logic, authentication, routing and reimbursement workflows |

# | Database | MySQL-compatible TiDB Cloud, SQLAlchemy | To store user accounts, expense reports, expense items and workflow information persistently |

# | Hosting | Render | To deploy the Flask application and provide a publicly accessible website |

# | File storage | Supabase Storage | To store uploaded expense receipts in cloud storage |

# | Version control | Git and GitHub | To track changes and maintain the project repository |

# 

# \## 5. Goal checklist

# 

# \*Provisional checklist based on the implemented ExpenseFlow features. Compare these items with the original assignment requirements before submission.\*

# 

# | # | Goal | Status | Notes |

# |---|---|---|---|

# | 1 | Employee registration and authentication | Done | Employee accounts can register and log in |

# | 2 | Role-based access | Done | Employee, Approver and Finance roles |

# | 3 | Expense report creation | Done | Employees can create reports |

# | 4 | Expense item management | Done | Add, edit and delete expense items |

# | 5 | Expense validation and total calculation | Done | Server-side validation and automatic total calculation |

# | 6 | Expense report submission | Done | Reports can be submitted for approval |

# | 7 | Approver workflow | Done | Approvers can review and approve/reject reports |

# | 8 | Report history and communication | Partial | Features implemented; all scenarios need further verification |

# | 9 | Finance payment processing | Done | Finance can process approved reports and update payment status |

# | 10 | Receipt upload and cloud storage | Partial | Supabase integration implemented; further live testing recommended |

# 

# \## 6. How much time did you actually spend?

# 

# 15 hours approximately

# 

# This includes environment setup, database configuration, backend development, frontend implementation, testing, GitHub integration and deployment.

# 

# \## 7. What would you do next, with another 12 hours?

# 

# With another 12 hours, I would focus on:

# 

# 1\. Improve the user interface and responsiveness across devices.

# 2\. Add automated unit and integration tests.

# 3\. Strengthen validation and error handling.

# 4\. Improve receipt management and verification.

# 5\. Add more detailed audit logs and reporting.

# 6\. Improve security through stronger configuration and access controls.

# 7\. Test edge cases across Employee, Approver and Finance workflows.

# 

# \## 8. What are you least happy with in this codebase, and why?

# 

# The area I would most like to improve is automated testing and maintainability.

# 

# Most of the application functionality has been tested manually, but a stronger automated test suite would make it easier to identify regressions when new features are introduced.

# 

# I would also improve the separation of business logic, validation and database operations to make the application easier to maintain and extend.

# 

# \---

# 

# \*\*Project:\*\* ExpenseFlow  

# \*\*Repository:\*\* GitHub  

# \*\*Deployment:\*\* Render  

# \*\*Database:\*\* TiDB Cloud

