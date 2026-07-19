"""
AI Agent —— 自然语言操作银行系统。
策略：优先使用 Ollama 本地大模型(bank-teller)做自然语言理解，
      失败时自动降级为纯 Python 规则引擎。
支持：中文姓名 / 英文姓名 / 账号 / 银行卡号 / 中文数字。
覆盖全部 14 种操作。
"""

import json, re, sys

if sys.platform == 'win32':
    try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except: pass

# ---- Ollama 配置 ----
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("[Agent] ⚠ ollama 未安装，仅使用规则引擎。安装: pip install ollama")

OLLAMA_MODEL = None  # 运行时自动探测


def _detect_ollama_model() -> str | None:
    """探测可用的 Ollama 模型，优先 bank-teller → qwen2.5:3b → 第一个可用模型"""
    if not OLLAMA_AVAILABLE:
        return None
    try:
        raw = ollama.list()
        # Handle different return types from different ollama versions
        if hasattr(raw, 'models'):
            model_list = list(raw.models)
        elif isinstance(raw, dict):
            model_list = raw.get('models', [])
        elif isinstance(raw, (list, tuple)):
            model_list = list(raw)
        else:
            model_list = []

        model_names = []
        for m in model_list:
            if hasattr(m, 'model'):
                model_names.append(m.model)
            elif isinstance(m, dict):
                model_names.append(m.get('name') or m.get('model', ''))
            else:
                model_names.append(str(m))

        for preferred in ['bank-teller', 'qwen2.5:3b', 'qwen2.5', 'qwen2:7b']:
            for name in model_names:
                if name.startswith(preferred):
                    print(f"[Agent] Ollama 模型: {name}")
                    return name
        if model_names:
            print(f"[Agent] Ollama 模型(自动): {model_names[0]}")
            return model_names[0]
    except Exception as e:
        print(f"[Agent] Ollama 连接失败: {e}")
    return None

from database import (
    get_all_accounts, get_account, get_account_by_name, create_account,
    update_account, close_account,
    deposit, withdraw, transfer,
    get_transactions, get_all_transactions, get_statistics,
    set_account_lock, format_card_number,
)

def fmt_card(num):
    return format_card_number(num) if num else ''

# ============================================================
# 中文数字解析
# ============================================================

CN_NUM = {'零':0,'一':1,'二':2,'两':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,'百':100,'千':1000,'万':10000,'亿':100000000}
CN_BIG  = {'零':0,'壹':1,'贰':2,'叁':3,'肆':4,'伍':5,'陆':6,'柒':7,'捌':8,'玖':9,'拾':10,'佰':100,'仟':1000}

def parse_chinese_number(text: str) -> float | None:
    """解析中文数字: 五百=500, 三千=3000, 一万=10000, 三点五万=35000, 一千二=1200"""
    t = text.strip()
    if not t: return None

    # 处理 "数字+万" 如 "3.5万" "1万"
    m = re.match(r'([\d.]+)\s*万', t)
    if m: return float(m.group(1)) * 10000

    # 纯数字
    try: return float(t.replace(',',''))
    except: pass

    # 中文数字解析 —— 先检查是否只包含有效数字字符
    valid_chars = set(CN_NUM.keys()) | set(CN_BIG.keys()) | {'点'}
    if not all(ch in valid_chars for ch in t):
        return None  # 包含非数字汉字（如"张三"），不能解析为数字

    result = 0; current = 0; unit = 1
    for ch in t:
        if ch in CN_NUM:
            v = CN_NUM[ch]
            if v >= 10:  # 十百千万亿
                if v >= 10000: result = (result + current) * v; current = 0
                else: current = (current or 1) * v
            else: current = v
        elif ch in CN_BIG:
            v = CN_BIG[ch]
            if v >= 10:
                if v >= 10000: result = (result + current) * v; current = 0
                else: current = (current or 1) * v
            else: current = v
        elif ch == '点' and current == 0 and result > 0:
            pass
    return float(result + current) if (result + current) > 0 else None


def parse_amount(text: str) -> float | None:
    """从文本中提取金额（数字或中文数字）"""
    t = text.strip().replace(',','').replace(' ','').replace('￥','').replace('$','')
    if not t: return None

    # 纯数字
    m = re.match(r'^([\d.]+)$', t)
    if m: return float(m.group(1))

    # 中文数字
    return parse_chinese_number(t)


# ============================================================
# 万能目标解析（ID / 账号 / 卡号 / 中英文姓名）
# ============================================================

def clean_target(target: str) -> str:
    """清理目标字符串，去除前缀"""
    return re.sub(r'^(账户|account|用户|user)\s*', '', target.strip(), flags=re.I)


def smart_find_account(target: str) -> dict | None:
    """
    输入任意标识（数字ID、账号、卡号、中英文姓名），
    返回 {"found": True, "account": {...}} 或 {"found": False, "message": "..."}
    """
    t = target.strip()
    # 去掉常见前缀
    t = re.sub(r'^(账户|account|用户|user)\s*', '', t, flags=re.I)
    # 去掉"X号"中的"号"，如"1号账户"→"1账户"→"1"
    t = re.sub(r'(\d+)号', r'\1', t)
    t = re.sub(r'(账户|account)$', '', t, flags=re.I)
    t = t.strip()
    if not t: return None

    # 1. 尝试作为数字ID
    try:
        aid = int(t)
        acc = get_account(account_id=aid)
        if acc: return {"found": True, "account": acc, "matched_by": f"ID:{aid}"}
    except: pass

    # 2. 尝试作为账号 (如 202406251234)
    if re.match(r'^\d{8,}$', t):
        acc = get_account(account_number=t)
        if acc: return {"found": True, "account": acc, "matched_by": f"账号:{t}"}

    # 3. 尝试作为账号/卡号匹配
    cleaned = t.replace(' ', '').replace('-', '')
    if re.match(r'^\d{6,}$', cleaned):
        all_accs = get_all_accounts()
        for acc in all_accs:
            cn = (acc.get('account_number') or '').replace(' ', '').replace('-', '')
            if cn and (cleaned in cn or cn in cleaned):
                return {"found": True, "account": acc, "matched_by": f"账号:{fmt_card(acc['account_number'])}"}

    # 4. 尝试作为姓名（中英文模糊匹配）
    matches = get_account_by_name(t)
    if len(matches) == 1:
        return {"found": True, "account": matches[0], "matched_by": f"姓名:{matches[0]['name']}"}
    elif len(matches) > 1:
        names = "、".join([f"{a['name']}(ID:{a['id']})" for a in matches[:5]])
        return {"found": False, "multiple": matches, "message": f"找到多个匹配「{t}」: {names}。请指定具体的账户ID、账号或卡号。"}

    return {"found": False, "message": f"找不到「{t}」。请检查姓名/账号/卡号是否正确，或用「开户 {t}」创建新账户。"}


# ============================================================
# 主解析引擎
# ============================================================

def parse_message(text: str) -> dict:
    """解析用户自然语言，返回操作指令字典"""
    t = text.strip()
    if not t: return {"action": "chat", "message": "请输入指令。试试「查看统计」或「帮助」。"}

    # ==================== 帮助 ====================
    if re.search(r'^(帮助|help|功能|怎么用|使用说明|commands|what can you do|菜单)$', t, re.I):
        return {"action": "chat", "message": (
            "我是银行柜员助手，你可以用自然语言操作所有功能：\n\n"
            "📊 查询类:\n"
            "  • 「查看统计」- 系统概况\n"
            "  • 「列出所有账户」- 账户列表\n"
            "  • 「张三的余额」- 查询余额\n"
            "  • 「所有人的余额」- 全部余额\n"
            "  • 「搜索 张三」- 按姓名搜索\n"
            "  • 「查看账户1」- 查看详情\n"
            "  • 「账户1的交易记录」- 查看流水\n\n"
            "💰 交易类:\n"
            "  • 「存500到账户1」- 按ID存款\n"
            "  • 「给张三存500」- 按姓名存款\n"
            "  • 「向6217...存1000」- 按卡号存款\n"
            "  • 「从账户1取200」- 取款\n"
            "  • 「从账户1转100到账号」- 转账\n\n"
            "🔧 管理类:\n"
            "  • 「开户 张三」- 新开账户\n"
            "  • 「修改账户1手机号为138xxx」- 修改信息\n"
            "  • 「锁定账户1」/「解锁账户1」- 锁定/解锁\n"
            "  • 「注销账户1」- 销户"
        )}

    # ==================== 问候 ====================
    if re.search(r'^(你好|hi|hello|嗨|hey|早上好|下午好|晚上好|在吗)[\s!！。.,，]*$', t, re.I):
        return {"action": "chat", "message": "你好！我是银行柜员助手。你可以直接让我帮你办理业务，比如「查看统计」「给张三存500」。输入「帮助」查看全部功能。"}

    # ==================== 查询统计 ====================
    if re.search(r'(统计|概况|概览|总览|整体情况|overview|stats|系统.*情况)', t, re.I):
        return {"action": "stats"}

    # ==================== 所有交易（必须在 list 之前） ====================
    if re.search(r'(所有交易|全部交易|交易流水|所有流水|全部流水|all\s*transaction|查看所有交易)', t, re.I):
        return {"action": "all_transactions"}

    # ==================== 余额查询（所有/排名，必须在 list 之前） ====================
    # "所有人的余额" / "所有账户的余额" / "列出所有余额" / "余额排名" / "余额一览"
    if re.search(r'(所有|全部|每个|各).{0,4}(人|账户|账号|客户).{0,4}(余额|多少钱|多少款)|余额.{0,4}(列表|明细|一览|排名)|(列出|显示).{0,4}.*余额|list.{0,10}balance|show.{0,10}balance', t, re.I):
        return {"action": "balance", "target": "all"}

    # "余额查询 张三" / "余额查询张三" / "余额：张三" — 必须在 search 之前
    m = re.search(r'^余额\s*查询?\s*[:：\s]?\s*(\S+)', t, re.I)
    if m:
        return {"action": "balance", "target": m.group(1).strip()}

    # ==================== 列出所有账户（排除余额查询） ====================
    if re.search(r'(列出|显示|看看|查).*?(所有|全部|所有账户|账户列表|有哪些|名单)|.*?(有哪些|有什么).*(人|账户|账号)|(all\s*account|show\s*all|list\s*all)', t, re.I) and not re.search(r'余额', t, re.I):
        return {"action": "list"}

    # ==================== 搜索（排除余额查询，交由后面的 balance 规则处理） ====================
    m = re.search(r'(?:搜索|查找|找|查询|search|find)\s*[:：]?\s*(.+)', t, re.I)
    if m and not re.search(r'余额|存款|多少钱', m.group(1), re.I):
        kw = m.group(1).strip().rstrip('。！？,.!?')
        return {"action": "search", "keyword": kw}

    # ==================== 开户 ====================
    m = re.search(r'(?:开户|新开|创建|create|open).*(?:账户|account)?\s*[:：]?\s*(?:给|为|for)?\s*(\S{2,30})\s*(?:[,，]\s*(?:存|存款|deposit)?\s*(\d+))?', t, re.I)
    if m:
        deposit_amt = float(m.group(2)) if m.group(2) else 0
        return {"action": "create", "name": m.group(1).strip(), "id_card": "", "phone": "", "deposit": deposit_amt}

    # ==================== 修改账户信息 ====================
    m = re.search(r'(?:修改|更改|更新|edit|update|change)\s*(?:账户|account)?\s*(\S+?)\s*(?:的)?\s*(?:手机|电话|姓名|身份证)[号为是：:\s]*(.+)', t, re.I) or \
       re.search(r'(?:修改|更改|更新|edit|update|change)\s*(?:账户|account)?\s*(\S+?)\s*(?:的)?\s*(.+)', t, re.I)
    if m:
        target = m.group(1).strip()
        rest = m.group(2).strip()
        updates = {}
        # 提取手机号
        pm = re.search(r'(?:手机|电话|phone)[：:为是]?\s*(\d{6,15})', rest)
        if pm: updates["phone"] = pm.group(1)
        # 提取姓名
        nm = re.search(r'(?:姓名|名字|name)[：:为是]?\s*([一-鿿A-Za-z]{2,20})', rest)
        if nm: updates["name"] = nm.group(1)
        # 提取身份证
        im = re.search(r'(?:身份证|id_card|ID)[：:为是]?\s*(\d{15,20}[Xx]?)', rest)
        if im: updates["id_card"] = im.group(1)
        if not updates:
            # 直接尝试当手机号
            phone_only = re.search(r'(\d{6,15})', rest)
            if phone_only: updates["phone"] = phone_only.group(1)
            if not updates:
                return {"action": "chat", "message": "修改账户信息需要指定要改的内容。例如：「修改账户1手机号为13800000000」"}
        return {"action": "update", "target": target, **updates}

    # ==================== 转账（金额在前无介词） ====================
    amt_pat2 = r'([\d,.]+万?[\d,.]*|[一-鿿百千万亿零两十\d]+万?[一-鿿百千万亿零两十\d]*)\s*(?:元|块|块钱)?'
    m = re.search(amt_pat2 + r'\s*(?:转|转账|transfer)\s*(?:从|from)\s*(\S+?)\s*(?:到|给|至|to)\s*(\S+)', t, re.I)
    if m:
        amt = parse_amount(m.group(1))
        if amt and amt > 0:
            return {"action": "transfer", "from_target": m.group(2).strip(), "to_target": m.group(3).strip(), "amount": amt}

    # ==================== 转账 ====================
    amt_pat = r'([\d,.]+万?[\d,.]*|[一-鿿百千万亿零两十\d]+万?[一-鿿百千万亿零两十\d]*)\s*(?:元|块|块钱)?'
    # 模式1: "转X从A到B"
    m = re.search(r'(?:转|转账|transfer)\s*[:：]?\s*\$?' + amt_pat + r'\s*(?:从|from)\s*(\S+?)\s*(?:到|给|至|to)\s*(\S+)', t, re.I)
    if m:
        amt = parse_amount(m.group(1)) or (float(m.group(1).replace(',','')) if re.match(r'^[\d,.]+$', m.group(1)) else 0)
        if amt > 0: return {"action": "transfer", "from_target": m.group(2).strip(), "to_target": m.group(3).strip(), "amount": amt}
    # 模式2: "从A转X到B"
    m = re.search(r'(?:从|from)\s*(\S+?)\s*(?:转|转账|transfer)\s*[:：]?\s*\$?' + amt_pat + r'\s*(?:到|给|至|to)\s*(\S+)', t, re.I)
    if m:
        amt = parse_amount(m.group(2)) or (float(m.group(2).replace(',','')) if re.match(r'^[\d,.]+$', m.group(2)) else 0)
        if amt > 0: return {"action": "transfer", "from_target": m.group(1).strip(), "to_target": m.group(3).strip(), "amount": amt}
    # 模式3: "向B转X从A"
    m = re.search(r'(?:向|给|to)\s*(\S+)\s*(?:转|转入|转账|transfer)\s*[:：]?\s*\$?' + amt_pat + r'\s*(?:从|from)\s*(\S+)', t, re.I)
    if m:
        amt = parse_amount(m.group(2)) or (float(m.group(2).replace(',','')) if re.match(r'^[\d,.]+$', m.group(2)) else 0)
        if amt > 0: return {"action": "transfer", "from_target": m.group(3).strip(), "to_target": m.group(1).strip(), "amount": amt}
    # 模式4: "A给B转X" / "TanJinwang给YinWeijie转100元"
    m = re.search(r'(\S{2,30}?)\s*(?:给|向|to)\s*(\S{2,30}?)\s*(?:转|转账|transfer)\s*[:：]?\s*\$?' + amt_pat, t, re.I)
    if m:
        amt = parse_amount(m.group(3)) or (float(m.group(3).replace(',','')) if re.match(r'^[\d,.]+$', m.group(3)) else 0)
        if amt > 0: return {"action": "transfer", "from_target": m.group(1).strip(), "to_target": m.group(2).strip(), "amount": amt}

    # 模式5: "给B转X" / "我要给李四转500" (只有收款方)
    m = re.search(r'(?:给|向|to)\s*(\S+?)\s*(?:转|转账|transfer)\s*[:：]?\s*\$?' + amt_pat, t, re.I)
    if m:
        amt = parse_amount(m.group(2)) or (float(m.group(2).replace(',','')) if re.match(r'^[\d,.]+$', m.group(2)) else 0)
        if amt > 0: return {"action": "transfer", "from_target": "", "to_target": m.group(1).strip(), "amount": amt}

    # ==================== 存款（金额在前无介词） ====================
    # "五百元存到账户1" "500存到1"
    m = re.search(r'([\d,.]+|[一-鿿百千万亿两]+)\s*(?:元|块|块钱)?\s*(?:存|存入|存款)\s*(?:到|给|向|到账户|to|into)\s*(\S+)', t, re.I)
    if m:
        amt = parse_amount(m.group(1))
        if amt and amt > 0:
            return {"action": "deposit", "target": m.group(2).strip(), "amount": amt}

    # ==================== 存款（A给B存X） ====================
    m = re.search(r'(\S{2,30}?)\s*(?:给|向|to)\s*(\S{2,30}?)\s*(?:存|存入|存款|deposit)\s*[:：]?\s*\$?' + amt_pat, t, re.I)
    if m:
        amt = parse_amount(m.group(3)) or (float(m.group(3).replace(',','')) if re.match(r'^[\d,.]+$', m.group(3)) else 0)
        if amt > 0: return {"action": "deposit", "target": m.group(2).strip(), "amount": amt, "description": f"来自{m.group(1).strip()}的存款"}

    # ==================== 存款 ====================
    deposit_patterns = [
        r'(?:存|存入|存款|deposit)\s*[:：]?\s*\$?\s*([\d,.]+|[一-鿿百千万亿]+)\s*(?:万|元|块|块钱)?\s*(?:到|给|向|到账户|to|into)\s*(.+?)\s*$',
        r'(?:向|给|到)\s*(.+?)\s*(?:存|存入|存款|deposit)\s*[:：]?\s*\$?\s*([\d,.]+|[一-鿿百千万亿]+)',
    ]
    for pat in deposit_patterns:
        m = re.search(pat, t, re.I)
        if m:
            g1, g2 = m.group(1).strip(), m.group(2).strip()
            amt1 = parse_amount(g1)
            amt2 = parse_amount(g2)
            # 两个都能解析为金额 → 选短的作为金额，长的作为卡号/账号
            if amt1 is not None and amt2 is not None:
                if len(g1) <= len(g2):
                    amt, target = amt1, g2
                else:
                    amt, target = amt2, g1
            elif amt1 is not None:
                amt, target = amt1, g2
            elif amt2 is not None:
                amt, target = amt2, g1
            else:
                # 两个都不是金额 → 第一个尝试作为金额解析
                if re.match(r'^[\d,.]+$', g1):
                    amt, target = float(g1.replace(',','')), g2
                elif re.match(r'^[\d,.]+$', g2):
                    amt, target = float(g2.replace(',','')), g1
                else:
                    continue
            if amt <= 0: continue
            return {"action": "deposit", "target": target, "amount": amt}

    # ==================== 取款（金额在前） ====================
    m = re.search(r'([\d,.]+|[一-鿿百千万亿两]+)\s*(?:元|块|块钱)?\s*(?:取|取出|取款|提现)\s*(?:从|from)\s*(\S+)', t, re.I)
    if m:
        amt = parse_amount(m.group(1))
        if amt and amt > 0:
            return {"action": "withdraw", "target": m.group(2).strip(), "amount": amt}

    # ==================== 取款 ====================
    withdraw_patterns = [
        r'(?:取|取出|取款|提现|withdraw)\s*[:：]?\s*\$?\s*([\d,.]+|[一-鿿百千万亿]+)\s*(?:万|元|块|块钱)?\s*(?:从|from)\s*(.+?)\s*$',
        r'(?:从|from)\s*(.+?)\s*(?:取|取出|取款|提现|withdraw)\s*[:：]?\s*\$?\s*([\d,.]+|[一-鿿百千万亿]+)',
    ]
    for pat in withdraw_patterns:
        m = re.search(pat, t, re.I)
        if m:
            g1, g2 = m.group(1).strip(), m.group(2).strip()
            amt1 = parse_amount(g1)
            amt2 = parse_amount(g2)
            if amt1 is not None and amt2 is not None:
                amt, target = (amt1, g2) if len(g1) <= len(g2) else (amt2, g1)
            elif amt1 is not None: amt, target = amt1, g2
            elif amt2 is not None: amt, target = amt2, g1
            else:
                if re.match(r'^[\d,.]+$', g1): amt, target = float(g1.replace(',','')), g2
                elif re.match(r'^[\d,.]+$', g2): amt, target = float(g2.replace(',','')), g1
                else: continue
            if amt <= 0: continue
            return {"action": "withdraw", "target": target, "amount": amt}

    # ==================== 锁定/解锁 ====================
    # "把张三的账户冻结" / "冻结李四" / "lock account 1" / "把王五的卡冻结了"
    m = re.search(r'(?:把|将|让)?\s*(\S+?)\s*(?:的)?\s*(?:账户|account|卡)?\s*(?:锁定|冻结|lock)\s*(?:了|吧|吗|呢)?$', t, re.I)
    if m and m.group(1).strip() not in ('把','将','让','的'):
        return {"action": "lock", "target": m.group(1).strip()}
    m = re.search(r'(?:锁定|冻结|lock)\s*(?:账户|account)?\s*(\S+?)(?:的|了|吧|吗|呢)?$', t, re.I)
    if m: return {"action": "lock", "target": m.group(1).strip()}

    m = re.search(r'(?:把|将|让)?\s*(\S+?)\s*(?:的)?\s*(?:账户|account|卡)?\s*(?:解锁|解冻|unlock)\s*(?:了|吧|吗|呢)?$', t, re.I)
    if m and m.group(1).strip() not in ('把','将','让','的'):
        return {"action": "unlock", "target": m.group(1).strip()}
    m = re.search(r'(?:解锁|解冻|unlock)\s*(?:账户|account)?\s*(\S+?)(?:的|了|吧|吗|呢)?$', t, re.I)
    if m: return {"action": "unlock", "target": m.group(1).strip()}

    # ==================== 销户 ====================
    m = re.search(r'(?:销户|注销|删除|关闭|close|delete|remove)\s*(?:账户|account)?\s*(\S+)', t, re.I)
    if m: return {"action": "close_account", "target": m.group(1).strip()}

    # ==================== 交易记录（标识符在前） ====================
    # "202606256668的交易记录" "账户1的交易" "账户1的交易记录"
    m = re.search(r'^(\S+?)\s*的\s*(?:交易|记录|流水|history|transaction)', t, re.I)
    if m:
        target = m.group(1).strip().rstrip('的')
        if target and not re.match(r'^(所有|全部|查看|搜索|显示|列出)$', target):
            return {"action": "transactions", "target": target}

    # ==================== 交易记录 ====================
    # "账户1的交易记录" / "202606256668的交易记录"
    m = re.search(r'(?:账户|account)\s*(\S+?)\s*(?:的)?\s*(?:交易|记录|流水)', t, re.I)
    if m and m.group(1).strip() not in ('所有','全部','记录','交易'):
        return {"action": "transactions", "target": m.group(1).strip()}
    # "交易记录 of 账户1"
    m = re.search(r'(?:交易|记录|流水|history|transaction)\s*(?:of|for|的)?\s*(?:账户|account)?\s*(\S+)', t, re.I)
    if m:
        target = m.group(1).strip()
        if target not in ('记录','交易','流水','history','transaction','所有','全部','of','for','的'):
            return {"action": "transactions", "target": target}

    # ==================== 余额查询（多个用户） ====================
    # "张三和李四的余额" / "张三、李四余额"
    m = re.search(r'(.+?)\s*(?:和|与|、|,)\s*(.+?)\s*(?:的)?\s*(?:余额|存款|多少钱|账户.{0,2}钱|余额多少)', t, re.I)
    if m:
        return {"action": "balance", "target": f"{m.group(1).strip()},{m.group(2).strip()}"}

    # ==================== 余额查询（单个用户） ====================
    # 先去掉常见前缀动词，再做模式匹配（长词在前避免短词截断）
    t_bal = re.sub(r'^(?:帮我查一下|帮我查查|帮我看看|帮我查询|麻烦查一下|请问一下|查一下|查看|查询|查查|看看|显示|帮我看|请查|请问|麻烦|看一下|帮我查|查)\s*', '', t, flags=re.I)

    # 模式1: "张三的余额" / "账户1余额" / "张三余额"
    m = re.search(r'^(\S+?)\s*(?:的)?\s*(?:账户|卡)?\s*(?:余额|存款)\s*(?:是多少|多少|呢|吗|了)?\s*$', t_bal, re.I)
    if m and m.group(1).strip() not in ('所有', '全部', '每个', '各'):
        return {"action": "balance", "target": m.group(1).strip()}
    # 模式2: "张三还有多少钱" / "张三账户里有多少钱" / "张三卡里还有多少钱"
    m = re.search(r'^(\S+?)\s*(?:的)?\s*(?:账户里|卡里|账户|卡)?\s*(?:还有多少钱|有多少钱|剩多少钱|里面多少钱|还有多少款)\s*$', t_bal, re.I)
    if m and m.group(1).strip() not in ('所有', '全部', '每个', '各'):
        return {"action": "balance", "target": m.group(1).strip()}
    # 模式3: "余额 张三" / "余额查询 张三" / "balance of account 1"
    m = re.search(r'^余额\s*(?:查询|查)?\s*[:：]?\s*(\S+)', t_bal, re.I)
    if m and m.group(1).strip() not in ('所有', '全部', '列表', '明细', '排名', '一览'):
        return {"action": "balance", "target": m.group(1).strip()}
    m = re.search(r'^balance\s*(?:of|for)?\s*(?:account\s*)?(\S+)', t, re.I)
    if m:
        return {"action": "balance", "target": m.group(1).strip()}

    # ==================== 查看账户 ====================
    # "账户1" / "查看账户1" / "view account 1"
    m = re.search(r'(?:查看|详情|明细|view|detail|show).*(?:账户|account)?\s*(\S+)', t, re.I) or \
       re.search(r'^(?:账户|account)\s*(\d+)$', t, re.I)
    if m:
        return {"action": "view", "target": m.group(1).strip()}

    # ==================== 兜底 ====================
    # 纯数字ID → 查看账户
    m = re.search(r'^(\d+)$', t)
    if m: return {"action": "view", "target": m.group(1)}

    # 纯姓名（2-4个汉字，排除常见非姓名用字和动词）
    m = re.match(r'^([一-鿿]{2,4})$', t)
    if m:
        name = m.group(1)
        # 排除包含常见非姓名用字/动词的文本
        if not re.search(r'[的是有在和或怎么样了吗呢为以可会就都要去能这那了存取转查搜看帮开锁冻解销注删关显列]', name):
            return {"action": "view", "target": name}

    # 彻底不知道
    return {"action": "chat", "message": (
        "抱歉，我没理解你的意思。你可以试试：\n"
        "• 「查看统计」- 系统概况\n"
        "• 「列出所有账户」- 账户列表\n"
        "• 「张三的余额」- 查询余额\n"
        "• 「存500到账户1」- 存款\n"
        "• 「从账户1取200」- 取款\n"
        "• 「给张三存500」- 按姓名存款\n"
        "• 「开户 李四」- 新开账户\n"
        "输入「帮助」查看更多。"
    )}


# ============================================================
# 操作执行引擎
# ============================================================

def execute(action: dict) -> dict:
    """执行操作指令，返回结果"""
    try:
        act = action.get("action", "chat")

        # ---- 统计 ----
        if act == "stats":
            stats = get_statistics()
            return {"success": True, "type": "stats", "message": (
                f"系统共有 {stats['total_accounts']} 个账户，"
                f"总余额 ¥{stats['total_balance']:,.2f}，"
                f"累计交易 {stats['total_transactions']} 笔，"
                f"今日交易 {stats['today_transactions']} 笔。"
            ), "data": stats}

        # ---- 列出所有账户 ----
        if act == "list":
            accounts = get_all_accounts()
            if not accounts:
                return {"success": True, "type": "list", "message": "目前还没有任何账户。", "data": []}
            lines = []
            for a in accounts:
                card = fmt_card(a['account_number'])
                status = '已锁定' if a['is_locked'] else '正常'
                lines.append(f"  ID:{a['id']} | {a['name']} | {card} | ¥{a['balance']:,.2f} | {status}")
            return {"success": True, "type": "list", "message": f"共 {len(accounts)} 个账户:\n" + "\n".join(lines), "data": accounts}

        # ---- 搜索 ----
        if act == "search":
            kw = action.get("keyword", "")
            accounts = get_all_accounts(kw)
            if not accounts:
                return {"success": True, "type": "search", "message": f"没有找到匹配「{kw}」的账户。", "data": []}
            lines = []
            for a in accounts[:15]:
                lines.append(f"  ID:{a['id']} | {a['name']} | {a['account_number']} | ¥{a['balance']:,.2f}")
            msg = f"找到 {len(accounts)} 个匹配「{kw}」的账户:\n" + "\n".join(lines)
            if len(accounts) > 15: msg += f"\n  ...还有 {len(accounts)-15} 个"
            return {"success": True, "type": "search", "message": msg, "data": accounts}

        # ---- 余额查询 ----
        if act == "balance":
            target = action.get("target", "").strip()
            if not target:
                return {"success": False, "type": "error", "message": "请指定要查询余额的账户，例如「张三的余额」或「账户1余额」。"}

            # 查询所有用户余额
            if target == "all":
                accounts = get_all_accounts()
                if not accounts:
                    return {"success": True, "type": "balance", "message": "目前还没有任何账户。", "data": []}
                lines = []
                sorted_accs = sorted(accounts, key=lambda x: x['balance'], reverse=True)
                for i, a in enumerate(sorted_accs, 1):
                    status = ' (已锁定)' if a['is_locked'] else ''
                    lines.append(f"  {i}. {a['name']}（ID:{a['id']}）¥{a['balance']:,.2f}{status}")
                total = sum(a['balance'] for a in accounts)
                msg = f"所有账户余额（共{len(accounts)}个，合计 ¥{total:,.2f}）:\n" + "\n".join(lines)
                return {"success": True, "type": "balance", "message": msg, "data": sorted_accs}

            # 查询多个用户余额（逗号分隔）
            if ',' in target:
                names = [n.strip() for n in target.split(',') if n.strip()]
                results = []
                not_found = []
                for name in names:
                    result = smart_find_account(name)
                    if result and result.get("found"):
                        acc = result["account"]
                        status = ' (已锁定)' if acc['is_locked'] else ''
                        results.append(f"  {acc['name']}（ID:{acc['id']}）¥{acc['balance']:,.2f}{status}")
                    else:
                        not_found.append(name)
                msg = "余额查询结果:\n" + "\n".join(results) if results else ""
                if not_found:
                    msg += f"\n未找到: {'、'.join(not_found)}"
                return {"success": True, "type": "balance", "message": msg, "data": results}

            # 查询单个用户余额
            result = smart_find_account(target)
            if not result or not result.get("found"):
                if result and result.get("multiple"):
                    return {"success": False, "type": "error", "message": result["message"]}
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」") if result else f"找不到「{target}」"}
            acc = result["account"]
            status = ' (已锁定)' if acc['is_locked'] else '正常'
            msg = (
                f"余额查询结果:\n"
                f"  姓名: {acc['name']}\n"
                f"  账号: {fmt_card(acc['account_number'])}\n"
                f"  余额: ¥{acc['balance']:,.2f}\n"
                f"  状态: {status}"
            )
            return {"success": True, "type": "balance", "message": msg, "data": acc}

        # ---- 查看账户 ----
        if act == "view":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」") if result else f"请指定要查看的账户"}
            acc = result["account"]
            card = fmt_card(acc['account_number'])
            status = '已锁定' if acc['is_locked'] else '正常'
            msg = (
                f"账户详情 ({result.get('matched_by','')}):\n"
                f"  姓名: {acc['name']}\n"
                f"  账号: {card}\n"
                f"  余额: ¥{acc['balance']:,.2f}\n"
                f"  状态: {status}\n"
                f"  开户: {acc['created_at']}\n"
                f"  身份证: {acc['id_card'] or '未填写'}\n"
                f"  手机: {acc['phone'] or '未填写'}"
            )
            txs = get_transactions(acc['id'])
            return {"success": True, "type": "view", "message": msg, "data": {"account": acc, "transactions": txs[:10]}}

        # ---- 开户 ----
        if act == "create":
            name = action.get("name", "").strip()
            if not name: return {"success": False, "type": "error", "message": "开户需要提供姓名。"}
            acc = create_account(
                name=name,
                id_card=action.get("id_card", ""),
                phone=action.get("phone", ""),
                initial_deposit=float(action.get("deposit", 0)),
            )
            card = fmt_card(acc['account_number'])
            return {"success": True, "type": "create", "message": (
                f"开户成功！\n"
                f"  姓名: {acc['name']}\n"
                f"  账号: {card}\n"
                f"  余额: ¥{acc['balance']:,.2f}"
            ), "data": acc}

        # ---- 修改账户 ----
        if act == "update":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」") if result else "请指定要修改的账户"}
            acc = result["account"]
            updates = {}
            if action.get("name"): updates["name"] = action["name"]
            if action.get("phone"): updates["phone"] = action["phone"]
            if action.get("id_card"): updates["id_card"] = action["id_card"]
            if not updates: return {"success": False, "type": "error", "message": "请指定要修改的内容（姓名/手机号/身份证号）"}
            updated = update_account(acc["id"], **updates)
            if not updated: return {"success": False, "type": "error", "message": "修改失败"}
            changed = "、".join(updates.keys())
            return {"success": True, "type": "update", "message": f"账户 {acc['name']} 的 {changed} 已更新。", "data": updated}

        # ---- 销户 ----
        if act == "close_account":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」") if result else "请指定要注销的账户"}
            acc = result["account"]
            close_account(acc["id"])
            return {"success": True, "type": "close_account", "message": f"账户 {acc['name']}（{acc['account_number']}）已注销。"}

        # ---- 存款 ----
        if act == "deposit":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                if result and result.get("multiple"):
                    return {"success": False, "type": "error", "message": result["message"]}
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」，无法存款。") if result else "请指定存款目标"}
            acc = result["account"]
            if acc["is_locked"]: return {"success": False, "type": "error", "message": f"账户 {acc['name']} 已锁定，无法存款。"}
            amt = float(action.get("amount", 0))
            if amt <= 0: return {"success": False, "type": "error", "message": "存款金额必须大于0。"}
            updated = deposit(acc["id"], amt, action.get("description", "柜台存款"))
            return {"success": True, "type": "deposit", "message": (
                f"存款成功！向 {acc['name']}（{acc['account_number']}）存入 ¥{amt:,.2f}，当前余额 ¥{updated['balance']:,.2f}。"
            ), "data": updated}

        # ---- 取款 ----
        if act == "withdraw":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                if result and result.get("multiple"):
                    return {"success": False, "type": "error", "message": result["message"]}
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」，无法取款。") if result else "请指定取款目标"}
            acc = result["account"]
            if acc["is_locked"]: return {"success": False, "type": "error", "message": f"账户 {acc['name']} 已锁定，无法取款。"}
            amt = float(action.get("amount", 0))
            if amt <= 0: return {"success": False, "type": "error", "message": "取款金额必须大于0。"}
            if acc["balance"] < amt: return {"success": False, "type": "error", "message": f"余额不足。{acc['name']} 当前余额 ¥{acc['balance']:,.2f}，无法取出 ¥{amt:,.2f}。"}
            updated = withdraw(acc["id"], amt, action.get("description", "柜台取款"))
            if not updated: return {"success": False, "type": "error", "message": "取款失败，请检查账户状态。"}
            return {"success": True, "type": "withdraw", "message": (
                f"取款成功！从 {acc['name']}（{acc['account_number']}）取出 ¥{amt:,.2f}，当前余额 ¥{updated['balance']:,.2f}。"
            ), "data": updated}

        # ---- 转账 ----
        if act == "transfer":
            from_t = action.get("from_target", "")
            to_t = action.get("to_target", "")
            amt = float(action.get("amount", 0))
            if amt <= 0: return {"success": False, "type": "error", "message": "转账金额必须大于0。"}

            # 未指定转出账户 → 提示用户
            if not from_t:
                return {"success": False, "type": "error", "message": "请指定转出账户，例如「从账户1给李四转500」。"}

            # 解析转出账户
            fr = smart_find_account(from_t)
            if not fr or not fr.get("found"):
                return {"success": False, "type": "error", "message": f"找不到转出账户「{from_t}」"}
            from_acc = fr["account"]
            if from_acc["is_locked"]: return {"success": False, "type": "error", "message": f"转出账户 {from_acc['name']} 已锁定。"}
            if from_acc["balance"] < amt: return {"success": False, "type": "error", "message": f"余额不足。{from_acc['name']} 当前 ¥{from_acc['balance']:,.2f}。"}

            # 解析转入账户
            to = smart_find_account(to_t)
            if not to or not to.get("found"):
                return {"success": False, "type": "error", "message": f"找不到转入账户「{to_t}」"}
            to_acc = to["account"]
            if from_acc["id"] == to_acc["id"]: return {"success": False, "type": "error", "message": "不能向自己转账。"}

            result_tx = transfer(from_acc["id"], to_acc["account_number"], amt, action.get("description", "转账"))
            if not result_tx: return {"success": False, "type": "error", "message": "转账失败，请检查账户状态。"}
            return {"success": True, "type": "transfer", "message": (
                f"转账成功！从 {from_acc['name']} 向 {to_acc['name']} 转入 ¥{amt:,.2f}。当前余额 ¥{result_tx['balance']:,.2f}。"
            ), "data": result_tx}

        # ---- 锁定 ----
        if act == "lock":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」") if result else "请指定要锁定的账户"}
            acc = result["account"]
            updated = set_account_lock(acc["id"], True)
            return {"success": True, "type": "lock", "message": f"账户 {acc['name']}（{acc['account_number']}）已锁定。"}

        # ---- 解锁 ----
        if act == "unlock":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」") if result else "请指定要解锁的账户"}
            acc = result["account"]
            updated = set_account_lock(acc["id"], False)
            return {"success": True, "type": "unlock", "message": f"账户 {acc['name']}（{acc['account_number']}）已解锁。"}

        # ---- 交易记录 ----
        if act == "transactions":
            target = action.get("target", "")
            result = smart_find_account(target)
            if not result or not result.get("found"):
                return {"success": False, "type": "error", "message": result.get("message", f"找不到「{target}」") if result else "请指定账户"}
            acc = result["account"]
            txs = get_transactions(acc["id"])
            if not txs:
                return {"success": True, "type": "transactions", "message": f"{acc['name']} 暂无交易记录。", "data": []}
            lines = [f"  {tx['created_at']} | {tx['type']} | ¥{tx['amount']:,.2f} | 余额¥{tx['balance_after']:,.2f}" for tx in txs[:15]]
            msg = f"{acc['name']} 的交易记录（最近{min(len(txs),15)}笔）:\n" + "\n".join(lines)
            if len(txs) > 15: msg += f"\n  ...还有 {len(txs)-15} 笔"
            return {"success": True, "type": "transactions", "message": msg, "data": txs}

        # ---- 所有交易 ----
        if act == "all_transactions":
            txs = get_all_transactions(50)
            if not txs:
                return {"success": True, "type": "all_transactions", "message": "暂无交易记录。", "data": []}
            lines = [f"  {tx.get('name','?')} | {tx['type']} | ¥{tx['amount']:,.2f} | {tx['created_at']}" for tx in txs[:20]]
            msg = f"最近{min(len(txs),20)}笔交易:\n" + "\n".join(lines)
            if len(txs) > 20: msg += f"\n  ...还有 {len(txs)-20} 笔"
            return {"success": True, "type": "all_transactions", "message": msg, "data": txs}

        # ---- 闲聊 ----
        return {"success": True, "type": "chat", "message": action.get("message", "有什么可以帮你的？")}

    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"success": False, "type": "error", "message": f"执行出错: {str(e)}"}


# ============================================================
# Ollama 自然语言解析（优先）
# ============================================================

def parse_with_ollama(message: str) -> dict | None:
    """使用 Ollama 本地大模型解析用户自然语言指令"""
    global OLLAMA_MODEL
    if not OLLAMA_AVAILABLE:
        return None

    # 自动探测可用模型（首次调用时）
    if OLLAMA_MODEL is None:
        OLLAMA_MODEL = _detect_ollama_model()
        if OLLAMA_MODEL is None:
            print("[Agent] Ollama 无可用模型，降级为规则引擎")
            return None

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": message}],
            options={"temperature": 0.0, "num_predict": 200},
        )
        raw = response["message"]["content"].strip()
        json_match = re.search(r'\{[^{}]*\}', raw, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group(0))
            if parsed.get("action"):
                print(f"[Agent] Ollama({OLLAMA_MODEL}) 解析: {parsed.get('action')}")
                return parsed
    except Exception as e:
        print(f"[Agent] Ollama 调用失败: {e}")
        OLLAMA_MODEL = None  # 重置，下次重试
    return None


# ============================================================
# 对外接口
# ============================================================

def _is_definite_match(parsed: dict, message: str) -> bool:
    """判断规则匹配是否"确定命中"（非兜底、非闲聊）"""
    act = parsed.get("action", "")
    if act == "chat":
        return False
    # 兜底情况：纯数字、纯姓名、或者完全没匹配到
    if act == "view" and (re.match(r'^(\d+)$', message.strip()) or re.match(r'^([一-鿿A-Za-z]{2,20})$', message.strip())):
        return True  # 纯数字/姓名查看是合理的
    return True

# ============================================================
# 敏感操作确认机制
# ============================================================

# 需要确认的操作类型
SENSITIVE_ACTIONS = {"deposit", "withdraw", "transfer", "close_account", "lock", "unlock"}

# 内存中暂存待确认的操作（生产环境应使用 Redis）
pending_actions: dict[str, dict] = {}

import uuid


def process_message(message: str, session_id: str = None) -> dict:
    """处理用户消息：
    1. 如果是确认/取消操作，处理 pending action
    2. 规则匹配先跑，如果能"确定命中"（非兜底闲聊），直接用规则结果
    3. 规则兜底时，用 Ollama 大模型做自然语言理解
    """

    # === 处理确认/取消 ===
    if message.strip().lower() in ('yes', 'y', '确认', '是', '确定', 'ok', '好的', '可以', 'confirm', 'yes please'):
        if session_id and session_id in pending_actions:
            pending = pending_actions.pop(session_id)
            result = execute(pending["parsed"])
            result["confirmed"] = True
            result["message"] = "已确认执行。" + result.get("message", "")
            print(f"[Agent] 确认执行: {pending['parsed'].get('action')}")
            return result
        return {"success": True, "type": "chat", "message": "没有待确认的操作。请输入新的指令。"}

    if message.strip().lower() in ('no', 'n', '取消', '不', '否', '算了', 'cancel', '不要'):
        if session_id and session_id in pending_actions:
            pending = pending_actions.pop(session_id)
            print(f"[Agent] 取消操作: {pending['parsed'].get('action')}")
            return {"success": True, "type": "chat", "message": "已取消操作。请输入新的指令。"}
        return {"success": True, "type": "chat", "message": "好的，已取消。"}

    # === 规则优先，Ollama 兜底 ===
    rule_parsed = parse_message(message)
    rule_action = rule_parsed.get("action", "")

    if rule_action != "chat":
        # 规则能识别 → 直接用（100% 准确，零延迟）
        parsed = rule_parsed
        source = "rule"
    else:
        # 规则不认识 → 尝试 Ollama
        ollama_parsed = parse_with_ollama(message)
        if ollama_parsed and ollama_parsed.get("action"):
            parsed = ollama_parsed
            source = "ollama"
        else:
            parsed = rule_parsed
            source = "rule-fallback"

    action = parsed.get("action", "")
    print(f"[Agent] 解析({source}): {action} <- " + repr(message[:60]) + "")

    engine_label = "Ollama" if source == "ollama" else "Rules"

    # 敏感操作需要二次确认
    if action in SENSITIVE_ACTIONS:
        confirm_msg = _build_confirmation(parsed, action)
        parsed["_pending"] = True
        parsed["_original_message"] = message

        sid = session_id or "default"
        pending_actions[sid] = {"parsed": parsed, "timestamp": __import__('time').time()}

        print(f"[Agent] 等待确认: {action}")
        return {
            "success": True,
            "type": "pending",
            "pending": True,
            "action": action,
            "message": confirm_msg,
            "engine": engine_label,
        }

    result = execute(parsed)
    result["engine"] = engine_label
    print(f"[Agent] 执行: {result.get('type')} {'OK' if result.get('success') else 'FAIL'}")
    return result


def _build_confirmation(parsed: dict, action: str) -> str:
    """构建确认提示文本"""
    warnings = {
        "deposit": "存款",
        "withdraw": "取款",
        "transfer": "转账",
        "close_account": "销户",
        "lock": "锁定账户",
        "unlock": "解锁账户",
    }
    op_name = warnings.get(action, action)
    amt = parsed.get("amount", "")
    target = parsed.get("target", "") or parsed.get("from_target", "")

    if action == "transfer":
        msg = (f"确认转账？\n"
               f"  转出: {parsed.get('from_target','?')}\n"
               f"  转入: {parsed.get('to_target','?')}\n"
               f"  金额: ¥{amt:,.2f}" if isinstance(amt, (int, float)) else f"  金额: {amt}")
    elif action in ("deposit", "withdraw"):
        amt_str = f"¥{amt:,.2f}" if isinstance(amt, (int, float)) else str(amt)
        msg = f"确认{op_name}？\n  目标: {target}\n  金额: {amt_str}"
    elif action == "close_account":
        msg = f"确认销户 {target}？此操作不可撤销！"
    else:
        msg = f"确认{op_name} {target}？"

    msg += "\n\n回复「确认」执行，回复「取消」放弃。"
    return msg
