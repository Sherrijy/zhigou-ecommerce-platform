from typing import List, Dict, Any, Callable, Optional

class ToolParameter:
    """工具参数定义类"""
    
    def __init__(self, name: str, type: str, description: str, required: bool = True, default: Any = None):
        """
        初始化工具参数
        
        Args:
            name: 参数名称
            type: 参数类型字符串（如 "string", "integer"）
            description: 参数描述
            required: 是否必填，默认 True
            default: 默认值，仅对非必填参数有效
        """
        self.name = name
        self.type = type
        self.description = description
        self.required = required
        self.default = default

class Tool:
    """工具基类，用于封装纯 Python 函数供 Agent 调用"""
    
    def __init__(self, name: str, description: str, func: Callable, parameters: List[ToolParameter]):
        """
        初始化工具
        
        Args:
            name: 工具名称，Agent 将通过此名称调用
            description: 工具功能描述，用于 prompt
            func: 被封装的纯 Python 函数
            parameters: 工具参数列表
        """
        self.name = name
        self.description = description
        self.func = func
        self.parameters = parameters
    
    def run(self, params: Dict[str, Any]) -> str:
        """
        Agent 调用工具的统一入口
        
        Args:
            params: 解析后的参数字典
        
        Returns:
            str: 工具执行结果的字符串表示
        
        Raises:
            Exception: 参数缺失或执行错误时抛出
        """
        resolved_params = {}
        for param in self.parameters:
            if param.name in params:
                resolved_params[param.name] = params[param.name]
            elif param.required:
                raise Exception(f"参数 '{param.name}' 是必填项")
            else:
                resolved_params[param.name] = param.default
        
        try:
            result = self.func(**resolved_params)
            return str(result) if not isinstance(result, str) else result
        except Exception as e:
            raise Exception(f"工具执行失败: {str(e)}")
    
    def to_prompt_desc(self) -> str:
        """
        生成用于 prompt 的工具描述文本
        
        Returns:
            str: 工具描述字符串
        """
        param_strs = []
        for param in self.parameters:
            if param.required:
                param_strs.append(f"{param.name}: {param.type}")
            else:
                default_str = f" (默认: {param.default})" if param.default is not None else " (可选)"
                param_strs.append(f"{param.name}: {param.type}{default_str}")
        
        params_desc = ", ".join(param_strs)
        return f"- {self.name}({params_desc}): {self.description}"
    
    def to_openai_schema(self) -> Dict:
        """
        [预留] 转换为 OpenAI function calling 格式
        
        Returns:
            Dict: OpenAI function 格式的字典
        """
        properties = {}
        required = []
        for param in self.parameters:
            properties[param.name] = {
                "type": param.type,
                "description": param.description
            }
            if param.required:
                required.append(param.name)
        
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }
