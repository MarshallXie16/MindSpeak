# Lessons Learned

> **Purpose**: Prevent repeat mistakes by documenting significant bugs, their root causes, and solutions.  
> **Rule**: Add entries for non-trivial bugs only. Skip linter issues, typos, and simple fixes.  
> **Last Updated**: [DATE]

---

## Quick Index

| Category | Count | Last Entry |
|----------|-------|------------|
| [Database](#database) | 0 | — |
| [Authentication](#authentication) | 0 | — |
| [API](#api) | 0 | — |
| [Frontend](#frontend) | 0 | — |
| [Dependencies](#dependencies) | 0 | — |
| [DevOps](#devops) | 0 | — |
| [Testing](#testing) | 0 | — |
| [Architecture](#architecture) | 0 | — |

---

## Database

### DB-001: [Short Title] — [DATE]

**Symptom**: [What you observed - error messages, behavior]

**Root Cause**: [The actual underlying issue]

**Solution**: [How it was fixed]

**Prevention**: [How to avoid this in the future - could be a checklist item, pattern to follow, or test to write]

**Related Files**: `path/to/file.ts`

---

## Authentication

### AUTH-001: [Short Title] — [DATE]

**Symptom**: 

**Root Cause**: 

**Solution**: 

**Prevention**: 

---

## API

### API-001: [Short Title] — [DATE]

**Symptom**: 

**Root Cause**: 

**Solution**: 

**Prevention**: 

---

## Frontend

### FE-001: [Short Title] — [DATE]

**Symptom**: 

**Root Cause**: 

**Solution**: 

**Prevention**: 

---

## Dependencies

### DEP-001: [Short Title] — [DATE]

**Symptom**: 

**Root Cause**: 

**Solution**: 

**Prevention**: 

---

## DevOps

### OPS-001: [Short Title] — [DATE]

**Symptom**: 

**Root Cause**: 

**Solution**: 

**Prevention**: 

---

## Testing

### TEST-001: [Short Title] — [DATE]

**Symptom**: 

**Root Cause**: 

**Solution**: 

**Prevention**: 

---

## Architecture

### ARCH-001: [Short Title] — [DATE]

**Symptom**: 

**Root Cause**: 

**Solution**: 

**Prevention**: 

---

## Example Entry

Here's a well-documented lesson for reference:

### DB-EXAMPLE: Connection Pool Exhaustion — 2024-01-15

**Symptom**: API requests timing out after ~5 minutes of high load. Error: `PrismaClientKnownRequestError: Timed out fetching a new connection from the connection pool`.

**Root Cause**: Default Prisma connection pool size (10) was too small for concurrent request volume. Long-running transactions weren't releasing connections promptly.

**Solution**: 
1. Increased pool size to 20 in `DATABASE_URL`: `?connection_limit=20`
2. Added connection timeout: `?pool_timeout=10`
3. Refactored long transaction in `subscriptionService.ts` to release connection faster

**Prevention**: 
- Monitor active connections in production (added Datadog metric)
- Alert when pool usage > 80%
- Review any transaction that holds connection > 5 seconds
- Load test before deploying features that increase DB load

**Related Files**: `prisma/schema.prisma`, `src/server/services/subscriptionService.ts`

---

## Patterns to Avoid

*Quick reference for anti-patterns discovered*

| ❌ Don't | ✅ Do Instead | Learned From |
|----------|---------------|--------------|
| [Anti-pattern] | [Correct approach] | [Lesson ID] |

---

## Checklist Additions

*New items to add to quality checklists based on lessons*

| Checklist | New Item | Source |
|-----------|----------|--------|
| Pre-deploy | [New check] | [Lesson ID] |
| Code review | [New check] | [Lesson ID] |

---

*Keep this document concise. If a category grows beyond 10 entries, consider consolidating older lessons into summary patterns.*
