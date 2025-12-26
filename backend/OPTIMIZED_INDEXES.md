# TICKETS MODULE - QUERY PATTERN TO INDEX MAPPING

## ACTUAL QUERY PATTERNS FROM CODE

### 1. LIST TICKETS (Most Common)
```sql
-- Pattern: Filter + Sort
SELECT * FROM tickets 
WHERE status IN ('open', 'in_progress') 
ORDER BY created_at DESC 
LIMIT 20;

-- Required Index:
ix_tickets_status_created_desc (status, created_at DESC)
```

### 2. USER'S ASSIGNED TICKETS
```sql
-- Pattern: User + Status + Priority Sort
SELECT * FROM tickets 
WHERE assigned_to = 123 AND status = 'in_progress' 
ORDER BY priority DESC, created_at DESC 
LIMIT 20;

-- Required Index:
ix_tickets_assigned_status_priority_created (assigned_to, status, priority DESC, created_at DESC)
```

### 3. USER'S CREATED TICKETS
```sql
-- Pattern: Creator + Status + Time Sort
SELECT * FROM tickets 
WHERE created_by = 123 AND status = 'open' 
ORDER BY created_at DESC 
LIMIT 20;

-- Required Index:
ix_tickets_created_by_status_created (created_by, status, created_at DESC)
```

### 4. CATEGORY FILTERING
```sql
-- Pattern: Category + Status + Time Sort
SELECT * FROM tickets 
WHERE category_id = 1 AND status = 'open' 
ORDER BY created_at DESC 
LIMIT 20;

-- Required Index:
ix_tickets_category_status_created (category_id, status, created_at DESC)
```

### 5. SLA MONITORING (Overdue)
```sql
-- Pattern: Due Date Range + Status
SELECT * FROM tickets 
WHERE due_at < NOW() AND status IN ('open', 'in_progress') 
ORDER BY due_at ASC 
LIMIT 100;

-- Required Index:
ix_tickets_due_status_asc (due_at, status)
```

### 6. CURSOR PAGINATION
```sql
-- Pattern: Cursor + Filter + Sort
SELECT * FROM tickets 
WHERE status = 'open' 
  AND (created_at < '2024-01-01' OR (created_at = '2024-01-01' AND id < 1000))
ORDER BY created_at DESC, id DESC 
LIMIT 20;

-- Required Index:
ix_tickets_status_created_id_desc (status, created_at DESC, id DESC)
```

### 7. DASHBOARD STATS (Aggregation)
```sql
-- Pattern: Full table aggregation
SELECT 
  COUNT(*) FILTER (WHERE status = 'open') as open,
  COUNT(*) FILTER (WHERE priority = 'critical') as critical
FROM tickets;

-- Index: Not needed (full scan acceptable for aggregation)
```

## FINAL OPTIMIZED INDEX SET

### PRIMARY INDEXES (Essential)
1. `ix_tickets_status_created_id_desc` - Main list + cursor pagination
2. `ix_tickets_assigned_status_priority_created` - User assigned tickets
3. `ix_tickets_created_by_status_created` - User created tickets  
4. `ix_tickets_category_status_created` - Category filtering
5. `ix_tickets_due_status` - SLA monitoring

### FOREIGN KEY INDEXES (Required)
6. `ix_tickets_category_id` - FK lookup
7. `ix_tickets_created_by` - FK lookup  
8. `ix_tickets_assigned_to` - FK lookup

### REMOVED INDEXES (Duplicates/Unused)
- ❌ `ix_tickets_status` - Covered by composite indexes
- ❌ `ix_tickets_priority` - Rarely filtered alone
- ❌ `ix_tickets_created_at` - Covered by composite indexes
- ❌ `ix_tickets_due_at` - Covered by ix_tickets_due_status

## WRITE PERFORMANCE IMPACT
- **8 indexes total** (vs 14 previously)
- **~40% fewer indexes** = faster INSERTs/UPDATEs
- **All indexes match real query patterns**