import ast
import radon.complexity as radon_cc
import radon.metrics as radon_metrics
from typing import Dict, List, Any, Tuple
import re
import time
import sys
import subprocess
import tempfile
import os

class CodeAnalyzer:
    def __init__(self):
        self.complexity_cache = {}
    
    def analyze_code_structure(self, code: str) -> Dict[str, Any]:
        """Analyze code structure and extract key information"""
        try:
            tree = ast.parse(code)
            
            analysis = {
                "functions": self._extract_functions(tree),
                "classes": self._extract_classes(tree),
                "imports": self._extract_imports(tree),
                "variables": self._extract_variables(tree),
                "control_structures": self._extract_control_structures(tree),
                "data_structures": self._identify_data_structures(code),
                "algorithms": self._identify_algorithms(code),
                "cyclomatic_complexity": self._calculate_cyclomatic_complexity(code),
                "lines_of_code": len(code.split('\n')),
                "maintainability_index": self._calculate_maintainability_index(code)
            }
            
            return analysis
            
        except SyntaxError as e:
            return {"error": f"Syntax error in code: {e}"}
        except Exception as e:
            return {"error": f"Analysis error: {e}"}
    
    def _extract_functions(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Extract function information from AST"""
        functions = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                func_info = {
                    "name": node.name,
                    "line_number": node.lineno,
                    "args_count": len(node.args.args),
                    "has_return": any(isinstance(n, ast.Return) for n in ast.walk(node)),
                    "complexity": radon_cc.cc_visit(node)[0].complexity if radon_cc.cc_visit(node) else 0
                }
                functions.append(func_info)
        
        return functions
    
    def _extract_classes(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Extract class information from AST"""
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    "name": node.name,
                    "line_number": node.lineno,
                    "methods_count": len([n for n in node.body if isinstance(n, ast.FunctionDef)]),
                    "inheritance": [base.id for base in node.bases if isinstance(base, ast.Name)]
                }
                classes.append(class_info)
        
        return classes
    
    def _extract_imports(self, tree: ast.AST) -> List[str]:
        """Extract import statements"""
        imports = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")
        
        return imports
    
    def _extract_variables(self, tree: ast.AST) -> List[str]:
        """Extract variable declarations"""
        variables = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        variables.append(target.id)
        
        return list(set(variables))
    
    def _extract_control_structures(self, tree: ast.AST) -> Dict[str, int]:
        """Count control structures"""
        structures = {
            "if": 0,
            "for": 0,
            "while": 0,
            "try": 0,
            "with": 0
        }
        
        for node in ast.walk(tree):
            if isinstance(node, ast.If):
                structures["if"] += 1
            elif isinstance(node, ast.For):
                structures["for"] += 1
            elif isinstance(node, ast.While):
                structures["while"] += 1
            elif isinstance(node, ast.Try):
                structures["try"] += 1
            elif isinstance(node, ast.With):
                structures["with"] += 1
        
        return structures
    
    def _identify_data_structures(self, code: str) -> List[str]:
        """Identify data structures used in the code"""
        data_structures = []
        
        # Common data structure patterns
        patterns = {
            "list": r'\b(list|\[.*?\])\b',
            "dictionary": r'\b(dict|{.*?})\b',
            "set": r'\b(set|{.*?})\b',
            "tuple": r'\b(tuple|\(.*?\))\b',
            "stack": r'\b(stack|\.append\(\)|\.pop\(\))\b',
            "queue": r'\b(queue|collections\.deque|\.popleft\(\))\b',
            "heap": r'\b(heap|heapq)\b',
            "tree": r'\b(tree|TreeNode|Node)\b',
            "graph": r'\b(graph|Graph|adjacency|vertices|edges)\b',
            "linked_list": r'\b(linked.*list|LinkedList|ListNode)\b'
        }
        
        for structure, pattern in patterns.items():
            if re.search(pattern, code, re.IGNORECASE):
                data_structures.append(structure)
        
        return list(set(data_structures))
    
    def _identify_algorithms(self, code: str) -> List[str]:
        """Identify algorithms used in the code"""
        algorithms = []
        
        # Common algorithm patterns
        patterns = {
            "binary_search": r'\b(binary.*search|bisect)\b',
            "sorting": r'\b(sort|sorted|\.sort\(\)|quick.*sort|merge.*sort|heap.*sort)\b',
            "dynamic_programming": r'\b(dp|dynamic.*programming|memoization|tabulation)\b',
            "greedy": r'\b(greedy|locally.*optimal)\b',
            "divide_and_conquer": r'\b(divide.*conquer|recursive.*split)\b',
            "backtracking": r'\b(backtrack|backtrack.*solve)\b',
            "bfs": r'\b(bfs|breadth.*first.*search|queue.*search)\b',
            "dfs": r'\b(dfs|depth.*first.*search|recursive.*search)\b',
            "dijkstra": r'\b(dijkstra|shortest.*path)\b',
            "floyd_warshall": r'\b(floyd.*warshall|all.*pairs.*shortest)\b',
            "kmp": r'\b(kmp|knuth.*morris.*pratt|pattern.*matching)\b',
            "two_pointers": r'\b(two.*pointer|two.*index|left.*right)\b',
            "sliding_window": r'\b(sliding.*window|window.*size)\b'
        }
        
        for algorithm, pattern in patterns.items():
            if re.search(pattern, code, re.IGNORECASE):
                algorithms.append(algorithm)
        
        return list(set(algorithms))
    
    def _calculate_cyclomatic_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity using radon"""
        try:
            complexity = radon_cc.cc_visit(code)
            total_complexity = sum(item.complexity for item in complexity)
            return total_complexity
        except:
            return 0
    
    def _calculate_maintainability_index(self, code: str) -> float:
        """Calculate maintainability index using radon"""
        try:
            mi = radon_metrics.mi_visit(code, True)
            return mi
        except:
            return 0.0
    
    def estimate_complexity(self, code: str) -> Dict[str, str]:
        """Estimate time and space complexity"""
        complexity_analysis = {
            "time_complexity": "O(n)",  # Default
            "space_complexity": "O(1)",  # Default
            "confidence": "low",
            "reasoning": []
        }
        
        # Analyze loops
        nested_loops = len(re.findall(r'for.*for|while.*while', code, re.DOTALL))
        single_loops = len(re.findall(r'\b(for|while)\b', code))
        
        # Analyze recursive calls
        recursive_patterns = len(re.findall(r'def\s+\w+.*:.*\1\s*\(', code, re.DOTALL))
        
        # Analyze data structure operations
        sort_operations = len(re.findall(r'\.sort\(\)|sorted\(', code))
        hash_operations = len(re.findall(r'\b(dict|set)\b', code))
        
        reasoning = []
        
        # Time complexity estimation
        if nested_loops > 0:
            complexity_analysis["time_complexity"] = f"O(n^{nested_loops + 1})"
            reasoning.append(f"Found {nested_loops} nested loops")
        elif single_loops > 1:
            complexity_analysis["time_complexity"] = "O(n²)"
            reasoning.append("Multiple sequential loops detected")
        elif single_loops == 1:
            complexity_analysis["time_complexity"] = "O(n)"
            reasoning.append("Single loop detected")
        
        if sort_operations > 0:
            if complexity_analysis["time_complexity"] == "O(n)":
                complexity_analysis["time_complexity"] = "O(n log n)"
            reasoning.append("Sorting operations detected")
        
        if recursive_patterns > 0:
            complexity_analysis["time_complexity"] = "O(2^n)"  # Conservative estimate
            reasoning.append("Recursive patterns detected")
        
        # Space complexity estimation
        if hash_operations > 0:
            complexity_analysis["space_complexity"] = "O(n)"
            reasoning.append("Hash-based data structures detected")
        
        if recursive_patterns > 0:
            complexity_analysis["space_complexity"] = "O(n)"
            reasoning.append("Recursion requires stack space")
        
        # Adjust confidence based on analysis depth
        if len(reasoning) > 2:
            complexity_analysis["confidence"] = "high"
        elif len(reasoning) > 0:
            complexity_analysis["confidence"] = "medium"
        
        complexity_analysis["reasoning"] = reasoning
        return complexity_analysis
    
    def measure_performance(self, code: str, test_cases: List[Dict] = None) -> Dict[str, Any]:
        """Measure actual performance of the code"""
        if not test_cases:
            return {"error": "No test cases provided"}
        
        performance_data = {
            "execution_times": [],
            "memory_usage": [],
            "test_results": [],
            "average_time": 0,
            "max_time": 0,
            "min_time": 0
        }
        
        for i, test_case in enumerate(test_cases):
            try:
                # Create a temporary file for the code
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                    # Add test case execution to the code
                    test_code = f"""
{code}

# Test case execution
import time
import sys

start_time = time.time()
try:
    result = {test_case['input']}
    end_time = time.time()
    execution_time = end_time - start_time
    print(f"RESULT: {{result}}")
    print(f"TIME: {{execution_time}}")
    print(f"EXPECTED: {test_case['expected']}")
    print(f"PASSED: {{result == {test_case['expected']}}}")
except Exception as e:
    print(f"ERROR: {{e}}")
"""
                    f.write(test_code)
                    temp_file = f.name
                
                # Execute the test case
                result = subprocess.run(
                    [sys.executable, temp_file],
                    capture_output=True,
                    text=True,
                    timeout=10  # 10 second timeout
                )
                
                # Parse output
                output_lines = result.stdout.strip().split('\n')
                test_result = {
                    "test_case": i + 1,
                    "passed": False,
                    "execution_time": 0,
                    "result": None,
                    "error": None
                }
                
                for line in output_lines:
                    if line.startswith("RESULT:"):
                        test_result["result"] = line.split("RESULT:")[1].strip()
                    elif line.startswith("TIME:"):
                        test_result["execution_time"] = float(line.split("TIME:")[1].strip())
                    elif line.startswith("PASSED:"):
                        test_result["passed"] = line.split("PASSED:")[1].strip() == "True"
                
                if result.stderr:
                    test_result["error"] = result.stderr.strip()
                
                performance_data["execution_times"].append(test_result["execution_time"])
                performance_data["test_results"].append(test_result)
                
                # Clean up
                os.unlink(temp_file)
                
            except subprocess.TimeoutExpired:
                performance_data["test_results"].append({
                    "test_case": i + 1,
                    "passed": False,
                    "execution_time": 10.0,
                    "error": "Timeout"
                })
            except Exception as e:
                performance_data["test_results"].append({
                    "test_case": i + 1,
                    "passed": False,
                    "execution_time": 0,
                    "error": str(e)
                })
        
        # Calculate statistics
        if performance_data["execution_times"]:
            performance_data["average_time"] = sum(performance_data["execution_times"]) / len(performance_data["execution_times"])
            performance_data["max_time"] = max(performance_data["execution_times"])
            performance_data["min_time"] = min(performance_data["execution_times"])
        
        return performance_data
