import os
from typing import List, Dict, Iterator
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from dotenv import load_dotenv

load_dotenv()

class ChatService:
    def __init__(self):
        self.api_key = os.getenv("MODEL_API_KEY", "")
        self.base_url = os.getenv("MODEL_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
        self.model_name = os.getenv("MODEL_MODEL_NAME", "qwen-max")
        self.timeout = int(os.getenv("MODEL_TIMEOUT", 60))
        self.max_retries = int(os.getenv("MODEL_MAX_RETRIES", 3))
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout
        )
    
    def _handle_error(self, e: Exception) -> None:
        error_msg = str(e).lower()
        if 'timeout' in error_msg or 'timed out' in error_msg:
            raise TimeoutError("Model API request timed out")
        elif 'rate limit' in error_msg or '429' in error_msg:
            raise Exception("Model API rate limit exceeded")
        elif '401' in error_msg or 'authentication' in error_msg:
            raise Exception("Model API authentication failed, please check your API key")
        elif '400' in error_msg or 'bad request' in error_msg:
            raise Exception(f"Model API bad request: {str(e)}")
        else:
            raise Exception(f"Model API error: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((TimeoutError, Exception))
    )
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        发送同步对话请求到语言模型
        
        Args:
            messages: 对话消息列表，每条消息包含 role 和 content
            **kwargs: 其他可选参数（如 temperature, max_tokens 等）
        
        Returns:
            str: 模型返回的文本内容
        
        Raises:
            TimeoutError: 请求超时
            Exception: API 相关错误（限流、认证失败等）
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            self._handle_error(e)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((TimeoutError, Exception))
    )
    def chat_stream(self, messages: List[Dict[str, str]], **kwargs) -> Iterator[str]:
        """
        发送流式对话请求到语言模型
        
        Args:
            messages: 对话消息列表
            **kwargs: 其他可选参数
        
        Yields:
            str: 模型返回的文本片段（流式输出）
        """
        try:
            stream = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                stream=True,
                **kwargs
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            self._handle_error(e)
    
    def format_prompt(self, template: str, **variables) -> str:
        """
        格式化提示词模板
        
        Args:
            template: 模板字符串，支持 {变量名} 占位符
            **variables: 替换变量
        
        Returns:
            str: 格式化后的字符串
        """
        return template.format(**variables)
    
    def build_messages(self, system_prompt: str, user_prompt: str) -> List[Dict[str, str]]:
        """
        构建对话消息列表
        
        Args:
            system_prompt: 系统提示词（设定模型角色和行为）
            user_prompt: 用户输入
        
        Returns:
            List[Dict[str, str]]: 标准格式的对话消息列表
        """
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]