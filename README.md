# AI Evaluator System

A comprehensive AI-powered code evaluation and prompt engineering platform built with Llama and HuggingFace APIs.

## 🚀 Features

### Core Functionality
- **Multi-Model AI Evaluation**: Support for Llama API and HuggingFace models
- **Prompt Intelligence**: Advanced prompt analysis and optimization
- **Multi-Metric Scoring**: Comprehensive code evaluation across multiple dimensions
- **Real-time Battles**: Live coding competitions with audience participation
- **Learning Engine**: Skill progression and personalized tutorials
- **MongoDB Integration**: Scalable data persistence
- **WebSocket Support**: Real-time updates and notifications

### AI Model Support
- **Llama API**: Primary provider with custom API key support
- **HuggingFace**: Backup provider with multiple Llama models
- **Local Models**: Optional local transformer support
- **Ollama**: Optional local inference

### Evaluation Metrics
- Analytical Thinking (0-10)
- Creativity (0-10)
- Efficiency (0-10)
- Code Quality (0-10)
- Correctness (0-10)
- **Composite Scoring**: Weighted scoring system combining multiple evaluation criteria

### Evaluation Criteria
1. **Analytical Thinking** (25%): Problem decomposition and analysis quality
2. **Creativity** (20%): Innovation and unique approaches
3. **Efficiency** (25%): Time and space complexity optimization
4. **Code Quality** (15%): Cleanliness, readability, maintainability
5. **Correctness** (15%): Functional correctness and edge case handling

### Competition Modes
- **Single Submission**: Individual code evaluation with detailed feedback
- **Contest Mode**: Batch evaluation with rankings and statistics
- **PVP Battles**: Head-to-head comparisons with detailed breakdowns

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai_evaluator
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. Run the demo:
```bash
python main.py
```

## API Usage

### Start the API Server
```bash
python -m api.fastapi_server
```

The API will be available at `http://localhost:8000` with interactive docs at `http://localhost:8000/docs`

### Key Endpoints

#### Evaluate Single Submission
```python
import requests

response = requests.post("http://localhost:8000/evaluate", json={
    "prompt": "Write a function to sort an array",
    "code": "def bubble_sort(arr): ...",
    "question": "Implement bubble sort algorithm",
    "test_cases": [
        {"input": "bubble_sort([5,2,8])", "expected": [2,5,8]}
    ],
    "use_all_models": True
})

result = response.json()
print(f"Score: {result['scoring']['composite_score']}/10")
```

#### Contest Evaluation
```python
response = requests.post("http://localhost:8000/evaluate/contest", json={
    "submissions": [
        {"id": "user1", "prompt": "...", "code": "..."},
        {"id": "user2", "prompt": "...", "code": "..."}
    ],
    "question": "Solve the problem...",
    "test_cases": [...]
})

contest_result = response.json()
print(f"Winner: User {contest_result['ranked_submissions'][0]['submission_id']}")
```

#### PVP Battle
```python
response = requests.post("http://localhost:8000/evaluate/pvp", json={
    "submission1": {"id": "player1", "prompt": "...", "code": "..."},
    "submission2": {"id": "player2", "prompt": "...", "code": "..."},
    "question": "Compare these solutions...",
    "test_cases": [...]
})

battle_result = response.json()
print(f"Winner: {battle_result['winner']}")
```

#### Generate Test Cases
```python
response = requests.post("http://localhost:8000/tests/generate", json={
    "problem_type": "sorting",
    "difficulty": "medium",
    "count": 10
})

tests = response.json()["test_cases"]
```

## Architecture

### Core Components

1. **AI Model Manager** (`models/ai_models.py`)
   - Handles multiple AI model integrations
   - Provides unified interface for different APIs
   - Supports parallel evaluation for accuracy

2. **Code Analyzer** (`analyzers/code_analyzer.py`)
   - AST-based static analysis
   - Complexity estimation
   - Performance measurement
   - Data structure and algorithm detection

3. **Scoring Engine** (`scoring/scoring_engine.py`)
   - Composite score calculation
   - Grade assignment
   - Recommendation generation
   - Contest ranking algorithms

4. **Main Evaluator** (`evaluator/main_evaluator.py`)
   - Orchestrates the evaluation pipeline
   - Handles different evaluation modes
   - Manages async operations

5. **Test Generator** (`test_system/test_generator.py`)
   - Automated test case generation
   - Multiple problem types supported
   - Difficulty-based generation

### AI Models Used

| Model | Strengths | Use Case |
|-------|-----------|----------|
| **GPT-4** | Strong reasoning, code analysis | Primary evaluation |
| **Claude-3** | Detailed explanations, creativity | Secondary validation |
| **CodeLlama** | Code-specific understanding | Technical analysis |

## Configuration

### Evaluation Weights
Adjust the scoring weights in `config.py`:
```python
EVALUATION_WEIGHTS = {
    "analytical_thinking": 0.25,
    "creativity": 0.20,
    "efficiency": 0.25,
    "code_quality": 0.15,
    "correctness": 0.15
}
```

### Model Configuration
Configure AI models and their parameters:
```python
MODELS = {
    "gpt4": {
        "name": "gpt-4-1106-preview",
        "provider": "openai",
        "max_tokens": 4096,
        "temperature": 0.1
    },
    # ... other models
}
```

## Example Output

### Single Evaluation Result
```json
{
  "scoring": {
    "composite_score": 8.4,
    "grade": "B+",
    "individual_scores": {
      "analytical_thinking": 8.5,
      "creativity": 7.8,
      "efficiency": 8.9,
      "code_quality": 8.2,
      "correctness": 8.6
    }
  },
  "ai_evaluation": {
    "time_complexity": "O(n log n)",
    "space_complexity": "O(1)",
    "data_structures": ["list"],
    "algorithms": ["sorting"],
    "strengths": ["Clean implementation", "Good documentation"],
    "weaknesses": ["Could be more optimized"],
    "suggestions": ["Consider using built-in sort"]
  },
  "code_analysis": {
    "cyclomatic_complexity": 3,
    "maintainability_index": 85,
    "lines_of_code": 12
  }
}
```

## Production Deployment

### Environment Setup
1. Use environment variables for API keys
2. Set up Redis for caching evaluation results
3. Configure database for storing submissions
4. Set up monitoring and logging

### Scaling Considerations
- **Horizontal Scaling**: Deploy multiple API instances
- **Caching**: Cache AI model responses for similar code patterns
- **Rate Limiting**: Implement API rate limiting for AI services
- **Async Processing**: Use background tasks for long evaluations

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Create an issue on GitHub
- Check the API documentation at `/docs`
- Review the demo in `main.py`
