# 🤖 Multi-Source Research Agent

An intelligent research assistant that combines multiple data sources (Google, Bing, Reddit) with local LLM analysis to provide comprehensive, well-researched answers to any question.

## ✨ Features

- **Multi-Source Search**: Simultaneously searches Google, Bing, and Reddit for comprehensive coverage
- **Local LLM Processing**: Uses Ollama with optimized model selection (8B for analysis, 20B for synthesis)
- **Intelligent Analysis**: Separate analysis of each source type with specialized prompts
- **Community Insights**: Deep Reddit analysis including post comments and discussions
- **Robust Error Handling**: Graceful fallbacks when APIs are unavailable
- **Optimized Performance**: Configurable timeouts and context management for local LLMs

## 🏗️ Architecture

```
User Question
     ↓
┌─────────────────────────────────────┐
│     Parallel Search Phase          │
├─────────────┬─────────────┬─────────┤
│   Google    │    Bing     │ Reddit  │
│   Search    │   Search    │ Search  │
└─────────────┴─────────────┴─────────┘
     ↓              ↓           ↓
┌─────────────────────────────────────┐
│    Reddit URL Selection & Retrieval │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│     Parallel Analysis Phase         │
├─────────────┬─────────────┬─────────┤
│   Google    │    Bing     │ Reddit  │
│  Analysis   │  Analysis   │Analysis │
│   (8B LLM)  │   (8B LLM)  │(8B LLM) │
└─────────────┴─────────────┴─────────┘
     ↓              ↓           ↓
┌─────────────────────────────────────┐
│        Final Synthesis              │
│         (20B LLM)                   │
└─────────────────────────────────────┘
     ↓
  Final Answer
```

## 🚀 Quick Start

### Prerequisites

1. **Ollama** with models installed:

   ```bash
   # Install required models
   ollama pull gpt-oss:20b        # Large model for synthesis
   ollama pull deepseek-r1:latest # Small model for analysis
   ```

2. **BrightData API Account** for web scraping
   - Sign up at [BrightData](https://brightdata.com)
   - Get your API key and zone name

### Installation

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd ai-agent-with-search
   ```

2. **Install dependencies**:

   ```bash
   # Using uv (recommended)
   uv sync

   # Or using pip
   pip install -r requirements.txt
   ```

3. **Configure environment**:

   ```bash
   cp .env.example .env
   # Edit .env with your API credentials
   ```

4. **Set up .env file**:
   ```env
   BRIGHTDATA_API_KEY=your_api_key_here
   BRIGHTDATA_ZONE=your_zone_name_here
   ```

### Running the Application

```bash
python main.py
```

## 🔧 Configuration

### Environment Variables

| Variable             | Description               | Required    |
| -------------------- | ------------------------- | ----------- |
| `BRIGHTDATA_API_KEY` | Your BrightData API key   | Yes         |
| `BRIGHTDATA_ZONE`    | Your BrightData zone name | Recommended |

### Model Configuration

The application uses two models for optimal performance:

- **Analysis Model** (`deepseek-r1:latest`): 8B model for fast analysis of individual sources
- **Synthesis Model** (`gpt-oss:20b`): 20B model for comprehensive final synthesis

You can modify these in `main.py`:

```python
BIG_MODEL = "gpt-oss:20b"        # For synthesis
SMALL_MODEL = "deepseek-r1:latest"  # For analysis
```

### Timeout Configuration

Timeouts are optimized for local LLM processing:

- **Analysis**: 6-7 minutes per source
- **Synthesis**: 8 minutes
- **API calls**: 30 seconds

## 📁 Project Structure

```
ai-agent-with-search/
├── main.py                 # Main application and workflow orchestration
├── web_operations.py       # Web scraping and API operations
├── snapshot_operations.py  # BrightData snapshot handling
├── prompts.py             # LLM prompt templates
├── .env                   # Environment configuration
├── pyproject.toml         # Project dependencies
├── test_*.py             # Test and diagnostic scripts
└── README.md             # This file
```

## 🧪 Testing

The project includes several test scripts:

```bash
# Test API configuration
python test_api_config.py

# Test model availability
python test_models.py

# Test timeout settings
python test_timeout.py

# Verify fixes are working
python test_fixes.py

# Find correct BrightData zone
python test_zones.py
```

## 🔍 How It Works

### 1. Search Phase

- **Parallel Execution**: Google, Bing, and Reddit searches run simultaneously
- **Fallback Handling**: If APIs fail, graceful fallbacks provide mock data
- **Reddit Enhancement**: Identifies relevant posts and retrieves detailed comments

### 2. Analysis Phase

- **Specialized Prompts**: Each source type has optimized analysis prompts
- **8B Model**: Fast analysis using smaller model for efficiency
- **Source-Specific Focus**:
  - Google: Authoritative sources and factual information
  - Bing: Technical details and Microsoft ecosystem
  - Reddit: Community insights and user experiences

### 3. Synthesis Phase

- **20B Model**: Larger model for comprehensive synthesis
- **Multi-Perspective**: Combines insights from all sources
- **Conflict Resolution**: Identifies and addresses contradictory information

## ⚡ Performance Optimization

### Local LLM Optimizations

- **Model Selection**: Smaller models for analysis, larger for synthesis
- **Context Management**: Truncated payloads to prevent memory issues
- **Timeout Handling**: Extended timeouts for local processing
- **Keep-Alive**: Models stay loaded for faster subsequent requests

### API Optimizations

- **Zone Auto-Discovery**: Automatically tries multiple BrightData zones
- **Parallel Processing**: Multiple searches run simultaneously
- **Graceful Degradation**: Continues operation even if some APIs fail

## 🛠️ Troubleshooting

### Common Issues

1. **"Zone not found" error**:

   ```bash
   # Find your correct zone
   python test_zones.py
   # Add to .env: BRIGHTDATA_ZONE=your_zone_name
   ```

2. **LLM timeout errors**:

   - Ensure Ollama is running: `ollama serve`
   - Check model availability: `python test_models.py`
   - Increase timeout values in `main.py`

3. **API failures**:

   ```bash
   # Test API configuration
   python test_api_config.py
   ```

4. **Memory issues**:
   - Reduce `num_ctx` values in model configuration
   - Decrease `max_chars` in `safe_json()` function

### Debug Mode

Enable verbose logging by modifying the print statements in `main.py` or add:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Commit your changes: `git commit -am 'Add feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Ollama** for local LLM infrastructure
- **BrightData** for web scraping capabilities
- **LangChain** and **LangGraph** for LLM orchestration
- **Reddit** community for valuable discussions and insights

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Run the diagnostic scripts in the `test_*.py` files
3. Open an issue with detailed error messages and configuration

---

**Note**: This application processes queries locally using your own hardware. Processing times of 10-15 minutes per query are normal for comprehensive multi-source research with local LLMs.
