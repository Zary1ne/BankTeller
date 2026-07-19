-- bank.db 数据导出 (UTF-8)
-- 导出时间: 2026-06-27

-- ==================== 表: admins ====================
DROP TABLE IF EXISTS admins;
CREATE TABLE admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        );

INSERT INTO admins (id, username, password_hash, created_at) VALUES (1, 'admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', '2026-06-25 00:21:36');

-- ==================== 表: accounts ====================
DROP TABLE IF EXISTS accounts;
CREATE TABLE accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            id_card TEXT NOT NULL,
            phone TEXT DEFAULT '',
            balance REAL DEFAULT 0.0,
            is_locked INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        );

INSERT INTO accounts (id, account_number, name, id_card, phone, balance, is_locked, created_at) VALUES (1, '6217009162472417792', 'YinWeijie', '431382200703080296', '17373808551', 706780.0, 0, '2026-06-25 00:21:36');
INSERT INTO accounts (id, account_number, name, id_card, phone, balance, is_locked, created_at) VALUES (3, '6217007139635079224', 'ChenMinjie', '431382200609150024', '19040561586', 12345679802.0, 0, '2026-06-25 19:57:40');
INSERT INTO accounts (id, account_number, name, id_card, phone, balance, is_locked, created_at) VALUES (4, '6217004943586953763', 'ChenYaduo', '430715200606080024', '13801010202', 888888231360.0, 0, '2026-06-27 00:56:19');
INSERT INTO accounts (id, account_number, name, id_card, phone, balance, is_locked, created_at) VALUES (5, '6217008271209252439', 'TanJinwang', '431705200712130912', '17845261346', 68768.0, 0, '2026-06-27 00:57:10');

-- ==================== 表: transactions ====================
DROP TABLE IF EXISTS transactions;
CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            balance_after REAL NOT NULL,
            related_account TEXT DEFAULT '',
            description TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        );

INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (1, 1, 'deposit', 1000.0, 1000.0, '', 'Initial deposit', '2026-06-25 00:21:36');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (4, 1, 'withdraw', 100.0, 900.0, '', '柜台取款', '2026-06-25 00:21:36');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (5, 1, 'deposit', 500.0, 1400.0, '', '柜台存款', '2026-06-25 00:21:36');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (6, 1, 'deposit', 100.0, 1500.0, '', '柜台存款', '2026-06-25 00:22:22');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (7, 1, 'deposit', 500.0, 2000.0, '', '柜台存款', '2026-06-25 09:56:17');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (8, 1, 'deposit', 500.0, 2500.0, '', '柜台存款', '2026-06-25 09:57:46');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (9, 1, 'withdraw', 200.0, 2300.0, '', '柜台取款', '2026-06-25 09:57:46');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (10, 1, 'deposit', 500.0, 2800.0, '', '柜台存款', '2026-06-25 11:08:53');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (11, 1, 'withdraw', 200.0, 2600.0, '', '柜台取款', '2026-06-25 11:08:53');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (12, 1, 'deposit', 10.0, 2610.0, '', '柜台存款', '2026-06-25 11:57:58');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (13, 5, 'deposit', 68768.0, 68768.0, '', '柜台存款', '2026-06-27 00:57:21');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (14, 1, 'deposit', 46542.0, 49152.0, '', '柜台存款', '2026-06-27 00:58:49');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (15, 3, 'deposit', 12345679802.0, 12345679802.0, '', '柜台存款', '2026-06-27 00:59:06');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (16, 1, 'transfer_out', 250.0, 48902.0, '6217004943586953763', '转账', '2026-06-27 00:59:57');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (17, 4, 'transfer_in', 250.0, 250.0, '6217009162472417792', '转账', '2026-06-27 00:59:57');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (18, 1, 'transfer_out', 8888.0, 40014.0, '6217004943586953763', 'Happy Birthday', '2026-06-27 01:02:44');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (19, 4, 'transfer_in', 8888.0, 9138.0, '6217009162472417792', 'Happy Birthday', '2026-06-27 01:02:44');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (20, 4, 'deposit', 888888888888.0, 888888898026.0, '', '柜台存款', '2026-06-27 01:04:54');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (21, 4, 'transfer_out', 666666.0, 888888231360.0, '6217009162472417792', 'sb', '2026-06-27 01:05:29');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (22, 1, 'transfer_in', 666666.0, 706680.0, '6217004943586953763', 'sb', '2026-06-27 01:05:29');
INSERT INTO transactions (id, account_id, type, amount, balance_after, related_account, description, created_at) VALUES (23, 1, 'deposit', 100.0, 706780.0, '', '柜台存款', '2026-06-27 09:10:36');

