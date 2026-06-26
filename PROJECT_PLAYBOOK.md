# PROJECT_PLAYBOOK.md

A reusable project instruction file for Codex, AI coding assistants, and developers.

Use this file in every serious project to keep the codebase clean, maintainable, documented, secure, and delivery-ready.

---

## 1. Purpose

This file explains how this project should be built, improved, tested, and documented.

Before writing or changing code, Codex or any developer must read this file fully.

The goal is to create a project that is:

- Useful
- Clean
- Secure
- Maintainable
- Easy to run
- Easy to test
- Well documented
- Ready for GitHub
- Easy to explain to technical and business stakeholders
- Built like a real-world project, not a quick tutorial

---

## 2. Main Rule

Do not start coding blindly.

Before making changes, understand:

1. What the project does
2. Who the users are
3. What problem it solves
4. What features are required
5. What tech stack is being used
6. What code already exists
7. What should be changed
8. What should not be changed
9. How the change will be tested
10. What documentation must be updated

Before coding, provide a short implementation plan.

---

## 3. Project Summary

Fill this section for each project.

### Project Name

`Write the project name here`

### Short Description

Write 2–4 lines explaining what the project does.

Example:

```txt
This project is a full-stack web application that helps users manage, track, and analyze important business data through a clean dashboard, secure authentication, and useful reporting features.
```

### Problem This Project Solves

Explain the real-world problem.

Example:

```txt
Many teams manage important data using spreadsheets, which makes searching, reporting, collaboration, and access control difficult. This project solves that by providing a centralized system with structured data, dashboards, and secure user access.
```

### Target Users

Example:

```txt
- Admin
- Manager
- Staff
- Customer
- Guest user
```

### Main Goal

Example:

```txt
The final goal is to create a professional, production-style application that can be published, maintained, and confidently explained to stakeholders.
```

---

## 4. Tech Stack

Fill this based on the project.

### Frontend

```txt
Example: React, Next.js, HTML, CSS, Tailwind CSS, Bootstrap
```

### Backend

```txt
Example: Node.js, Express, Django, Flask, FastAPI, Spring Boot
```

### Database

```txt
Example: PostgreSQL, MySQL, MongoDB, SQLite, Firebase
```

### Authentication

```txt
Example: JWT, Sessions, OAuth, Firebase Auth
```

### Deployment

```txt
Example: Vercel, Netlify, Render, Railway, AWS, Docker
```

### Other Tools

```txt
Example: GitHub, Postman, Docker, Prisma, Mongoose, Chart.js, Stripe
```

---

## 5. Recommended Folder Structure

Use a clean structure. Adjust only if the project needs something different.

```txt
project-name/
├── README.md
├── PROJECT_PLAYBOOK.md
├── .env.example
├── .gitignore
├── docs/
│   ├── architecture.md
│   ├── api.md
│   ├── database.md
│   ├── setup.md
│   └── changelog.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── utils/
│   │   ├── assets/
│   │   └── styles/
│   └── package.json
├── backend/
│   ├── src/
│   │   ├── routes/
│   │   ├── controllers/
│   │   ├── models/
│   │   ├── middleware/
│   │   ├── services/
│   │   ├── config/
│   │   ├── utils/
│   │   └── server.js
│   └── package.json
├── database/
│   ├── schema.sql
│   ├── seed-data.sql
│   └── migrations/
├── tests/
└── screenshots/
```

If the project is smaller, simplify the structure. Do not create unnecessary folders.

---

## 6. Development Workflow

For every task, follow this process.

### Step 1: Understand

Read:

```txt
- PROJECT_PLAYBOOK.md
- README.md
- Existing folder structure
- Existing code
- Existing documentation
```

### Step 2: Plan

Before coding, explain:

```txt
- What needs to be built or changed
- Which files will likely be changed
- Any risks or assumptions
- How the feature will be tested
- What documentation needs to be updated
```

### Step 3: Implement

Make focused changes.

Do not rewrite unrelated parts of the project.

### Step 4: Test

Run the correct commands.

Examples for JavaScript/Node projects:

```bash
npm install
npm run dev
npm run build
npm test
```

Examples for Python projects:

```bash
pip install -r requirements.txt
python app.py
pytest
```

### Step 5: Document

Update documentation whenever behavior, setup, API routes, database schema, or usage changes.

### Step 6: Summarize

After finishing, provide:

```txt
Summary:
- What changed

Files Changed:
- File names and purpose

How to Run:
- Commands

How to Test:
- Manual or automated test steps

Documentation Updated:
- Yes/No and what was updated

Notes:
- Limitations or future improvements
```

---

## 7. Coding Standards

Code must be:

- Clear
- Simple
- Modular
- Maintainable
- Secure
- Properly named
- Easy to debug
- Easy to explain

### Naming Rules

Use meaningful names.

Good examples:

```txt
createUser
getShipmentById
authMiddleware
DashboardCard
calculateTotalRevenue
```

Bad examples:

```txt
abc
data1
test
newFunction
thing
x
```

### File Rules

Each file should have one main responsibility.

Avoid very large files.

If a file becomes too large, split it into smaller focused files.

### Comment Rules

Use comments only when they explain important logic.

Good:

```js
// Prevent customers from viewing records that belong to other users.
```

Bad:

```js
// This is a variable.
```

---

## 8. Frontend Standards

If the project has a frontend:

- Use reusable components.
- Keep pages clean and organized.
- Keep API calls in service/helper files.
- Use loading states.
- Use error states.
- Use empty states.
- Validate forms.
- Make the UI responsive.
- Avoid duplicate UI code.
- Keep styling consistent.
- Make navigation simple.
- Use readable labels and messages.

### Recommended Frontend Structure

```txt
frontend/
├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   ├── hooks/
│   ├── utils/
│   ├── assets/
│   └── styles/
```

### Frontend Checklist

Before marking frontend work complete:

```txt
- Page loads without errors
- UI is responsive
- Forms validate input
- Buttons work
- API errors are shown clearly
- Loading states are shown
- Empty states are handled
- No broken links
- No console errors
```

---

## 9. Backend Standards

If the project has a backend:

- Use routes, controllers, services, and models properly.
- Validate request data.
- Handle errors clearly.
- Use environment variables.
- Do not expose sensitive data.
- Keep business logic out of route files when possible.
- Use proper HTTP status codes.
- Return consistent API responses.

### Recommended Backend Structure

```txt
backend/
├── src/
│   ├── routes/
│   ├── controllers/
│   ├── models/
│   ├── middleware/
│   ├── services/
│   ├── config/
│   ├── utils/
│   └── server.js
```

### Example Success Response

```json
{
  "success": true,
  "message": "Resource created successfully",
  "data": {}
}
```

### Example Error Response

```json
{
  "success": false,
  "message": "Resource not found"
}
```

### Backend Checklist

Before marking backend work complete:

```txt
- Server starts correctly
- Routes work
- Validation works
- Errors are handled
- Protected routes are protected
- Database queries work
- No secrets are exposed
- API documentation is updated
```

---

## 10. Database Standards

If the project uses a database:

- Use clear table or collection names.
- Use clear field names.
- Document the schema.
- Add sample data if useful.
- Avoid duplicate data.
- Use relationships properly.
- Do not store passwords in plain text.
- Use migrations if the project requires them.

### Example Database Documentation

```txt
users
- id
- name
- email
- passwordHash
- role
- createdAt
- updatedAt

items
- id
- title
- description
- status
- ownerId
- createdAt
- updatedAt
```

### Database Checklist

```txt
- Schema is documented
- Relationships are clear
- Sample data exists if needed
- Sensitive data is protected
- Database setup instructions are written
```

---

## 11. Authentication and Authorization

If the project has login or user roles:

- Hash passwords.
- Never store plain-text passwords.
- Use JWT or secure sessions.
- Protect private routes.
- Add role-based access if needed.
- Keep demo credentials fake.
- Do not expose tokens in logs.
- Add logout functionality if needed.

### Example Roles

```txt
admin
manager
staff
customer
user
guest
```

### Auth Checklist

```txt
- Register works
- Login works
- Logout works if required
- Passwords are hashed
- Private routes are protected
- Role-based access works
- Invalid login shows a clear error
- Demo credentials are documented if needed
```

---

## 12. Environment Variables

Never hardcode private values.

Use `.env` for local secrets.

Use `.env.example` for public examples.

### Example `.env.example`

```env
PORT=5000
DATABASE_URL=your_database_url_here
JWT_SECRET=your_jwt_secret_here
NODE_ENV=development
```

Rules:

```txt
- Commit .env.example
- Do not commit .env
- Do not put real secrets in README
- Do not hardcode API keys
- Do not print secrets in logs
```

---

## 13. Security Rules

Always follow basic security practices:

```txt
- Validate input
- Sanitize user data when needed
- Hash passwords
- Protect private routes
- Use environment variables
- Avoid exposing stack traces to users
- Do not commit secrets
- Do not trust client-side data
- Use HTTPS in production
- Limit access based on user roles
```

If a security issue is found, fix it before adding new features.

---

## 14. Error Handling Rules

Errors must be clear and useful.

Good user-facing error messages:

```txt
Invalid email or password.
User not found.
You are not authorized to access this resource.
Database connection failed.
Please fill all required fields.
```

Bad error messages:

```txt
Error.
Failed.
Something went wrong.
Not working.
```

For developers, log useful technical details.

For users, show simple and safe messages.

---

## 15. Testing Rules

Testing can be automated, manual, or both.

At minimum, every feature must have manual test steps.

### Manual Test Format

```txt
Feature:
Steps:
1. Open the app
2. Go to the relevant page
3. Perform the action
4. Confirm the expected result

Expected Result:
The feature should work without errors.
```

### Testing Checklist

```txt
- App starts successfully
- Main feature works
- Invalid input is handled
- API returns correct response
- UI does not break
- Build command passes
- Documentation matches actual behavior
```

---

## 16. Documentation Standards

Documentation must stay updated as the project changes.

The project should always include a strong `README.md`.

### Required README Sections

```txt
# Project Name

## Description

## Problem It Solves

## Features

## Tech Stack

## Folder Structure

## Setup Instructions

## Environment Variables

## How to Run

## How to Test

## API Documentation

## Database Schema

## Screenshots

## Demo Credentials

## Future Improvements

## Author
```

Use only the sections that apply to the project.

---

## 17. Documentation Maintenance Rules

Whenever code changes, check whether documentation must change.

Update documentation when:

```txt
- A new feature is added
- A feature is removed
- Setup steps change
- Environment variables change
- API routes change
- Database schema changes
- Folder structure changes
- Test commands change
- Deployment steps change
- Demo credentials change
```

### Documentation Files for Larger Projects

```txt
docs/setup.md
docs/api.md
docs/database.md
docs/architecture.md
docs/changelog.md
```

### Changelog Format

```md
# Changelog

## YYYY-MM-DD

### Added
- New features

### Changed
- Updated behavior

### Fixed
- Bug fixes

### Removed
- Removed features
```

---

## 18. API Documentation Format

If the project has an API, document every route.

### Example

```md
## Create User

Method: POST  
Route: /api/users  
Access: Public  

### Request Body

```json
{
  "name": "Demo User",
  "email": "demo@example.com",
  "password": "password123"
}
```

### Success Response

```json
{
  "success": true,
  "message": "User created successfully"
}
```

### Error Response

```json
{
  "success": false,
  "message": "Email already exists"
}
```
```

---

## 19. Architecture Documentation Format

For larger projects, create `docs/architecture.md`.

Include:

```txt
- Project overview
- Main modules
- Frontend flow
- Backend flow
- Database structure
- Authentication flow
- External services
- Important design decisions
```

Example:

```txt
User logs in → frontend sends credentials → backend validates user → JWT is returned → frontend stores token → protected API requests include token → backend verifies token before responding.
```

---

## 20. Feature Development Template

Use this before building any new feature.

```md
# Feature Plan

## Feature Name

## Purpose

## User Story

As a [user type], I want to [action], so that [benefit].

## Requirements

- Requirement 1
- Requirement 2
- Requirement 3

## Files Likely to Change

- File 1
- File 2

## API Changes

- Route:
- Method:
- Purpose:

## Database Changes

- Table/collection:
- New fields:

## UI Changes

- Page:
- Component:

## Testing Steps

1. Step one
2. Step two
3. Step three

## Documentation Updates Needed

- README
- API docs
- Database docs
- Changelog
```

---

## 21. Bug Fix Template

Use this before fixing bugs.

```md
# Bug Fix Plan

## Bug Description

Explain the issue clearly.

## Expected Behavior

Explain what should happen.

## Actual Behavior

Explain what is happening now.

## Likely Cause

Explain the suspected cause.

## Fix Plan

Explain how the bug will be fixed.

## Files Likely to Change

- File 1
- File 2

## Testing Steps

1. Reproduce the bug
2. Apply the fix
3. Test again
4. Confirm the issue is fixed

## Documentation Updates Needed

- README
- Changelog
- Other docs if needed
```

---

## 22. Refactoring Rules

Refactor only when it improves the project.

Good reasons to refactor:

```txt
- Code is duplicated
- File is too large
- Names are unclear
- Logic is hard to test
- Structure is confusing
- Performance is poor
```

Do not refactor just to make unnecessary changes.

When refactoring:

```txt
- Keep behavior the same
- Test before and after
- Explain what changed
- Update documentation if structure changes
```

---

## 23. Performance Rules

Keep the project simple and efficient.

```txt
- Avoid unnecessary libraries
- Avoid duplicate API calls
- Use pagination for large lists
- Avoid loading too much data at once
- Optimize images if used
- Keep components focused
- Cache data only when useful
```

Do not over-engineer small projects.

---

## 24. Git and GitHub Rules

Before pushing to GitHub:

```txt
- Remove real secrets
- Check .gitignore
- Add README.md
- Add .env.example
- Add screenshots if available
- Make sure the project runs
- Make sure the folder structure is clean
```

### Recommended Commit Message Style

```txt
feat: add user authentication
fix: resolve dashboard loading error
docs: update setup instructions
refactor: simplify API service layer
test: add tests for login route
```

---

## 25. Project Readiness

Every project should be easy to explain, operate, and maintain.

Be able to answer:

```txt
- What problem does this project solve?
- Who are the users?
- What features did you build?
- What tech stack did you use?
- How does the database work?
- How does authentication work?
- What was the hardest part?
- How did you test it?
- How would you improve it?
```

Write the README in a way that helps answer these questions.

### Strong Project Description Formula

```txt
This project is a [type of application] built for [target users] to help them [main goal]. It includes [important features] and uses [tech stack].
```

Example:

```txt
This project is a full-stack inventory management system built for warehouse teams to track stock, manage item movement, monitor low inventory, and generate reports. It includes authentication, role-based access, CRUD operations, dashboard analytics, and a documented REST API.
```

---

## 26. Final Checklist Before Completing Any Task

Before saying the task is complete, verify:

```txt
- Code runs without obvious errors
- No broken imports
- No unused major files
- No real secrets are committed
- README is updated if needed
- .env.example is updated if needed
- API docs are updated if needed
- Database docs are updated if needed
- Changelog is updated if needed
- Feature works as requested
- Error states are handled
- Project structure is clean
- The work can be explained clearly
```

---

## 27. Codex Start Prompt

Use this prompt when starting a project with Codex:

```txt
Read PROJECT_PLAYBOOK.md and README.md first. Then inspect the project structure and existing code.

Do not start coding immediately.

First provide:
1. Your understanding of the project
2. The current folder/code structure
3. The best next steps
4. Any missing information or risks
5. A short implementation plan

After that, make focused changes only. Keep the project clean, documented, secure, and easy to maintain. Update README and docs whenever needed.
```

---

## 28. Codex Task Prompt Template

Use this for each feature or fix:

```txt
Task:
[Explain exactly what needs to be built or fixed]

Requirements:
- [Requirement 1]
- [Requirement 2]
- [Requirement 3]

Rules:
- Read PROJECT_PLAYBOOK.md first
- Do not rewrite unrelated code
- Keep the code clean and modular
- Update documentation if needed
- Add or update tests if useful
- Explain how to run and test the change

Expected Output:
- Working code
- Updated documentation
- Summary of changed files
- Testing steps
```

---

## 29. Final Response Format for Codex

After completing any work, Codex should respond like this:

```txt
Summary:
- Explain what was changed.

Files Changed:
- path/to/file: what changed
- path/to/file: what changed

How to Run:
- Command 1
- Command 2

How to Test:
- Step 1
- Step 2
- Step 3

Documentation Updated:
- README.md: yes/no
- docs/api.md: yes/no
- docs/database.md: yes/no
- docs/changelog.md: yes/no

Notes:
- Any limitations, assumptions, or future improvements.
```

---

## 30. Important Reminder

Build every project as if it will be reviewed by:

```txt
- A senior developer
- A technical reviewer
- A future teammate
- Your future self
```

The final project should not just work.

It should be understandable, maintainable, documented, and professional.
