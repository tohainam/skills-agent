# Jira Administrative & Configuration API Reference

> **Official docs:** https://developer.atlassian.com/cloud/jira/platform/rest/v3/
> **Base URL (Cloud):** `https://{domain}.atlassian.net/rest/api/3`

## Issue Types

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-types/

```
GET    /rest/api/3/issuetype                              # List all issue types
GET    /rest/api/3/issuetype/{id}                         # Get issue type
POST   /rest/api/3/issuetype                              # Create issue type
PUT    /rest/api/3/issuetype/{id}                         # Update issue type
DELETE /rest/api/3/issuetype/{id}                         # Delete issue type
GET    /rest/api/3/issuetype/project?projectId={id}       # Issue types for project
```

### Create Issue Type

```json
POST /rest/api/3/issuetype
{
  "name": "Incident",
  "description": "Production incident",
  "type": "standard",
  "hierarchyLevel": 0
}
```

**type values:** `standard`, `subtask`

## Statuses

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-status/

```
GET  /rest/api/3/statuses/search                            # Search statuses (paginated)
GET  /rest/api/3/statuses/search?projectId={id}             # Statuses for project
GET  /rest/api/3/statuses/search?statusCategory=IN_PROGRESS
GET  /rest/api/3/status/{idOrName}                          # Get status
GET  /rest/api/3/status                                     # List all statuses
```

### Status Categories

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-workflow-status-categories/

```
GET  /rest/api/3/statuscategory                        # List all categories
GET  /rest/api/3/statuscategory/{id}                   # Get category
```

**Standard categories:** `new` (To Do), `indeterminate` (In Progress), `done` (Done), `undefined`

## Priorities

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-priorities/

```
GET  /rest/api/3/priority                              # List all priorities
GET  /rest/api/3/priority/{id}                         # Get priority
GET  /rest/api/3/priority/search                       # Search priorities (paginated)
POST /rest/api/3/priority                              # Create priority
PUT  /rest/api/3/priority/{id}                         # Update priority
```

**Default priorities:** `Highest` (1), `High` (2), `Medium` (3), `Low` (4), `Lowest` (5)

## Resolutions

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-resolutions/

```
GET  /rest/api/3/resolution                            # List all resolutions
GET  /rest/api/3/resolution/{id}                       # Get resolution
GET  /rest/api/3/resolution/search                     # Search resolutions (paginated)
POST /rest/api/3/resolution                            # Create resolution
PUT  /rest/api/3/resolution/{id}                       # Update resolution
```

**Default resolutions:** `Done`, `Won't Do`, `Duplicate`, `Cannot Reproduce`

## Components

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-project-components/

```
GET    /rest/api/3/project/{projectIdOrKey}/component          # List project components
POST   /rest/api/3/component                                    # Create component
GET    /rest/api/3/component/{id}                               # Get component
PUT    /rest/api/3/component/{id}                               # Update component
DELETE /rest/api/3/component/{id}                               # Delete component
GET    /rest/api/3/component/{id}/relatedIssueCounts            # Count related issues
```

### Create Component

```json
POST /rest/api/3/component
{
  "name": "Backend API",
  "description": "REST API services",
  "project": "PROJ",
  "assigneeType": "PROJECT_LEAD",
  "leadAccountId": "5b10ac8d..."
}
```

**assigneeType values:** `PROJECT_DEFAULT`, `COMPONENT_LEAD`, `PROJECT_LEAD`, `UNASSIGNED`

## Versions (Releases)

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-project-versions/

```
GET    /rest/api/3/project/{projectIdOrKey}/versions          # List project versions (all)
GET    /rest/api/3/project/{projectIdOrKey}/version           # List versions (paginated)
POST   /rest/api/3/version                                     # Create version
GET    /rest/api/3/version/{id}                                # Get version
PUT    /rest/api/3/version/{id}                                # Update version
DELETE /rest/api/3/version/{id}                                # Delete version
POST   /rest/api/3/version/{id}/move                           # Reorder version
GET    /rest/api/3/version/{id}/relatedIssueCounts             # Count related issues
GET    /rest/api/3/version/{id}/unresolvedIssueCount           # Count unresolved issues
POST   /rest/api/3/version/{id}/mergeto/{moveIssuesTo}         # Merge version
```

### Create Version

```json
POST /rest/api/3/version
{
  "name": "v2.0.0",
  "description": "Major release with new features",
  "projectId": 10001,
  "releaseDate": "2026-03-01",
  "startDate": "2026-02-01",
  "released": false,
  "archived": false
}
```

### Release Version

```json
PUT /rest/api/3/version/{id}
{
  "released": true,
  "releaseDate": "2026-02-07"
}
```

## Watchers

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-watchers/

```
GET    /rest/api/3/issue/{issueIdOrKey}/watchers              # Get watchers
POST   /rest/api/3/issue/{issueIdOrKey}/watchers              # Add watcher
DELETE /rest/api/3/issue/{issueIdOrKey}/watchers?accountId={accountId}  # Remove watcher
```

### Add Watcher

```bash
# Body is just the accountId as a quoted string
POST /rest/api/3/issue/PROJ-123/watchers
"5b10ac8d82e05b22cc7d4ef5"
```

**Response (Get Watchers):**

```json
{
  "isWatching": true,
  "watchCount": 3,
  "watchers": [
    { "accountId": "5b10ac8d...", "displayName": "John Doe", "active": true }
  ]
}
```

## Votes

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-votes/

```
GET    /rest/api/3/issue/{issueIdOrKey}/votes                 # Get votes
POST   /rest/api/3/issue/{issueIdOrKey}/votes                 # Add vote (no body)
DELETE /rest/api/3/issue/{issueIdOrKey}/votes                 # Remove vote
```

**Response:**

```json
{
  "votes": 5,
  "hasVoted": true,
  "voters": [{ "accountId": "5b10ac8d...", "displayName": "Jane Doe" }]
}
```

## Issue Properties (Entity Properties)

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-properties/

```
GET    /rest/api/3/issue/{issueIdOrKey}/properties                     # List property keys
GET    /rest/api/3/issue/{issueIdOrKey}/properties/{propertyKey}       # Get property
PUT    /rest/api/3/issue/{issueIdOrKey}/properties/{propertyKey}       # Set property
DELETE /rest/api/3/issue/{issueIdOrKey}/properties/{propertyKey}       # Delete property
```

### Set Property

```json
PUT /rest/api/3/issue/PROJ-123/properties/my-custom-data
{
  "deployment": "production",
  "version": "2.0.1",
  "metadata": { "ci_build": 1234 }
}
```

**Also available for:** Projects, Users, Comments, Dashboards, Filters, Worklogs

```
GET/PUT/DELETE /rest/api/3/project/{projectIdOrKey}/properties/{key}
GET/PUT/DELETE /rest/api/3/user/properties/{key}?accountId={accountId}
GET/PUT/DELETE /rest/api/3/comment/{commentId}/properties/{key}
GET/PUT/DELETE /rest/api/3/dashboard/{dashboardId}/properties/{key}
```

## Remote Issue Links

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-remote-links/

```
GET    /rest/api/3/issue/{issueIdOrKey}/remotelink              # List remote links
GET    /rest/api/3/issue/{issueIdOrKey}/remotelink/{linkId}     # Get remote link
POST   /rest/api/3/issue/{issueIdOrKey}/remotelink              # Create remote link
PUT    /rest/api/3/issue/{issueIdOrKey}/remotelink/{linkId}     # Update remote link
DELETE /rest/api/3/issue/{issueIdOrKey}/remotelink/{linkId}     # Delete remote link
```

### Create Remote Link

```json
POST /rest/api/3/issue/PROJ-123/remotelink
{
  "globalId": "system=github&id=pr-456",
  "application": {
    "type": "com.github",
    "name": "GitHub"
  },
  "relationship": "pull request",
  "object": {
    "url": "https://github.com/org/repo/pull/456",
    "title": "Fix login bug",
    "summary": "Fixes NullPointerException in LoginService",
    "icon": { "url16x16": "https://github.com/favicon.ico" },
    "status": {
      "resolved": false,
      "icon": { "url16x16": "https://...", "title": "Open" }
    }
  }
}
```

## Permissions

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-permissions/

```
GET  /rest/api/3/mypermissions                                        # My permissions (global)
GET  /rest/api/3/mypermissions?projectKey=PROJ                        # My permissions (project)
GET  /rest/api/3/mypermissions?issueKey=PROJ-123                      # My permissions (issue)
GET  /rest/api/3/permissions                                           # All permissions
GET  /rest/api/3/permissionscheme                                      # List permission schemes
GET  /rest/api/3/permissionscheme/{schemeId}                           # Get permission scheme
```

### Check Permissions

```
GET /rest/api/3/mypermissions?permissions=BROWSE_PROJECTS,CREATE_ISSUES&projectKey=PROJ
```

**Response:**

```json
{
  "permissions": {
    "BROWSE_PROJECTS": {
      "id": "10",
      "key": "BROWSE_PROJECTS",
      "havePermission": true
    },
    "CREATE_ISSUES": {
      "id": "11",
      "key": "CREATE_ISSUES",
      "havePermission": true
    }
  }
}
```

**Common permission keys:** `BROWSE_PROJECTS`, `CREATE_ISSUES`, `EDIT_ISSUES`, `ASSIGN_ISSUES`, `RESOLVE_ISSUES`, `CLOSE_ISSUES`, `DELETE_ISSUES`, `ADMINISTER_PROJECTS`, `MANAGE_SPRINTS_PERMISSION`

## Workflows

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-workflows/

```
GET  /rest/api/3/workflow/search                                # Search workflows
GET  /rest/api/3/workflow/search?workflowName={name}            # Get by name
GET  /rest/api/3/workflow/search?projectId={id}                 # Workflows for project
POST /rest/api/3/workflows                                       # Create workflow (experimental)
PUT  /rest/api/3/workflows/update                                # Update workflows (experimental)
```

### Workflow Schemes

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-workflow-schemes/

```
GET  /rest/api/3/workflowscheme                                 # List workflow schemes
GET  /rest/api/3/workflowscheme/{id}                            # Get workflow scheme
POST /rest/api/3/workflowscheme                                  # Create workflow scheme
PUT  /rest/api/3/workflowscheme/{id}                            # Update workflow scheme
```

## Dashboards

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-dashboards/

```
GET    /rest/api/3/dashboard                                    # List dashboards
GET    /rest/api/3/dashboard/{id}                               # Get dashboard
POST   /rest/api/3/dashboard                                    # Create dashboard
PUT    /rest/api/3/dashboard/{id}                               # Update dashboard
DELETE /rest/api/3/dashboard/{id}                               # Delete dashboard
POST   /rest/api/3/dashboard/{id}/copy                          # Copy dashboard
GET    /rest/api/3/dashboard/search?dashboardName={name}        # Search dashboards
```

### Create Dashboard

```json
POST /rest/api/3/dashboard
{
  "name": "Sprint Dashboard",
  "description": "Current sprint overview",
  "sharePermissions": [
    { "type": "project", "project": { "id": "10001" } }
  ]
}
```

### Dashboard Gadgets

```
GET  /rest/api/3/dashboard/{dashboardId}/gadget                 # List gadgets
POST /rest/api/3/dashboard/{dashboardId}/gadget                 # Add gadget
PUT  /rest/api/3/dashboard/{dashboardId}/gadget/{gadgetId}      # Update gadget
DELETE /rest/api/3/dashboard/{dashboardId}/gadget/{gadgetId}    # Remove gadget
```

## Screens

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-screens/

```
GET  /rest/api/3/screens                                        # List screens
GET  /rest/api/3/screens/{screenId}                             # Get screen
POST /rest/api/3/screens                                        # Create screen
PUT  /rest/api/3/screens/{screenId}                             # Update screen
DELETE /rest/api/3/screens/{screenId}                           # Delete screen
GET  /rest/api/3/screens/{screenId}/availableFields             # Available fields
```

### Screen Tabs

```
GET  /rest/api/3/screens/{screenId}/tabs                        # List tabs
POST /rest/api/3/screens/{screenId}/tabs                        # Create tab
PUT  /rest/api/3/screens/{screenId}/tabs/{tabId}                # Update tab
DELETE /rest/api/3/screens/{screenId}/tabs/{tabId}              # Delete tab
POST /rest/api/3/screens/{screenId}/tabs/{tabId}/move/{pos}     # Move tab
```

### Screen Tab Fields

```
GET  /rest/api/3/screens/{screenId}/tabs/{tabId}/fields         # List fields
POST /rest/api/3/screens/{screenId}/tabs/{tabId}/fields         # Add field
DELETE /rest/api/3/screens/{screenId}/tabs/{tabId}/fields/{fieldId}  # Remove field
POST /rest/api/3/screens/{screenId}/tabs/{tabId}/fields/{fieldId}/move  # Reorder field
```

## Groups

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-groups/

```
GET    /rest/api/3/group?groupname={name}                      # Get group
GET    /rest/api/3/group?groupId={id}                          # Get group by ID
POST   /rest/api/3/group                                        # Create group
DELETE /rest/api/3/group?groupname={name}                      # Delete group
GET    /rest/api/3/group/bulk                                   # Bulk get groups
GET    /rest/api/3/group/member?groupname={name}               # List members
POST   /rest/api/3/group/user?groupname={name}                 # Add user to group
DELETE /rest/api/3/group/user?groupname={name}&accountId={id}  # Remove user
GET    /rest/api/3/groups/picker?query={query}                 # Search groups
```

### Create Group

```json
POST /rest/api/3/group
{
  "name": "backend-developers"
}
```

### Add User to Group

```json
POST /rest/api/3/group/user?groupname=backend-developers
{
  "accountId": "5b10ac8d82e05b22cc7d4ef5"
}
```

## Project Roles

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-project-roles/

```
GET  /rest/api/3/role                                           # List all roles
GET  /rest/api/3/role/{id}                                      # Get role
POST /rest/api/3/role                                           # Create role
GET  /rest/api/3/project/{projectIdOrKey}/role                  # List project roles
GET  /rest/api/3/project/{projectIdOrKey}/role/{id}             # Get project role
POST /rest/api/3/project/{projectIdOrKey}/role/{id}             # Add actors
DELETE /rest/api/3/project/{projectIdOrKey}/role/{id}           # Remove actors
```

### Add Actors to Project Role

```json
POST /rest/api/3/project/PROJ/role/10001
{
  "user": ["5b10ac8d..."],
  "group": ["developers"]
}
```

## Notification Schemes

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-notification-schemes/

```
GET  /rest/api/3/notificationscheme                            # List schemes
GET  /rest/api/3/notificationscheme/{id}                       # Get scheme
GET  /rest/api/3/notificationscheme/{id}?expand=all            # Get with events
```

## Labels

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-labels/

```
GET  /rest/api/3/label                                         # Get all labels (paginated)
GET  /rest/api/3/label?startAt=0&maxResults=100
```

**Note:** Labels are managed through issue update operations, not a dedicated CRUD API.

## Server Info

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-server-info/

```
GET  /rest/api/3/serverInfo                                    # Get server info
```

**Response:**

```json
{
  "baseUrl": "https://your-domain.atlassian.net",
  "version": "1001.0.0",
  "versionNumbers": [1001, 0, 0],
  "deploymentType": "Cloud",
  "buildNumber": 100224,
  "scmInfo": "...",
  "serverTitle": "Your Jira",
  "defaultLocale": { "locale": "en_US" }
}
```

## Jira Expressions

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-jira-expressions/

Server-side evaluation of Jira expressions (Jira's expression language for computed values).

```json
POST /rest/api/3/expression/eval
{
  "expression": "issue.summary.length > 10 && issue.status.name == 'In Progress'",
  "context": {
    "issue": { "key": "PROJ-123" }
  }
}
```

## Audit Records

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-audit-records/

```
GET  /rest/api/3/auditing/record                               # Get audit records
GET  /rest/api/3/auditing/record?from=2026-01-01&to=2026-02-07
```

## Issue Link Types

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-link-types/

```
GET    /rest/api/3/issueLinkType                               # List link types
GET    /rest/api/3/issueLinkType/{id}                          # Get link type
POST   /rest/api/3/issueLinkType                               # Create link type
PUT    /rest/api/3/issueLinkType/{id}                          # Update link type
DELETE /rest/api/3/issueLinkType/{id}                          # Delete link type
```

**Default link types:** `Blocks`/`is blocked by`, `Cloners`/`is cloned by`, `Duplicate`/`is duplicated by`, `Relates`

## Custom Fields

> Docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-custom-field-contexts/

```
GET  /rest/api/3/field                                         # List all fields
GET  /rest/api/3/field/search                                  # Search fields (paginated)
POST /rest/api/3/field                                         # Create custom field
PUT  /rest/api/3/field/{fieldId}                               # Update custom field
DELETE /rest/api/3/field/{fieldId}                             # Delete custom field (trash)
```

### Create Custom Field

```json
POST /rest/api/3/field
{
  "name": "Story Points",
  "description": "Estimation in story points",
  "type": "com.atlassian.jira.plugin.system.customfieldtypes:float",
  "searcherKey": "com.atlassian.jira.plugin.system.customfieldtypes:exactnumber"
}
```

### Custom Field Contexts

```
GET  /rest/api/3/field/{fieldId}/context                       # List contexts
POST /rest/api/3/field/{fieldId}/context                       # Create context
PUT  /rest/api/3/field/{fieldId}/context/{contextId}           # Update context
DELETE /rest/api/3/field/{fieldId}/context/{contextId}         # Delete context
```

### Custom Field Options

```
GET  /rest/api/3/field/{fieldId}/context/{contextId}/option    # List options
POST /rest/api/3/field/{fieldId}/context/{contextId}/option    # Create options
PUT  /rest/api/3/field/{fieldId}/context/{contextId}/option    # Update options
DELETE /rest/api/3/field/{fieldId}/context/{contextId}/option/{optionId}  # Delete option
```

## Quick Reference — All Admin/Config Endpoints

| Category              | Method  | Endpoint                                             |
| --------------------- | ------- | ---------------------------------------------------- |
| **Issue Types**       | GET     | `/rest/api/3/issuetype`                              |
| **Statuses**          | GET     | `/rest/api/3/statuses/search`                        |
| **Status Categories** | GET     | `/rest/api/3/statuscategory`                         |
| **Priorities**        | GET     | `/rest/api/3/priority`                               |
| **Resolutions**       | GET     | `/rest/api/3/resolution`                             |
| **Components**        | GET     | `/rest/api/3/project/{projKey}/component`            |
| **Versions**          | GET     | `/rest/api/3/project/{projKey}/versions`             |
| **Watchers**          | GET     | `/rest/api/3/issue/{issueKey}/watchers`              |
| **Votes**             | GET     | `/rest/api/3/issue/{issueKey}/votes`                 |
| **Properties**        | GET/PUT | `/rest/api/3/issue/{issueKey}/properties/{key}`      |
| **Remote Links**      | GET     | `/rest/api/3/issue/{issueKey}/remotelink`            |
| **Permissions**       | GET     | `/rest/api/3/mypermissions`                          |
| **Workflows**         | GET     | `/rest/api/3/workflow/search`                        |
| **Workflow Schemes**  | GET     | `/rest/api/3/workflowscheme`                         |
| **Dashboards**        | GET     | `/rest/api/3/dashboard`                              |
| **Screens**           | GET     | `/rest/api/3/screens`                                |
| **Groups**            | GET     | `/rest/api/3/group/bulk`                             |
| **Group Members**     | GET     | `/rest/api/3/group/member?groupname={name}`          |
| **Project Roles**     | GET     | `/rest/api/3/project/{projKey}/role`                 |
| **Notification**      | GET     | `/rest/api/3/notificationscheme`                     |
| **Labels**            | GET     | `/rest/api/3/label`                                  |
| **Server Info**       | GET     | `/rest/api/3/serverInfo`                             |
| **Audit Records**     | GET     | `/rest/api/3/auditing/record`                        |
| **Link Types**        | GET     | `/rest/api/3/issueLinkType`                          |
| **Custom Fields**     | POST    | `/rest/api/3/field`                                  |
| **Field Options**     | GET     | `/rest/api/3/field/{fieldId}/context/{ctxId}/option` |
| **Jira Expressions**  | POST    | `/rest/api/3/expression/eval`                        |
