"""
Pydantic 数据模型 —— 定义请求和响应的数据结构
FastAPI 会自动根据这些模型校验数据
"""

from pydantic import BaseModel, Field
from typing import Optional


# ==================== 登录相关 ====================
# 登录请求体
class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50, description="管理员用户名")
    password: str = Field(..., min_length=1, max_length=50, description="管理员密码")

# 登录响应体
class LoginResponse(BaseModel):
    success: bool
    message: str
    admin: Optional[dict] = None


# ==================== 账户相关 ====================
# 开户请求体
class CreateAccountRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, description="户主姓名")
    id_card: str = Field(..., min_length=15, max_length=20, description="身份证号")
    phone: str = Field(default="", max_length=20, description="手机号")
    initial_deposit: float = Field(default=0.0, ge=0, description="初始存款金额")

# 存款请求体
class DepositRequest(BaseModel):
    amount: float = Field(..., gt=0, description="存款金额（必须大于0）")
    description: str = Field(default="柜台存款", max_length=200)

# 取款请求体
class WithdrawRequest(BaseModel):
    amount: float = Field(..., gt=0, description="取款金额（必须大于0）")
    description: str = Field(default="柜台取款", max_length=200)

# 转账请求体
class TransferRequest(BaseModel):
    to_account_number: str = Field(..., min_length=1, description="对方账号")
    amount: float = Field(..., gt=0, description="转账金额（必须大于0）")
    description: str = Field(default="转账", max_length=200)

# 搜索请求体-未使用
class SearchRequest(BaseModel):
    keyword: str = Field(default="", max_length=100, description="搜索关键词")


# ==================== 通用响应 ====================

class ApiResponse(BaseModel):
    success: bool
    message: str = ""
    data: Optional[dict | list] = None
