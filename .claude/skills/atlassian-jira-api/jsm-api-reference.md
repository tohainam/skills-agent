# Jira Service Management (JSM) REST API Reference

> **Official docs:** https://developer.atlassian.com/cloud/jira/service-desk/rest/
> **Base URL (Cloud):** `https://{domain}.atlassian.net/rest/servicedeskapi`
> **Authentication:** Same as Jira Platform API (Basic Auth with API token, OAuth 2.0)

## Service Desks

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-servicedesk/

```
GET  /rest/servicedeskapi/servicedesk                       # List all service desks
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}       # Get service desk
```

**Response:**

```json
{
  "id": "1",
  "projectId": "10001",
  "projectKey": "SD",
  "projectName": "IT Service Desk",
  "_links": {
    "portal": "https://{domain}.atlassian.net/servicedesk/customer/portals/1"
  }
}
```

## Request Types

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-request-type/

```
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/requesttype              # List request types
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/requesttype/{typeId}     # Get request type
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/requesttype/{typeId}/field  # Get request type fields
```

**Response:**

```json
{
  "id": "10",
  "name": "Get IT Help",
  "description": "Request IT assistance",
  "helpText": "Describe your issue",
  "issueTypeId": "10001",
  "serviceDeskId": "1",
  "groupIds": ["12"],
  "_links": { "self": "https://..." }
}
```

## Customer Requests (Create/Manage Issues)

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-request/

### Create Request

```json
POST /rest/servicedeskapi/request
{
  "serviceDeskId": "1",
  "requestTypeId": "10",
  "requestFieldValues": {
    "summary": "Cannot login to my account",
    "description": "I get an error when trying to log in since this morning."
  },
  "requestParticipants": ["5b10ac8d..."],
  "raiseOnBehalfOf": "5b10ac8d..."
}
```

### Get/Search Requests

```
GET  /rest/servicedeskapi/request/{issueIdOrKey}                    # Get request
GET  /rest/servicedeskapi/request                                    # Get my requests
GET  /rest/servicedeskapi/request?requestStatus=OPEN_REQUESTS        # Filter by status
GET  /rest/servicedeskapi/request?serviceDeskId=1                    # Filter by service desk
GET  /rest/servicedeskapi/request?requestOwnership=PARTICIPATED_REQUESTS
```

**Request status values:** `OPEN_REQUESTS`, `CLOSED_REQUESTS`, `ALL_REQUESTS`

**Request ownership:** `MY_REQUESTS`, `PARTICIPATED_REQUESTS`, `ORGANIZATION`, `ALL_REQUESTS`

### Request Comments

```json
POST /rest/servicedeskapi/request/{issueIdOrKey}/comment
{
  "body": "Thank you for reporting this. We are investigating.",
  "public": true
}
```

```
GET  /rest/servicedeskapi/request/{issueIdOrKey}/comment                 # List comments
GET  /rest/servicedeskapi/request/{issueIdOrKey}/comment?public=true     # Public only
GET  /rest/servicedeskapi/request/{issueIdOrKey}/comment?internal=true   # Internal only
```

### Request Participants

```json
POST /rest/servicedeskapi/request/{issueIdOrKey}/participant
{
  "accountIds": ["5b10ac8d...", "5b10ac8e..."]
}
```

```
GET     /rest/servicedeskapi/request/{issueIdOrKey}/participant    # List participants
DELETE  /rest/servicedeskapi/request/{issueIdOrKey}/participant    # Remove participant
```

### Request Transitions

```
GET  /rest/servicedeskapi/request/{issueIdOrKey}/transition      # Get available transitions
POST /rest/servicedeskapi/request/{issueIdOrKey}/transition
{
  "id": "5",
  "additionalComment": { "body": "Resolved via workaround" }
}
```

### Request Attachments

```bash
# Create temporary attachment first
POST /rest/servicedeskapi/servicedesk/{serviceDeskId}/attachTemporaryFile
Content-Type: multipart/form-data
X-Atlassian-Token: no-check

# Then link to request
POST /rest/servicedeskapi/request/{issueIdOrKey}/attachment
{
  "temporaryAttachmentIds": ["temp-id-1", "temp-id-2"],
  "public": true
}
```

## Queues

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-queue/

```
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/queue                      # List queues
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/queue/{queueId}            # Get queue
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/queue/{queueId}/issue      # Issues in queue
```

**Response (Issues in Queue):**

```json
{
  "size": 25,
  "start": 0,
  "limit": 50,
  "isLastPage": true,
  "values": [
    {
      "issueId": "10001",
      "issueKey": "SD-123",
      "fields": {
        "summary": "Cannot login",
        "status": { "name": "Waiting for support" },
        "priority": { "name": "High" }
      }
    }
  ]
}
```

## SLA (Service Level Agreements)

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-request/#api-rest-servicedeskapi-request-issueidorkey-sla-get

```
GET  /rest/servicedeskapi/request/{issueIdOrKey}/sla                 # Get all SLA for issue
GET  /rest/servicedeskapi/request/{issueIdOrKey}/sla/{slaMetricId}   # Get specific SLA
```

**Response:**

```json
{
  "values": [
    {
      "id": "1",
      "name": "Time to first response",
      "ongoingCycle": {
        "startTime": { "iso8601": "2026-02-07T09:00:00+0000" },
        "breachTime": { "iso8601": "2026-02-07T17:00:00+0000" },
        "goalDuration": { "millis": 28800000, "friendly": "8h" },
        "elapsedTime": { "millis": 3600000, "friendly": "1h" },
        "remainingTime": { "millis": 25200000, "friendly": "7h" },
        "breached": false,
        "paused": false,
        "withinCalendarHours": true
      },
      "completedCycles": []
    }
  ]
}
```

## Customers

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-customer/

```
POST /rest/servicedeskapi/customer                                          # Create customer
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/customer              # List customers
POST /rest/servicedeskapi/servicedesk/{serviceDeskId}/customer              # Add customer to SD
DELETE /rest/servicedeskapi/servicedesk/{serviceDeskId}/customer            # Remove customer
```

### Create Customer

```json
POST /rest/servicedeskapi/customer
{
  "email": "customer@example.com",
  "displayName": "Jane Smith"
}
```

### Add Existing Customer to Service Desk

```json
POST /rest/servicedeskapi/servicedesk/{serviceDeskId}/customer
{
  "accountIds": ["5b10ac8d..."]
}
```

## Organizations

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-organization/

```
GET    /rest/servicedeskapi/organization                                # List all orgs
GET    /rest/servicedeskapi/organization/{organizationId}               # Get org
POST   /rest/servicedeskapi/organization                                # Create org
DELETE /rest/servicedeskapi/organization/{organizationId}               # Delete org
GET    /rest/servicedeskapi/organization/{organizationId}/property      # Get org properties
```

### Organization-Service Desk Mapping

```
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/organization                     # List orgs in SD
POST /rest/servicedeskapi/servicedesk/{serviceDeskId}/organization                     # Add org to SD
DELETE /rest/servicedeskapi/servicedesk/{serviceDeskId}/organization/{organizationId}   # Remove org
```

### Organization Members

```
GET  /rest/servicedeskapi/organization/{organizationId}/user           # List org members
POST /rest/servicedeskapi/organization/{organizationId}/user           # Add members
DELETE /rest/servicedeskapi/organization/{organizationId}/user         # Remove members
```

### Create Organization

```json
POST /rest/servicedeskapi/organization
{
  "name": "Acme Corporation"
}
```

### Add Members to Organization

```json
POST /rest/servicedeskapi/organization/{organizationId}/user
{
  "accountIds": ["5b10ac8d...", "5b10ac8e..."]
}
```

## Knowledge Base

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-knowledgebase/

```
GET  /rest/servicedeskapi/knowledgebase/article                          # List articles
GET  /rest/servicedeskapi/knowledgebase/article?query=password           # Search articles
GET  /rest/servicedeskapi/servicedesk/{serviceDeskId}/knowledgebase/article  # Articles for SD
```

**Note:** Knowledge base articles are typically managed via Confluence. The JSM API provides read access for portal display.

## Feedback

> Docs: https://developer.atlassian.com/cloud/jira/service-desk/rest/api-group-request/#api-rest-servicedeskapi-request-issueidorkey-feedback-post

```
POST /rest/servicedeskapi/request/{issueIdOrKey}/feedback
{
  "rating": 5,
  "comment": { "body": "Great support!" },
  "type": "csat"
}
```

```
GET  /rest/servicedeskapi/request/{issueIdOrKey}/feedback      # Get feedback
DELETE /rest/servicedeskapi/request/{issueIdOrKey}/feedback     # Delete feedback
```

## Assets (CMDB) API

> **Official docs:** https://developer.atlassian.com/cloud/assets/rest/
> **Base URL:** `https://api.atlassian.com/jsm/assets/workspace/{workspaceId}/v1`

### Get Workspace ID

```
GET /rest/servicedeskapi/assets/workspace
```

### Object Types

```
GET  /jsm/assets/workspace/{workspaceId}/v1/objecttype/list            # List object types
GET  /jsm/assets/workspace/{workspaceId}/v1/objecttype/{objectTypeId}  # Get object type
```

### Objects (Assets)

```
GET  /jsm/assets/workspace/{workspaceId}/v1/object/{objectId}          # Get object
POST /jsm/assets/workspace/{workspaceId}/v1/object/create              # Create object
PUT  /jsm/assets/workspace/{workspaceId}/v1/object/{objectId}          # Update object
DELETE /jsm/assets/workspace/{workspaceId}/v1/object/{objectId}        # Delete object
```

### Search Objects (AQL — Assets Query Language)

```json
POST /jsm/assets/workspace/{workspaceId}/v1/object/aql
{
  "qlQuery": "objectType = \"Laptop\" AND Status = \"In Use\"",
  "maxResults": 50,
  "startAt": 0
}
```

### Object Schemas

```
GET  /jsm/assets/workspace/{workspaceId}/v1/objectschema/list          # List schemas
GET  /jsm/assets/workspace/{workspaceId}/v1/objectschema/{schemaId}    # Get schema
```

## Pagination (JSM API)

JSM uses `start` and `limit` (NOT `startAt`/`maxResults`):

```
GET /rest/servicedeskapi/request?start=0&limit=50

// Response
{
  "size": 50,
  "start": 0,
  "limit": 50,
  "isLastPage": false,
  "values": [...]
}
```

## JSM Ops (Incident Management)

> **Official docs:** https://developer.atlassian.com/cloud/jira/service-desk-ops/rest/

```
GET  /rest/api/3/ops/services                                    # List services
GET  /rest/api/3/ops/services/{serviceId}                        # Get service
POST /rest/api/3/ops/services                                    # Create service
GET  /rest/api/3/ops/services/{serviceId}/incidents              # List incidents
POST /rest/api/3/ops/incidents                                   # Create incident
```

## Quick Reference — All JSM Endpoints

| Category           | Method | Endpoint                                                    |
| ------------------ | ------ | ----------------------------------------------------------- |
| **Service Desk**   | GET    | `/rest/servicedeskapi/servicedesk`                          |
| **Request Type**   | GET    | `/rest/servicedeskapi/servicedesk/{sdId}/requesttype`       |
| **Create Request** | POST   | `/rest/servicedeskapi/request`                              |
| **Get Request**    | GET    | `/rest/servicedeskapi/request/{issueKey}`                   |
| **My Requests**    | GET    | `/rest/servicedeskapi/request`                              |
| **Comments**       | POST   | `/rest/servicedeskapi/request/{issueKey}/comment`           |
| **Transitions**    | POST   | `/rest/servicedeskapi/request/{issueKey}/transition`        |
| **Attachments**    | POST   | `/rest/servicedeskapi/request/{issueKey}/attachment`        |
| **Participants**   | POST   | `/rest/servicedeskapi/request/{issueKey}/participant`       |
| **SLA**            | GET    | `/rest/servicedeskapi/request/{issueKey}/sla`               |
| **Queues**         | GET    | `/rest/servicedeskapi/servicedesk/{sdId}/queue`             |
| **Queue Issues**   | GET    | `/rest/servicedeskapi/servicedesk/{sdId}/queue/{qId}/issue` |
| **Customers**      | POST   | `/rest/servicedeskapi/customer`                             |
| **Organizations**  | POST   | `/rest/servicedeskapi/organization`                         |
| **Org Members**    | POST   | `/rest/servicedeskapi/organization/{orgId}/user`            |
| **Knowledge Base** | GET    | `/rest/servicedeskapi/knowledgebase/article`                |
| **Feedback**       | POST   | `/rest/servicedeskapi/request/{issueKey}/feedback`          |
| **Assets Search**  | POST   | `/jsm/assets/workspace/{wsId}/v1/object/aql`                |
