"""
Control flow analysis for code.
"""

from typing import Dict, Any, List, Set
from tree_sitter import Node
import networkx as nx

from app.core.logging import logger
from app.analysis.parser import CodeParser


class ControlFlowAnalyzer:
    """Analyzer for control flow in code."""
    
    def __init__(self):
        """Initialize control flow analyzer."""
        self.parser = CodeParser()
        logger.info("ControlFlowAnalyzer initialized")
    
    def analyze(self, code: str, language: str) -> Dict[str, Any]:
        """
        Analyze control flow.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            Dict: Control flow analysis
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return {
                "success": False,
                "error": "Failed to parse code"
            }
        
        # Build control flow graph
        cfg = self._build_cfg(root, code, language)
        
        # Analyze paths
        paths = self._analyze_paths(cfg)
        
        return {
            "success": True,
            "node_count": cfg.number_of_nodes(),
            "edge_count": cfg.number_of_edges(),
            "paths": paths,
            "has_cycles": self._has_cycles(cfg),
            "unreachable_code": self._find_unreachable(cfg)
        }
    
    def _build_cfg(self, root: Node, code: str, language: str) -> nx.DiGraph:
        """Build control flow graph."""
        cfg = nx.DiGraph()
        
        # Add entry node
        cfg.add_node("entry", type="entry")
        
        # Process statements
        statements = self._get_statements(root, language)
        
        prev_node = "entry"
        for i, stmt in enumerate(statements):
            node_id = f"stmt_{i}"
            stmt_type = stmt.type
            
            cfg.add_node(node_id, type=stmt_type, line=stmt.start_point[0] + 1)
            cfg.add_edge(prev_node, node_id)
            
            prev_node = node_id
        
        # Add exit node
        cfg.add_node("exit", type="exit")
        if prev_node != "entry":
            cfg.add_edge(prev_node, "exit")
        
        return cfg
    
    def _get_statements(self, root: Node, language: str) -> List[Node]:
        """Get all statement nodes."""
        statement_types = [
            "expression_statement",
            "declaration",
            "if_statement",
            "while_statement",
            "for_statement",
            "return_statement",
            "assignment"
        ]
        
        statements = []
        for stmt_type in statement_types:
            statements.extend(self.parser.find_nodes_by_type(root, stmt_type))
        
        # Sort by line number
        statements.sort(key=lambda n: n.start_point[0])
        
        return statements
    
    def _analyze_paths(self, cfg: nx.DiGraph) -> Dict[str, int]:
        """Analyze execution paths."""
        try:
            # Count paths from entry to exit
            if "entry" in cfg and "exit" in cfg:
                paths = list(nx.all_simple_paths(cfg, "entry", "exit"))
                return {
                    "total_paths": len(paths),
                    "max_path_length": max(len(p) for p in paths) if paths else 0,
                    "min_path_length": min(len(p) for p in paths) if paths else 0
                }
        except Exception as e:
            logger.warning(f"Path analysis failed: {e}")
        
        return {
            "total_paths": 0,
            "max_path_length": 0,
            "min_path_length": 0
        }
    
    def _has_cycles(self, cfg: nx.DiGraph) -> bool:
        """Check if CFG has cycles (loops)."""
        try:
            cycles = list(nx.simple_cycles(cfg))
            return len(cycles) > 0
        except Exception:
            return False
    
    def _find_unreachable(self, cfg: nx.DiGraph) -> List[str]:
        """Find unreachable nodes."""
        if "entry" not in cfg:
            return []
        
        try:
            reachable = nx.descendants(cfg, "entry")
            reachable.add("entry")
            
            all_nodes = set(cfg.nodes())
            unreachable = all_nodes - reachable
            
            return list(unreachable)
        except Exception:
            return []
    
    def get_complexity_from_cfg(self, code: str, language: str) -> int:
        """
        Calculate cyclomatic complexity from CFG.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            int: Cyclomatic complexity
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return 1
        
        cfg = self._build_cfg(root, code, language)
        
        # M = E - N + 2P
        # E = edges, N = nodes, P = connected components
        edges = cfg.number_of_edges()
        nodes = cfg.number_of_nodes()
        components = nx.number_weakly_connected_components(cfg)
        
        complexity = edges - nodes + 2 * components
        
        return max(1, complexity)
