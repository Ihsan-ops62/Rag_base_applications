from typing import Dict, List, Any
from retrieval_pipeline import RetrievalPipeline
import re

class CodeAnalyzer:
    """Enhanced code analysis capabilities"""
    
    def __init__(self, retrieval_pipeline: RetrievalPipeline):
        self.pipeline = retrieval_pipeline
    
    def find_function_definition(self, function_name: str) -> Dict[str, Any]:
        """
        Find a specific function definition
        
        Args:
            function_name: Name of the function to find
            
        Returns:
            Dictionary with function details
        """
        query = f"Find the definition of function '{function_name}'"
        result = self.pipeline.query(query)
        
        # Try to extract just the function definition
        if result['answer']:
            pattern = rf"def {function_name}\(.*?\):(?:\s*\".*?\")?\s*(?:return .*?)?\n"
            matches = re.findall(pattern, result['answer'], re.DOTALL)
            
            if matches:
                result['function_definition'] = matches[0]
        
        return result
    
    def find_class_definition(self, class_name: str) -> Dict[str, Any]:
        """
        Find a specific class definition
        
        Args:
            class_name: Name of the class to find
            
        Returns:
            Dictionary with class details
        """
        query = f"Find the definition of class '{class_name}'"
        result = self.pipeline.query(query)
        
        # Try to extract just the class definition
        if result['answer']:
            pattern = rf"class {class_name}(?:\(.*?\))?:(?:\s*\".*?\")?\s*.*?\n"
            matches = re.findall(pattern, result['answer'], re.DOTALL)
            
            if matches:
                result['class_definition'] = matches[0]
        
        return result
    
    def find_imports(self, module_name: str = None) -> Dict[str, Any]:
        """
        Find import statements
        
        Args:
            module_name: Specific module to find imports for
            
        Returns:
            Dictionary with import information
        """
        if module_name:
            query = f"Find imports for module '{module_name}'"
        else:
            query = "Find all import statements in the codebase"
        
        return self.pipeline.query(query)
    
    def explain_code(self, code_snippet: str) -> Dict[str, Any]:
        """
        Explain what a code snippet does
        
        Args:
            code_snippet: Code to explain
            
        Returns:
            Dictionary with explanation
        """
        query = f"Explain what this code does: {code_snippet}"
        return self.pipeline.query(query)
    
    def find_similar_patterns(self, pattern: str) -> Dict[str, Any]:
        """
        Find code patterns similar to the given pattern
        
        Args:
            pattern: Code pattern to search for
            
        Returns:
            Dictionary with similar patterns
        """
        # Use similarity search directly
        similar_code = self.pipeline.search_similar_code(pattern, k=5)
        
        return {
            'pattern': pattern,
            'similar_snippets': similar_code,
            'total_found': len(similar_code)
        }