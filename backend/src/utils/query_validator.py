"""
Query Performance Validation Utility

This module provides tools to validate that queries use proper indexes
and avoid performance anti-patterns like table scans.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from typing import Dict, List, Any, Optional
import logging
import json

logger = logging.getLogger(__name__)

class QueryPerformanceValidator:
    """Validates query performance using EXPLAIN ANALYZE"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def explain_query(self, query: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Get EXPLAIN ANALYZE output for a query"""
        explain_query = f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query}"
        
        result = await self.session.execute(text(explain_query), params or {})
        explain_output = result.scalar()
        
        return explain_output[0] if explain_output else {}
    
    async def validate_query_performance(
        self, 
        query: str, 
        params: Optional[Dict] = None,
        max_cost: float = 1000.0,
        allow_seq_scan: bool = False
    ) -> Dict[str, Any]:
        """
        Validate query performance and return analysis
        
        Args:
            query: SQL query to analyze
            params: Query parameters
            max_cost: Maximum acceptable query cost
            allow_seq_scan: Whether sequential scans are allowed
            
        Returns:
            Dict with validation results and recommendations
        """
        try:
            explain_data = await self.explain_query(query, params)
            plan = explain_data.get("Plan", {})
            
            analysis = {
                "query": query,
                "total_cost": plan.get("Total Cost", 0),
                "execution_time": explain_data.get("Execution Time", 0),
                "planning_time": explain_data.get("Planning Time", 0),
                "uses_index": False,
                "has_seq_scan": False,
                "warnings": [],
                "recommendations": [],
                "performance_grade": "A"
            }
            
            # Analyze the execution plan
            self._analyze_plan_node(plan, analysis)
            
            # Performance validation
            if analysis["total_cost"] > max_cost:
                analysis["warnings"].append(f"High query cost: {analysis['total_cost']:.2f}")
                analysis["performance_grade"] = "D"
            
            if analysis["has_seq_scan"] and not allow_seq_scan:
                analysis["warnings"].append("Sequential scan detected - consider adding indexes")
                analysis["performance_grade"] = "C"
            
            if not analysis["uses_index"] and not allow_seq_scan:
                analysis["warnings"].append("No index usage detected")
                analysis["performance_grade"] = "D"
            
            # Generate recommendations
            self._generate_recommendations(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error validating query performance: {e}")
            return {
                "error": str(e),
                "query": query,
                "performance_grade": "F"
            }
    
    def _analyze_plan_node(self, node: Dict[str, Any], analysis: Dict[str, Any]):
        """Recursively analyze execution plan nodes"""
        node_type = node.get("Node Type", "")
        
        # Check for index usage
        if "Index" in node_type:
            analysis["uses_index"] = True
            if node_type == "Index Scan":
                analysis["recommendations"].append(
                    f"Good: Using index scan on {node.get('Index Name', 'unknown')}"
                )
        
        # Check for sequential scans
        if node_type == "Seq Scan":
            analysis["has_seq_scan"] = True
            table_name = node.get("Relation Name", "unknown")
            analysis["warnings"].append(f"Sequential scan on table: {table_name}")
        
        # Check for sorts
        if node_type == "Sort":
            sort_key = node.get("Sort Key", [])
            if node.get("Sort Method") == "external sort":
                analysis["warnings"].append("External sort detected - consider increasing work_mem")
            analysis["recommendations"].append(
                f"Sort operation on: {', '.join(sort_key) if sort_key else 'unknown'}"
            )
        
        # Analyze child nodes
        for child in node.get("Plans", []):
            self._analyze_plan_node(child, analysis)
    
    def _generate_recommendations(self, analysis: Dict[str, Any]):
        """Generate performance recommendations"""
        if analysis["has_seq_scan"]:
            analysis["recommendations"].append(
                "Consider adding indexes on frequently filtered columns"
            )
        
        if analysis["total_cost"] > 1000:
            analysis["recommendations"].append(
                "High cost query - consider query optimization or caching"
            )
        
        if analysis["execution_time"] > 100:  # ms
            analysis["recommendations"].append(
                "Slow execution time - review query and indexes"
            )

# Validation queries for tickets module - MATCHES REAL QUERY PATTERNS
VALIDATION_QUERIES = {
    "main_list_with_cursor": {
        "query": """
            SELECT id, title, status, priority, created_at 
            FROM tickets 
            WHERE status = :status 
            ORDER BY created_at DESC, id DESC 
            LIMIT 20
        """,
        "params": {"status": "open"},
        "expected_index": "ix_tickets_status_created_id_desc",
        "max_cost": 50.0
    },
    
    "user_assigned_tickets": {
        "query": """
            SELECT id, title, status, priority, created_at 
            FROM tickets 
            WHERE assigned_to = :user_id AND status = :status 
            ORDER BY priority DESC, created_at DESC 
            LIMIT 20
        """,
        "params": {"user_id": 123, "status": "in_progress"},
        "expected_index": "ix_tickets_assigned_status_priority_created",
        "max_cost": 30.0
    },
    
    "user_created_tickets": {
        "query": """
            SELECT id, title, status, created_at 
            FROM tickets 
            WHERE created_by = :user_id AND status = :status 
            ORDER BY created_at DESC 
            LIMIT 10
        """,
        "params": {"user_id": 123, "status": "open"},
        "expected_index": "ix_tickets_created_by_status_created",
        "max_cost": 25.0
    },
    
    "category_filtering": {
        "query": """
            SELECT id, title, status, created_at 
            FROM tickets 
            WHERE category_id = :category_id AND status = :status 
            ORDER BY created_at DESC 
            LIMIT 20
        """,
        "params": {"category_id": 1, "status": "open"},
        "expected_index": "ix_tickets_category_status_created",
        "max_cost": 40.0
    },
    
    "sla_overdue_tickets": {
        "query": """
            SELECT id, title, due_at, status 
            FROM tickets 
            WHERE due_at < NOW() AND status IN ('open', 'in_progress') 
            ORDER BY due_at ASC 
            LIMIT 100
        """,
        "params": {},
        "expected_index": "ix_tickets_due_status",
        "max_cost": 100.0
    },
    
    "dashboard_stats": {
        "query": """
            SELECT 
                COUNT(*) as total,
                COUNT(*) FILTER (WHERE status = 'open') as open,
                COUNT(*) FILTER (WHERE status = 'in_progress') as in_progress,
                COUNT(*) FILTER (WHERE priority = 'critical') as critical
            FROM tickets
        """,
        "params": {},
        "allow_seq_scan": True,  # Aggregation queries may need full scan
        "max_cost": 500.0
    }
}

async def validate_tickets_queries(session: AsyncSession) -> Dict[str, Any]:
    """Validate all critical ticket queries"""
    validator = QueryPerformanceValidator(session)
    results = {}
    
    for query_name, config in VALIDATION_QUERIES.items():
        logger.info(f"Validating query: {query_name}")
        
        result = await validator.validate_query_performance(
            config["query"],
            config.get("params", {}),
            config.get("max_cost", 1000.0),
            config.get("allow_seq_scan", False)
        )
        
        results[query_name] = result
    
    return results