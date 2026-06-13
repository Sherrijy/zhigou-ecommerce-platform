import os
from typing import List
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from dotenv import load_dotenv

load_dotenv()

class EmbeddingService:
    def __init__(self):
        self.api_key = os.getenv("EMBEDDING_API_KEY", "")
        self.base_url = os.getenv("EMBEDDING_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
        self.model_name = os.getenv("EMBEDDING_MODEL_NAME", "text-embedding-v2")
        self.timeout = int(os.getenv("EMBEDDING_TIMEOUT", 60))
        self.max_retries = int(os.getenv("EMBEDDING_MAX_RETRIES", 3))
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout
        )
    
    def _handle_error(self, e: Exception) -> None:
        error_msg = str(e).lower()
        if 'timeout' in error_msg or 'timed out' in error_msg:
            raise TimeoutError("Embedding API request timed out")
        elif 'rate limit' in error_msg or '429' in error_msg:
            raise Exception("Embedding API rate limit exceeded")
        elif '401' in error_msg or 'authentication' in error_msg:
            raise Exception("Embedding API authentication failed, please check your API key")
        elif '400' in error_msg or 'bad request' in error_msg:
            raise Exception(f"Embedding API bad request: {str(e)}")
        else:
            raise Exception(f"Embedding API error: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((TimeoutError, Exception))
    )
    def embed(self, texts: List[str]) -> List[List[float]]:
        """
        将文本转换为向量表示（Embedding）
        
        Args:
            texts: 要向量化的文本列表
        
        Returns:
            List[List[float]]: 向量列表，每个向量是一个浮点数列表
        
        Raises:
            TimeoutError: 请求超时
            Exception: API 相关错误（限流、认证失败等）
        """
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model_name
            )
            return [embedding.embedding for embedding in response.data]
        except Exception as e:
            self._handle_error(e)