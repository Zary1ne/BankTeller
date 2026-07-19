"""
银行柜员系统 —— FastAPI 主入口
运行: uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import (
    LoginRequest, LoginResponse,
    CreateAccountRequest, DepositRequest, WithdrawRequest, TransferRequest,
    ApiResponse,
)
from database import (
    init_db, verify_admin,
    create_account, get_account, get_all_accounts, close_account, set_account_lock,
    deposit, withdraw, transfer, get_transactions, get_all_transactions, get_statistics,
    update_account,
)
from agent import process_message
from pydantic import BaseModel


class UpdateAccountRequest(BaseModel):
    name: str | None = None
    phone: str | None = None
    id_card: str | None = None


class AgentRequest(BaseModel):
    message: str
    session_id: str = "default"

# 创建 FastAPI 应用
app = FastAPI(
    title="银行柜员系统 API",
    description="基于 FastAPI + SQLite 的银行柜员管理系统",
    version="1.0.0",
)

# 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 应用启动时初始化数据库
@app.on_event("startup")
def startup():
    init_db()


# ==================== 登录接口 ====================

@app.post("/api/login", response_model=LoginResponse, tags=["管理员"])
def admin_login(req: LoginRequest):
    """管理员登录"""
    admin = verify_admin(req.username, req.password)
    if admin:
        return LoginResponse(success=True, message="登录成功", admin=admin)
    return LoginResponse(success=False, message="用户名或密码错误")


# ==================== 管理员验证（大额交易安全确认） ====================

@app.post("/api/admin/verify", response_model=ApiResponse, tags=["管理员"])
def api_verify_admin(req: LoginRequest):
    """
    验证管理员身份（用于大额交易安全确认）
    柜员进行 >= ¥5,000 的存款/取款/转账时，需输入管理员密码确认
    """
    admin = verify_admin(req.username, req.password)
    if admin:
        return ApiResponse(success=True, message="管理员验证通过")
    return ApiResponse(success=False, message="管理员密码错误", code=403)


# ==================== 账户管理接口 ====================

@app.post("/api/accounts", response_model=ApiResponse, tags=["账户管理"])
def api_create_account(req: CreateAccountRequest):
    """开户"""
    try:
        account = create_account(
            name=req.name,
            id_card=req.id_card,
            phone=req.phone,
            initial_deposit=req.initial_deposit,
        )
        return ApiResponse(success=True, message="开户成功", data=account)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/accounts", response_model=ApiResponse, tags=["账户管理"])
def api_get_accounts(search: str = ""):
    """获取账户列表（支持搜索）"""
    accounts = get_all_accounts(search)
    return ApiResponse(success=True, data=accounts)


@app.get("/api/accounts/{account_id}", response_model=ApiResponse, tags=["账户管理"])
def api_get_account(account_id: int):
    """查询单个账户详情"""
    account = get_account(account_id=account_id)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    return ApiResponse(success=True, data=account)


@app.delete("/api/accounts/{account_id}", response_model=ApiResponse, tags=["账户管理"])
def api_close_account(account_id: int):
    """销户"""
    account = get_account(account_id=account_id)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    close_account(account_id)
    return ApiResponse(success=True, message=f"账户 {account['account_number']} 已注销")


@app.put("/api/accounts/{account_id}/lock", response_model=ApiResponse, tags=["账户管理"])
def api_lock_account(account_id: int):
    """锁定账户"""
    account = set_account_lock(account_id, True)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    return ApiResponse(success=True, message="账户已锁定", data=account)


@app.put("/api/accounts/{account_id}/unlock", response_model=ApiResponse, tags=["账户管理"])
def api_unlock_account(account_id: int):
    """解锁账户"""
    account = set_account_lock(account_id, False)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    return ApiResponse(success=True, message="账户已解锁", data=account)


@app.put("/api/accounts/{account_id}", response_model=ApiResponse, tags=["账户管理"])
def api_update_account(account_id: int, req: UpdateAccountRequest):
    """修改账户信息（姓名、手机号、身份证号）"""
    account = update_account(
        account_id,
        name=req.name,
        phone=req.phone,
        id_card=req.id_card,
    )
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    return ApiResponse(success=True, message="账户信息已更新", data=account)


# ==================== 交易接口 ====================

@app.post("/api/accounts/{account_id}/deposit", response_model=ApiResponse, tags=["交易操作"])
def api_deposit(account_id: int, req: DepositRequest):
    """存款"""
    account = get_account(account_id=account_id)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    if account["is_locked"]:
        raise HTTPException(status_code=400, detail="账户已锁定，无法操作")
    result = deposit(account_id, req.amount, req.description)
    return ApiResponse(success=True, message=f"存款成功 ¥{req.amount:,.2f}", data=result)


@app.post("/api/accounts/{account_id}/withdraw", response_model=ApiResponse, tags=["交易操作"])
def api_withdraw(account_id: int, req: WithdrawRequest):
    """取款"""
    account = get_account(account_id=account_id)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    if account["is_locked"]:
        raise HTTPException(status_code=400, detail="账户已锁定，无法操作")
    if account["balance"] < req.amount:
        raise HTTPException(status_code=400, detail="余额不足")
    result = withdraw(account_id, req.amount, req.description)
    return ApiResponse(success=True, message=f"取款成功 ¥{req.amount:,.2f}", data=result)


@app.post("/api/accounts/{account_id}/transfer", response_model=ApiResponse, tags=["交易操作"])
def api_transfer(account_id: int, req: TransferRequest):
    """转账"""
    account = get_account(account_id=account_id)
    if not account:
        raise HTTPException(status_code=404, detail="账户不存在")
    if account["is_locked"]:
        raise HTTPException(status_code=400, detail="账户已锁定，无法操作")
    if account["balance"] < req.amount:
        raise HTTPException(status_code=400, detail="余额不足")

    result = transfer(account_id, req.to_account_number, req.amount, req.description)
    if not result:
        raise HTTPException(status_code=400, detail="转账失败，请检查对方账号")
    return ApiResponse(success=True, message=f"转账成功 ¥{req.amount:,.2f}", data=result)


# ==================== 交易记录 ====================

@app.get("/api/accounts/{account_id}/transactions", response_model=ApiResponse, tags=["交易记录"])
def api_get_transactions(account_id: int):
    """获取某账户的交易记录"""
    records = get_transactions(account_id)
    return ApiResponse(success=True, data=records)


@app.get("/api/transactions", response_model=ApiResponse, tags=["交易记录"])
def api_get_all_transactions(limit: int = 100):
    """获取全部交易记录"""
    records = get_all_transactions(limit)
    return ApiResponse(success=True, data=records)


# ==================== 统计接口 ====================

@app.get("/api/statistics", response_model=ApiResponse, tags=["统计"])
def api_get_statistics():
    """获取系统统计数据"""
    stats = get_statistics()
    return ApiResponse(success=True, data=stats)


# ==================== 根路径 ====================

# ==================== AI Agent ====================

@app.post("/api/agent", response_model=ApiResponse, tags=["AI Agent"])
def api_agent(req: AgentRequest):
    """AI Agent: 自然语言操作银行系统"""
    result = process_message(req.message, req.session_id)
    return ApiResponse(
        success=result.get("success", False),
        message=result.get("message", ""),
        data=result,
    )


@app.get("/", tags=["系统"])
def root():
    return {"message": "银行柜员系统 API 服务运行中", "docs": "/docs"}