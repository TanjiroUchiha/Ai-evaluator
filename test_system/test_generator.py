from typing import Dict, List, Any, Tuple
import random
import string
import json

class TestGenerator:
    def __init__(self):
        self.test_templates = {
            "sorting": self._generate_sorting_tests,
            "searching": self._generate_searching_tests,
            "string_manipulation": self._generate_string_tests,
            "array_operations": self._generate_array_tests,
            "mathematical": self._generate_math_tests,
            "graph_algorithms": self._generate_graph_tests,
            "dynamic_programming": self._generate_dp_tests,
            "tree_algorithms": self._generate_tree_tests
        }
    
    def generate_test_cases(self, problem_type: str, difficulty: str = "medium", count: int = 10) -> List[Dict[str, Any]]:
        """Generate test cases based on problem type and difficulty"""
        
        if problem_type not in self.test_templates:
            raise ValueError(f"Unknown problem type: {problem_type}")
        
        generator_func = self.test_templates[problem_type]
        test_cases = generator_func(difficulty, count)
        
        return test_cases
    
    def _generate_sorting_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate sorting test cases"""
        test_cases = []
        
        for i in range(count):
            if difficulty == "easy":
                size = random.randint(5, 20)
                max_val = 100
            elif difficulty == "medium":
                size = random.randint(20, 100)
                max_val = 1000
            else:  # hard
                size = random.randint(100, 1000)
                max_val = 10000
            
            # Generate random array
            arr = [random.randint(0, max_val) for _ in range(size)]
            
            # Create test case
            test_case = {
                "input": f"sorted({arr})",
                "expected": sorted(arr),
                "description": f"Sort array of size {size}",
                "difficulty": difficulty,
                "type": "sorting"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_searching_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate searching test cases"""
        test_cases = []
        
        for i in range(count):
            if difficulty == "easy":
                size = random.randint(10, 50)
                max_val = 100
            elif difficulty == "medium":
                size = random.randint(50, 200)
                max_val = 1000
            else:  # hard
                size = random.randint(200, 1000)
                max_val = 10000
            
            # Generate sorted array for binary search
            arr = sorted(random.randint(0, max_val) for _ in range(size))
            target = random.choice(arr + [random.randint(max_val+1, max_val*2)])
            
            test_case = {
                "input": f"binary_search({arr}, {target})",
                "expected": arr.index(target) if target in arr else -1,
                "description": f"Binary search for {target} in array of size {size}",
                "difficulty": difficulty,
                "type": "searching"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_string_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate string manipulation test cases"""
        test_cases = []
        
        string_operations = [
            ("reverse", lambda s: s[::-1]),
            ("length", lambda s: len(s)),
            ("uppercase", lambda s: s.upper()),
            ("lowercase", lambda s: s.lower()),
            ("palindrome_check", lambda s: s == s[::-1])
        ]
        
        for i in range(count):
            if difficulty == "easy":
                length = random.randint(5, 20)
                chars = string.ascii_lowercase
            elif difficulty == "medium":
                length = random.randint(20, 100)
                chars = string.ascii_letters + string.digits
            else:  # hard
                length = random.randint(100, 500)
                chars = string.ascii_letters + string.digits + string.punctuation
            
            # Generate random string
            s = ''.join(random.choice(chars) for _ in range(length))
            operation = random.choice(string_operations)
            
            test_case = {
                "input": f"{operation[0]}('{s}')",
                "expected": operation[1](s),
                "description": f"{operation[0].replace('_', ' ').title()} on string of length {length}",
                "difficulty": difficulty,
                "type": "string_manipulation"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_array_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate array operations test cases"""
        test_cases = []
        
        array_operations = [
            ("sum", lambda arr: sum(arr)),
            ("max", lambda arr: max(arr)),
            ("min", lambda arr: min(arr)),
            ("average", lambda arr: sum(arr) / len(arr)),
            ("reverse", lambda arr: arr[::-1]),
            ("unique", lambda arr: list(set(arr)))
        ]
        
        for i in range(count):
            if difficulty == "easy":
                size = random.randint(5, 20)
                max_val = 50
            elif difficulty == "medium":
                size = random.randint(20, 100)
                max_val = 500
            else:  # hard
                size = random.randint(100, 500)
                max_val = 5000
            
            arr = [random.randint(0, max_val) for _ in range(size)]
            operation = random.choice(array_operations)
            
            test_case = {
                "input": f"{operation[0]}({arr})",
                "expected": operation[1](arr),
                "description": f"{operation[0].replace('_', ' ').title()} on array of size {size}",
                "difficulty": difficulty,
                "type": "array_operations"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_math_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate mathematical test cases"""
        test_cases = []
        
        math_operations = [
            ("factorial", lambda n: self._factorial(n)),
            ("fibonacci", lambda n: self._fibonacci(n)),
            ("gcd", lambda a, b: self._gcd(a, b)),
            ("lcm", lambda a, b: abs(a * b) // self._gcd(a, b)),
            ("is_prime", lambda n: self._is_prime(n)),
            ("power", lambda base, exp: base ** exp)
        ]
        
        for i in range(count):
            operation = random.choice(math_operations)
            
            if difficulty == "easy":
                if operation[0] in ["factorial", "fibonacci"]:
                    n = random.randint(0, 10)
                    test_input = f"{operation[0]}({n})"
                    expected = operation[1](n)
                elif operation[0] in ["gcd", "lcm", "power"]:
                    a, b = random.randint(1, 20), random.randint(1, 20)
                    test_input = f"{operation[0]}({a}, {b})"
                    expected = operation[1](a, b)
                else:  # is_prime
                    n = random.randint(2, 50)
                    test_input = f"{operation[0]}({n})"
                    expected = operation[1](n)
            elif difficulty == "medium":
                if operation[0] in ["factorial", "fibonacci"]:
                    n = random.randint(0, 15)
                    test_input = f"{operation[0]}({n})"
                    expected = operation[1](n)
                elif operation[0] in ["gcd", "lcm", "power"]:
                    a, b = random.randint(1, 100), random.randint(1, 100)
                    test_input = f"{operation[0]}({a}, {b})"
                    expected = operation[1](a, b)
                else:  # is_prime
                    n = random.randint(2, 200)
                    test_input = f"{operation[0]}({n})"
                    expected = operation[1](n)
            else:  # hard
                if operation[0] in ["factorial", "fibonacci"]:
                    n = random.randint(0, 20)
                    test_input = f"{operation[0]}({n})"
                    expected = operation[1](n)
                elif operation[0] in ["gcd", "lcm", "power"]:
                    a, b = random.randint(1, 1000), random.randint(1, 1000)
                    test_input = f"{operation[0]}({a}, {b})"
                    expected = operation[1](a, b)
                else:  # is_prime
                    n = random.randint(2, 1000)
                    test_input = f"{operation[0]}({n})"
                    expected = operation[1](n)
            
            test_case = {
                "input": test_input,
                "expected": expected,
                "description": f"{operation[0].replace('_', ' ').title()} calculation",
                "difficulty": difficulty,
                "type": "mathematical"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_graph_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate graph algorithm test cases"""
        test_cases = []
        
        for i in range(count):
            if difficulty == "easy":
                num_nodes = random.randint(3, 8)
                num_edges = random.randint(num_nodes - 1, num_nodes * 2)
            elif difficulty == "medium":
                num_nodes = random.randint(8, 15)
                num_edges = random.randint(num_nodes - 1, num_nodes * 3)
            else:  # hard
                num_nodes = random.randint(15, 25)
                num_edges = random.randint(num_nodes - 1, num_nodes * 4)
            
            # Generate random graph
            edges = set()
            while len(edges) < num_edges:
                u = random.randint(0, num_nodes - 1)
                v = random.randint(0, num_nodes - 1)
                if u != v:
                    edges.add((min(u, v), max(u, v)))
            
            graph = {i: [] for i in range(num_nodes)}
            for u, v in edges:
                graph[u].append(v)
                graph[v].append(u)
            
            # Generate BFS test case
            start = random.randint(0, num_nodes - 1)
            bfs_result = self._bfs(graph, start)
            
            test_case = {
                "input": f"bfs({graph}, {start})",
                "expected": bfs_result,
                "description": f"BFS traversal on graph with {num_nodes} nodes",
                "difficulty": difficulty,
                "type": "graph_algorithms"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_dp_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate dynamic programming test cases"""
        test_cases = []
        
        dp_problems = [
            ("coin_change", self._coin_change),
            ("knapsack", self._knapsack),
            ("longest_common_subsequence", self._lcs)
        ]
        
        for i in range(count):
            problem_type, solver = random.choice(dp_problems)
            
            if difficulty == "easy":
                if problem_type == "coin_change":
                    coins = [1, 2, 5]
                    amount = random.randint(1, 20)
                elif problem_type == "knapsack":
                    weights = [2, 3, 4, 5]
                    values = [3, 4, 5, 8]
                    capacity = random.randint(5, 15)
                else:  # lcs
                    s1 = ''.join(random.choice('abc') for _ in range(random.randint(5, 10)))
                    s2 = ''.join(random.choice('abc') for _ in range(random.randint(5, 10)))
            elif difficulty == "medium":
                if problem_type == "coin_change":
                    coins = [1, 2, 5, 10, 20]
                    amount = random.randint(10, 50)
                elif problem_type == "knapsack":
                    weights = [2, 3, 4, 5, 7, 8]
                    values = [3, 4, 5, 8, 9, 10]
                    capacity = random.randint(10, 30)
                else:  # lcs
                    s1 = ''.join(random.choice('abcd') for _ in range(random.randint(10, 20)))
                    s2 = ''.join(random.choice('abcd') for _ in range(random.randint(10, 20)))
            else:  # hard
                if problem_type == "coin_change":
                    coins = [1, 2, 5, 10, 20, 50, 100]
                    amount = random.randint(50, 200)
                elif problem_type == "knapsack":
                    weights = [2, 3, 4, 5, 7, 8, 9, 10]
                    values = [3, 4, 5, 8, 9, 10, 11, 13]
                    capacity = random.randint(20, 50)
                else:  # lcs
                    s1 = ''.join(random.choice('abcde') for _ in range(random.randint(20, 50)))
                    s2 = ''.join(random.choice('abcde') for _ in range(random.randint(20, 50)))
            
            if problem_type == "coin_change":
                test_input = f"coin_change({coins}, {amount})"
                expected = solver(coins, amount)
            elif problem_type == "knapsack":
                test_input = f"knapsack({weights}, {values}, {capacity})"
                expected = solver(weights, values, capacity)
            else:  # lcs
                test_input = f"lcs('{s1}', '{s2}')"
                expected = solver(s1, s2)
            
            test_case = {
                "input": test_input,
                "expected": expected,
                "description": f"{problem_type.replace('_', ' ').title()} problem",
                "difficulty": difficulty,
                "type": "dynamic_programming"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_tree_tests(self, difficulty: str, count: int) -> List[Dict[str, Any]]:
        """Generate tree algorithm test cases"""
        test_cases = []
        
        for i in range(count):
            if difficulty == "easy":
                depth = random.randint(2, 4)
                values = list(range(1, 16))
            elif difficulty == "medium":
                depth = random.randint(3, 6)
                values = list(range(1, 50))
            else:  # hard
                depth = random.randint(4, 8)
                values = list(range(1, 100))
            
            # Generate binary tree
            tree = self._generate_binary_tree(depth, values)
            
            # Generate inorder traversal test
            inorder_result = self._inorder_traversal(tree)
            
            test_case = {
                "input": f"inorder_traversal({tree})",
                "expected": inorder_result,
                "description": f"Inorder traversal of binary tree (depth {depth})",
                "difficulty": difficulty,
                "type": "tree_algorithms"
            }
            test_cases.append(test_case)
        
        return test_cases
    
    # Helper functions for test generation
    def _factorial(self, n: int) -> int:
        return 1 if n <= 1 else n * self._factorial(n - 1)
    
    def _fibonacci(self, n: int) -> int:
        return n if n <= 1 else self._fibonacci(n - 1) + self._fibonacci(n - 2)
    
    def _gcd(self, a: int, b: int) -> int:
        return a if b == 0 else self._gcd(b, a % b)
    
    def _is_prime(self, n: int) -> bool:
        if n < 2:
            return False
        for i in range(2, int(n ** 0.5) + 1):
            if n % i == 0:
                return False
        return True
    
    def _bfs(self, graph: Dict[int, List[int]], start: int) -> List[int]:
        visited = set()
        queue = [start]
        result = []
        
        while queue:
            node = queue.pop(0)
            if node not in visited:
                visited.add(node)
                result.append(node)
                queue.extend(graph[node])
        
        return result
    
    def _coin_change(self, coins: List[int], amount: int) -> int:
        dp = [float('inf')] * (amount + 1)
        dp[0] = 0
        
        for coin in coins:
            for i in range(coin, amount + 1):
                dp[i] = min(dp[i], dp[i - coin] + 1)
        
        return dp[amount] if dp[amount] != float('inf') else -1
    
    def _knapsack(self, weights: List[int], values: List[int], capacity: int) -> int:
        n = len(weights)
        dp = [[0] * (capacity + 1) for _ in range(n + 1)]
        
        for i in range(1, n + 1):
            for w in range(capacity + 1):
                if weights[i - 1] <= w:
                    dp[i][w] = max(values[i - 1] + dp[i - 1][w - weights[i - 1]], dp[i - 1][w])
                else:
                    dp[i][w] = dp[i - 1][w]
        
        return dp[n][capacity]
    
    def _lcs(self, s1: str, s2: str) -> int:
        m, n = len(s1), len(s2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if s1[i - 1] == s2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        
        return dp[m][n]
    
    def _generate_binary_tree(self, depth: int, values: List[int]) -> Dict:
        if depth == 0 or not values:
            return None
        
        mid = len(values) // 2
        root_val = values[mid]
        
        left_values = values[:mid]
        right_values = values[mid + 1:]
        
        return {
            "value": root_val,
            "left": self._generate_binary_tree(depth - 1, left_values),
            "right": self._generate_binary_tree(depth - 1, right_values)
        }
    
    def _inorder_traversal(self, tree: Dict) -> List[int]:
        if not tree:
            return []
        
        result = []
        result.extend(self._inorder_traversal(tree["left"]))
        result.append(tree["value"])
        result.extend(self._inorder_traversal(tree["right"]))
        
        return result
