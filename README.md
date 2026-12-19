# LedgerLens

LedgerLens is a long-context ledger intelligence prototype built with SubQ Savant for the Contextmaxxing Competition.

## The problem

Reconciling a ledger is rarely about one transaction. The answer usually depends on entries scattered across months of statements, invoices, receipts, and notes — exactly the evidence that chunking and retrieval tend to split apart.

## How it uses Savant

LedgerLens puts the whole evidence pack into a single Savant request: the full transaction ledger, supporting invoices and receipts, account notes, and the reconciliation rules. With everything in one long context, Savant can:

- trace a balance change back to the entries that caused it;
- match payments to invoices across distant parts of the ledger;
- flag duplicates, missing counterparts, and amount mismatches;
- explain each finding with the specific entries it relied on, instead of a bare score.

No chunking, no embedding index, no hoping the right fragment was retrieved — the model sees the ledger the way an auditor would: all at once.

## Demo walkthrough

1. Export a ledger (CSV/JSONL) plus its invoices, receipts, and notes.
2. Ask one question, e.g. "Which payments have no matching invoice, and which entries explain the March balance gap?"
3. LedgerLens sends the complete pack to Savant in one request and returns a cited reconciliation report: matched pairs, anomalies, and the entry-level evidence for each conclusion.

## Why long context matters

A short-context model must guess which fragments to retrieve before it can reason. LedgerLens skips that guesswork: cross-references between the first and last entry of a year-long ledger stay visible in a single pass, so reconciliation becomes a reasoning task instead of a search task.

Built with @subquadratic Savant. #BuiltWithSavant #contest

## 补仓 Boost：现在就能跑的原型

仓库不再只有概念说明。`ledgerlens.py` 是零依赖（仅 Python 3.10+ 标准库）的确定性预检层：先用脚本证明算术事实，再把带行号引用的异常包交给 SubQ Savant 解释原因，避免长上下文浪费在重复算账上。

### 快速上手

```bash
python ledgerlens.py examples/ledger.csv examples/statement.csv \
  --out report.md --prompt savant-prompt.md
python -m unittest discover -s tests -v
```

- `report.md`：对账报告，每条发现都带 `[ledger:行号]` / `[statement:行号]` 引用。
- `savant-prompt.md`：可直接粘贴进 Savant 的自包含提示包，含已证明的检查结果、被标记行及其前后文，并要求模型逐条引用行号、给出严重程度与下一步动作，证据不足时明说而不是编造交易。

### 示例数据里预埋了什么

`examples/` 是一对合成数据（非真实财务数据），故意各埋一处异常，方便评委一眼验证：

| 异常 | 位置 | 说明 |
| --- | --- | --- |
| 重复记账 | `[ledger:4]` 与 `[ledger:5]` | Cloud hosting -89.00 记了两次，对账单只有一次 |
| 金额不一致 | `[ledger:7]` 1750.00 vs `[statement:6]` 1575.00 | Client B invoice 1051，疑似数字错位 |
| 缺失对应项 | `[statement:8]` | Unknown charge -49.99 在账本中无对应记录 |

其余 5 笔精确匹配。CSV 格式为 `date,description,amount[,balance]`，金额支持 `-1200.00`、`$1,200.00`、`(1,200.00)` 三种写法；带 `balance` 列时还会检查余额滚动是否断裂。

### 两层架构

1. **确定性层（本仓库代码）**：精确匹配、重复检测、金额不一致配对、缺失对应项、余额断裂检查。结果可复现、可测试，GitHub Actions 在每次 push 时自动跑单元测试并冒烟运行示例。
2. **推理层（SubQ Savant）**：拿着整包证据做长上下文推理——追溯余额变化、跨月匹配付款与发票、解释每条异常最可能的原因。

### 状态与下一步

- 已完成：确定性预检 CLI、示例数据、单元测试、CI、Savant 提示包导出。
- 下一步：接入 Savant 后把 `savant-prompt.md` 的手工粘贴换成一次请求，并补一份真实长账本的演示输出（脱敏后）。
