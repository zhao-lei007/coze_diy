# Claude AI Assistant Configuration

## Default LLM API Configuration

### SiliconFlow API
- **Base URL**: `https://api.siliconflow.cn/v1`
- **API Key**: `sk-jgjuvxzmfwqgptrtrbdwggbrrkdzcvpqxxikrsmvhlerulcp`
- **Default Model**: `Pro/deepseek-ai/DeepSeek-R1`
- **Protocol**: OpenAI-compatible

### Configuration Instructions
For all projects requiring LLM API configuration, use the SiliconFlow configuration by default unless specifically instructed otherwise.

### Template Configuration Steps
1. Copy the SiliconFlow model template:
   ```bash
   cp backend/conf/model/template/model_template_siliconflow.yaml backend/conf/model/siliconflow_deepseek_v3.yaml
   ```

2. Edit the configuration file `backend/conf/model/siliconflow_deepseek_v3.yaml`:
   - Set `id`: A unique non-zero integer (e.g., 3001)
   - Set `meta.conn_config.api_key`: `sk-jgjuvxzmfwqgptrtrbdwggbrrkdzcvpqxxikrsmvhlerulcp`
   - Set `meta.conn_config.model`: `Pro/deepseek-ai/DeepSeek-R1`

### Supported Models on SiliconFlow
- DeepSeek-R1 (Pro)
- DeepSeek-V3
- DeepSeek-V2.5
- Qwen models
- GLM4 models  
- Yi models
- Mistral models
- LLaMA 3 models

### Usage Notes
- SiliconFlow uses OpenAI-compatible API format
- Authentication via Bearer token
- Supports streaming responses
- Supports function calling
- Supports JSON mode output

---
*This configuration serves as the default for all Claude AI Assistant interactions with LLM APIs.*