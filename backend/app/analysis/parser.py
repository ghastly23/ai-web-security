"""
Tree-sitter parser for multiple programming languages.
"""

from typing import Optional, Dict, Any
from tree_sitter import Language, Parser, Node
from tree_sitter_languages import get_language, get_parser

from app.core.logging import logger


class CodeParser:
    """Multi-language code parser using Tree-sitter."""
    
    SUPPORTED_LANGUAGES = {
        "c": "c",
        "cpp": "cpp",
        "python": "python",
        "javascript": "javascript",
        "java": "java",
        "go": "go",
        "rust": "rust",
        "php": "php",
        "ruby": "ruby"
    }
    
    def __init__(self):
        """Initialize code parser."""
        self._parsers: Dict[str, Parser] = {}
        self._languages: Dict[str, Language] = {}
        logger.info("CodeParser initialized")
    
    def _get_parser(self, language: str) -> Parser:
        """
        Get or create parser for language.
        
        Args:
            language: Programming language
            
        Returns:
            Parser: Tree-sitter parser
        """
        language = language.lower()
        
        if language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {language}")
        
        if language not in self._parsers:
            try:
                parser = get_parser(self.SUPPORTED_LANGUAGES[language])
                self._parsers[language] = parser
                logger.info(f"Loaded parser for {language}")
            except Exception as e:
                logger.error(f"Failed to load parser for {language}: {e}")
                raise
        
        return self._parsers[language]
    
    def parse(self, code: str, language: str) -> Optional[Node]:
        """
        Parse source code into AST.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            Node: Root node of AST or None if parsing fails
        """
        try:
            parser = self._get_parser(language)
            tree = parser.parse(bytes(code, "utf8"))
            return tree.root_node
        except Exception as e:
            logger.error(f"Failed to parse code: {e}")
            return None
    
    def get_node_text(self, node: Node, code: str) -> str:
        """
        Get text content of a node.
        
        Args:
            node: AST node
            code: Original source code
            
        Returns:
            str: Node text
        """
        return code[node.start_byte:node.end_byte]
    
    def traverse(self, node: Node, visitor_func) -> None:
        """
        Traverse AST with visitor function.
        
        Args:
            node: Root node
            visitor_func: Function to call for each node
        """
        visitor_func(node)
        for child in node.children:
            self.traverse(child, visitor_func)
    
    def find_nodes_by_type(self, root: Node, node_type: str) -> list[Node]:
        """
        Find all nodes of specific type.
        
        Args:
            root: Root node
            node_type: Node type to find
            
        Returns:
            List[Node]: Matching nodes
        """
        results = []
        
        def visitor(node: Node):
            if node.type == node_type:
                results.append(node)
        
        self.traverse(root, visitor)
        return results
    
    def get_function_nodes(self, root: Node, language: str) -> list[Node]:
        """
        Get all function definition nodes.
        
        Args:
            root: Root node
            language: Programming language
            
        Returns:
            List[Node]: Function nodes
        """
        function_types = {
            "c": ["function_definition"],
            "cpp": ["function_definition"],
            "python": ["function_definition"],
            "javascript": ["function_declaration", "function_expression", "arrow_function"],
            "java": ["method_declaration"],
            "go": ["function_declaration"],
        }
        
        types = function_types.get(language.lower(), ["function_definition"])
        
        results = []
        for func_type in types:
            results.extend(self.find_nodes_by_type(root, func_type))
        
        return results
    
    def get_call_nodes(self, root: Node, language: str) -> list[Node]:
        """
        Get all function call nodes.
        
        Args:
            root: Root node
            language: Programming language
            
        Returns:
            List[Node]: Call nodes
        """
        call_types = {
            "c": ["call_expression"],
            "cpp": ["call_expression"],
            "python": ["call"],
            "javascript": ["call_expression"],
            "java": ["method_invocation"],
            "go": ["call_expression"],
        }
        
        types = call_types.get(language.lower(), ["call_expression"])
        
        results = []
        for call_type in types:
            results.extend(self.find_nodes_by_type(root, call_type))
        
        return results
    
    def get_node_info(self, node: Node, code: str) -> Dict[str, Any]:
        """
        Get detailed information about a node.
        
        Args:
            node: AST node
            code: Source code
            
        Returns:
            Dict: Node information
        """
        return {
            "type": node.type,
            "text": self.get_node_text(node, code),
            "start_line": node.start_point[0] + 1,
            "end_line": node.end_point[0] + 1,
            "start_col": node.start_point[1],
            "end_col": node.end_point[1],
            "start_byte": node.start_byte,
            "end_byte": node.end_byte,
            "children_count": len(node.children)
        }
