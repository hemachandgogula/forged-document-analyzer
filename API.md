# API Documentation

## Base URL

```
https://api.example.com/api/v1
```

## Authentication

Most endpoints require authentication via JWT token in the Authorization header:

```
Authorization: Bearer <access_token>
```

## Response Format

All responses follow this structure:

### Success Response
```json
{
  "data": { ... },
  "message": "Success"
}
```

### Error Response
```json
{
  "detail": "Error message"
}
```

---

## Endpoints

### Authentication

#### Login
Authenticates a user and returns access and refresh tokens.

**Endpoint:** `POST /auth/login`

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response (200 OK):**
```json
{
  "access_token": "string",
  "refresh_token": "string",
  "token_type": "bearer",
  "expires_in": 1800
}
```

---

#### Get Current User
Returns information about the currently authenticated user.

**Endpoint:** `GET /auth/me`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "role": "analyst",
  "status": "active",
  "tenant_id": "uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### Logout
Logs out the current user (invalidates token on client side).

**Endpoint:** `POST /auth/logout`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (204 No Content)**

---

### Tenants

#### Create Tenant
Creates a new tenant. Requires admin role.

**Endpoint:** `POST /tenants/`

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "name": "Organization Name",
  "slug": "org-slug",
  "contact_email": "admin@org.com",
  "max_users": 10,
  "max_documents": 1000
}
```

**Response (201 Created):**
```json
{
  "id": "uuid",
  "name": "Organization Name",
  "slug": "org-slug",
  "contact_email": "admin@org.com",
  "max_users": 10,
  "max_documents": 1000,
  "status": "active",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### Get Tenant
Retrieves tenant information by ID.

**Endpoint:** `GET /tenants/{tenant_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "name": "Organization Name",
  "slug": "org-slug",
  "contact_email": "admin@org.com",
  "max_users": 10,
  "max_documents": 1000,
  "status": "active",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### Update Tenant
Updates tenant information. Requires admin role.

**Endpoint:** `PUT /tenants/{tenant_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "name": "Updated Organization Name",
  "contact_email": "newadmin@org.com",
  "max_users": 20,
  "max_documents": 2000,
  "status": "active"
}
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "name": "Updated Organization Name",
  "slug": "org-slug",
  "contact_email": "newadmin@org.com",
  "max_users": 20,
  "max_documents": 2000,
  "status": "active",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### Users

#### Create User
Creates a new user. Requires admin role.

**Endpoint:** `POST /users/`

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "SecurePass123",
  "full_name": "New User",
  "role": "analyst",
  "tenant_id": "uuid"
}
```

**Response (201 Created):**
```json
{
  "id": "uuid",
  "email": "newuser@example.com",
  "username": "newuser",
  "full_name": "New User",
  "role": "analyst",
  "status": "active",
  "tenant_id": "uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### Get My User Info
Returns current user's information.

**Endpoint:** `GET /users/me`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "role": "analyst",
  "status": "active",
  "tenant_id": "uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### Get User
Retrieves user information by ID.

**Endpoint:** `GET /users/{user_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "role": "analyst",
  "status": "active",
  "tenant_id": "uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### Update User
Updates user information.

**Endpoint:** `PUT /users/{user_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "full_name": "Updated Name",
  "role": "admin",
  "status": "active"
}
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "username",
  "full_name": "Updated Name",
  "role": "admin",
  "status": "active",
  "tenant_id": "uuid",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### Documents

#### Upload Document
Uploads a document for forgery detection analysis. Analysis runs in background.

**Endpoint:** `POST /documents/upload`

**Headers:**
```
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**Request Body:**
```
file: <binary file>
```

**Response (201 Created):**
```json
{
  "id": "uuid",
  "filename": "unique-filename.jpg",
  "original_filename": "document.jpg",
  "file_path": "/uploads/tenant/unique-filename.jpg",
  "file_size": 1024000,
  "file_type": "jpg",
  "mime_type": "image/jpeg",
  "status": "uploaded",
  "risk_score": 0,
  "risk_level": "low",
  "confidence": 0.0,
  "analysis_results": null,
  "detected_anomalies": null,
  "metadata": null,
  "processing_time_ms": null,
  "error_message": null,
  "tenant_id": "uuid",
  "uploaded_by": "uuid",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### List Documents
Lists documents for the current tenant with pagination and filtering.

**Endpoint:** `GET /documents/`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `skip` (integer, default: 0) - Number of records to skip
- `limit` (integer, default: 100, max: 100) - Number of records to return
- `status_filter` (string, optional) - Filter by status (uploaded, processing, analyzed, failed)

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "uuid",
      "filename": "document.jpg",
      "original_filename": "document.jpg",
      "file_path": "/uploads/tenant/document.jpg",
      "file_size": 1024000,
      "file_type": "jpg",
      "mime_type": "image/jpeg",
      "status": "analyzed",
      "risk_score": 75,
      "risk_level": "high",
      "confidence": 0.85,
      "analysis_results": { ... },
      "detected_anomalies": [ ... ],
      "metadata": null,
      "processing_time_ms": 1500,
      "error_message": null,
      "tenant_id": "uuid",
      "uploaded_by": "uuid",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 10,
  "page": 1,
  "page_size": 100,
  "total_pages": 1
}
```

---

#### Get Document
Retrieves document details by ID.

**Endpoint:** `GET /documents/{document_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "filename": "document.jpg",
  "original_filename": "document.jpg",
  "file_path": "/uploads/tenant/document.jpg",
  "file_size": 1024000,
  "file_type": "jpg",
  "mime_type": "image/jpeg",
  "status": "analyzed",
  "risk_score": 75,
  "risk_level": "high",
  "confidence": 0.85,
  "analysis_results": {
    "file_type": "image",
    "checks": {
      "compression_analysis": { ... },
      "noise_analysis": { ... },
      "ela_analysis": { ... },
      "cfa_analysis": { ... },
      "edge_analysis": { ... }
    },
    "anomalies": [ ... ]
  },
  "detected_anomalies": [
    {
      "type": "ela_analysis",
      "severity": "high",
      "description": "High error levels detected - possible manipulation",
      "confidence": 0.9
    }
  ],
  "metadata": null,
  "processing_time_ms": 1500,
  "error_message": null,
  "tenant_id": "uuid",
  "uploaded_by": "uuid",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

#### Analyze Document
Triggers forgery detection analysis on a document.

**Endpoint:** `POST /documents/{document_id}/analyze`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "document_id": "uuid",
  "status": "analyzed",
  "risk_score": 75,
  "risk_level": "high",
  "confidence": 0.85,
  "analysis_results": {
    "file_type": "image",
    "checks": { ... }
  },
  "detected_anomalies": [
    {
      "type": "ela_analysis",
      "severity": "high",
      "description": "High error levels detected - possible manipulation",
      "confidence": 0.9
    }
  ],
  "processing_time_ms": 1500,
  "message": "Document analyzed. Risk level: high"
}
```

---

#### Delete Document
Deletes a document and its file.

**Endpoint:** `DELETE /documents/{document_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (204 No Content)**

---

### Audit Logs

#### List Audit Logs
Lists audit logs for the current tenant with pagination and filtering.

**Endpoint:** `GET /audit/`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `skip` (integer, default: 0) - Number of records to skip
- `limit` (integer, default: 100, max: 100) - Number of records to return
- `action_type` (string, optional) - Filter by action type
- `user_id` (string, optional) - Filter by user ID

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "uuid",
      "action_type": "document_upload",
      "action_description": null,
      "actor_id": "uuid",
      "actor_email": "user@example.com",
      "actor_role": "analyst",
      "resource_type": "document",
      "resource_id": "uuid",
      "tenant_id": "uuid",
      "document_id": "uuid",
      "ip_address": "192.168.1.1",
      "user_agent": "Mozilla/5.0...",
      "request_data": null,
      "response_data": { ... },
      "error_message": null,
      "status_code": 201,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 100,
  "total_pages": 1
}
```

---

#### Get Document Audit Logs
Retrieves audit logs for a specific document.

**Endpoint:** `GET /audit/document/{document_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `skip` (integer, default: 0) - Number of records to skip
- `limit` (integer, default: 100, max: 100) - Number of records to return

**Response (200 OK):**
```json
{
  "items": [ ... ],
  "total": 10,
  "page": 1,
  "page_size": 100,
  "total_pages": 1
}
```

---

#### Get User Audit Logs
Retrieves audit logs for a specific user.

**Endpoint:** `GET /audit/user/{user_id}`

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `skip` (integer, default: 0) - Number of records to skip
- `limit` (integer, default: 100, max: 100) - Number of records to return

**Response (200 OK):**
```json
{
  "items": [ ... ],
  "total": 25,
  "page": 1,
  "page_size": 100,
  "total_pages": 1
}
```

---

#### Clean Up Old Logs
Deletes old audit logs based on retention policy. Requires admin role.

**Endpoint:** `DELETE /audit/cleanup`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "message": "Deleted 150 old audit logs"
}
```

---

## Error Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 201 | Created |
| 204 | No Content |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 413 | Payload Too Large |
| 415 | Unsupported Media Type |
| 422 | Validation Error |
| 429 | Too Many Requests |
| 500 | Internal Server Error |

## Action Types for Audit Logs

| Action Type | Description |
|-------------|-------------|
| `document_upload` | Document uploaded |
| `document_analyze` | Document analyzed |
| `document_delete` | Document deleted |
| `document_view` | Document viewed |
| `document_download` | Document downloaded |
| `user_login` | User logged in |
| `user_logout` | User logged out |
| `user_create` | User created |
| `user_update` | User updated |
| `user_delete` | User deleted |
| `tenant_create` | Tenant created |
| `tenant_update` | Tenant updated |
| `tenant_delete` | Tenant deleted |
| `system_error` | System error occurred |
| `system_config_change` | Configuration changed |
| `api_access` | API accessed |

## Risk Levels

| Risk Level | Score Range | Description |
|------------|-------------|-------------|
| Low | 0-49 | Document appears authentic |
| Medium | 50-79 | Document needs review |
| High | 80-100 | Document likely forged |

## User Roles

| Role | Permissions |
|------|-------------|
| Viewer | View documents and audit logs |
| Analyst | All viewer permissions + upload and analyze documents |
| Admin | All analyst permissions + manage tenants and users |
