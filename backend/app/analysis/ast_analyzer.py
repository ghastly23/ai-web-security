"""
AST-based vulnerability pattern analyzer.
"""

from typing import List, Dict, Any, Optional
from tree_sitter import Node

from app.core.logging import logger
from app.analysis.parser import CodeParser


class ASTAnalyzer:
    """Analyzer for vulnerability patterns in AST."""
    
    # Dangerous function patterns by language
    DANGEROUS_FUNCTIONS = {
        "c": {
            "buffer_overflow": ["strcpy", "strcat", "sprintf", "gets", "scanf"],
            "command_injection": ["system", "popen", "exec"],
            "memory_leak": ["malloc", "calloc", "realloc"],
        },
        "cpp": {
            "buffer_overflow": ["strcpy", "strcat", "sprintf", "gets"],
            "command_injection": ["system", "popen", "exec"],
            "memory_leak": ["new", "malloc"],
        },
        "python": {
            "command_injection": ["eval", "exec", "os.system", "subprocess.call"],
            "sql_injection": ["execute", "executemany"],
            "deserialization": ["pickle.loads", "yaml.load"],
        },
        "javascript": {
            "xss": ["innerHTML", "document.write", "eval"],
            "command_injection": ["eval", "exec"],
        },
        "java": {
            "sql_injection": ["executeQuery", "executeUpdate"],
            "command_injection": ["Runtime.exec", "ProcessBuilder"],
        }
    }
    
    def __init__(self):
        """Initialize AST analyzer."""
        self.parser = CodeParser()
        logger.info("ASTAnalyzer initialized")
    
    def analyze(self, code: str, language: str) -> Dict[str, Any]:
        """
        Analyze code for vulnerability patterns.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            Dict: Analysis results
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return {
                "success": False,
                "error": "Failed to parse code"
            }
        
        # Extract patterns
        dangerous_calls = self._find_dangerous_calls(root, code, language)
        unsafe_patterns = self._find_unsafe_patterns(root, code, language)
        complexity = self._calculate_complexity(root)
        
        return {
            "success": True,
            "dangerous_calls": dangerous_calls,
            "unsafe_patterns": unsafe_patterns,
            "complexity": complexity,
            "total_nodes": self._count_nodes(root),
            "function_count": len(self.parser.get_function_nodes(root, language))
        }
    
    def _find_dangerous_calls(
        self,
        root: Node,
        code: str,
        language: str
    ) -> List[Dict[str, Any]]:
        """Find dangerous function calls."""
        dangerous_funcs = self.DANGEROUS_FUNCTIONS.get(language.lower(), {})
        call_nodes = self.parser.get_call_nodes(root, language)
        
        results = []
        for call_node in call_nodes:
            call_text = self.parser.get_node_text(call_node, code)
            
            for vuln_type, func_list in dangerous_funcs.items():
                for func_name in func_list:
                    if func_name in call_text:
                        results.append({
                            "function": func_name,
                            "vulnerability_type": vuln_type,
                            "line": call_node.start_point[0] + 1,
                            "text": call_text[:100]
                        })
        
        return results
    
    def _find_unsafe_patterns(
        self,
        root: Node,
        code: str,
        language: str
    ) -> List[Dict[str, Any]]:
        """Find unsafe coding patterns."""
        patterns = []
        
        # Check for null pointer dereferences (C/C++)
        if language.lower() in ["c", "cpp"]:
            pointer_nodes = self.parser.find_nodes_by_type(root, "pointer_expression")
            for node in pointer_nodes:
                patterns.append({
                    "pattern": "pointer_dereference",
                    "line": node.start_point[0] + 1,
                    "severity": "medium"
                })
        
        # Check for string concatenation in SQL (Python)
        if language.lower() == "python":
            binary_nodes = self.parser.find_nodes_by_type(root, "binary_operator")
            for node in binary_nodes:
                text = self.parser.get_node_text(node, code)
                if "SELECT" in text or "INSERT" in text:
                    patterns.append({
                        "pattern": "sql_concatenation",
                        "line": node.start_point[0] + 1,
                        "severity": "high"
                    })
        
        return patterns
    
    def _calculate_complexity(self, root: Node) -> int:
        """Calculate cyclomatic complexity."""
        complexity = 1
        
        # Count decision points
        decision_types = [
            "if_statement",
            "while_statement",
            "for_statement",
            "case_statement",
            "conditional_expression"
        ]
        
        for decision_type in decision_types:
            nodes = self.parser.find_nodes_by_type(root, decision_type)
            complexity += len(nodes)
        
        return complexity
    
    def _count_nodes(self, root: Node) -> int:
        """Count total nodes in AST."""
        count = 1
        for child in root.children:
            count += self._count_nodes(child)
        return count
    
    def extract_functions(
        self,
        code: str,
        language: str
    ) -> List[Dict[str, Any]]:
        """
        Extract all functions from code.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            List[Dict]: Function information
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return []
        
        function_nodes = self.parser.get_function_nodes(root, language)
        
        functions = []
        for func_node in function_nodes:
            func_info = self.parser.get_node_info(func_node, code)
            
            # Extract function name
            name_node = self._get_function_name_node(func_node, language)
            if name_node:
                func_info["name"] = self.parser.get_node_text(name_node, code)
            
            functions.append(func_info)
        
        return functions
    
    def _get_function_name_node(self, func_node: Node, language: str) -> Optional[Node]:
        """Get function name node."""
        name_types = {
            "c": "identifier",
            "cpp": "identifier",
            "python": "identifier",
            "javascript": "identifier",
            "java": "identifier",
        }
        
        name_type = name_types.get(language.lower(), "identifier")
        
        for child in func_node.children:
            if child.type == name_type:
                return child
        
        return None
    
    def get_line_ranges(
        self,
        code: str,
        language: str
    ) -> List[Dict[str, Any]]:
        """
        Get line ranges for code blocks.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            List[Dict]: Line range information
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return []
        
        ranges = []
        functions = self.parser.get_function_nodes(root, language)
        
        for func in functions:
            ranges.append({
                "type": "function",
                "start_line": func.start_point[0] + 1,
                "end_line": func.end_point[0] + 1,
                "text": self.parser.get_node_text(func, code)[:50] + "..."
            })
        
        return ranges
