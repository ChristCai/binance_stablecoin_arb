# Binance 稳定币套利项目（USDT / USDC）

> 目标：研究并实现一个 **可审慎上线** 的 Python 套利程序原型。  
> 当前阶段：**可行性分析 + 可运行框架（默认仅模拟，不实盘下单）**。

## 目录结构

- `feasibility_report_zh.md`：可行性研究（手续费、价差、风险、合规）
- `architecture.md`：系统设计与执行流程
- `requirements.txt`：依赖
- `.env.example`：环境变量模板
- `src/`
  - `config.py`：配置读取
  - `binance_client.py`：Binance REST 客户端（公有/签名）
  - `strategy.py`：套利信号与预期收益计算
  - `bot.py`：主循环（监控 -> 评估 -> 执行/模拟）

## 快速开始

1. 创建虚拟环境并安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. 配置环境变量

```bash
cp .env.example .env
# 填入你的 API KEY/SECRET，默认 DRY_RUN=true
```

3. 运行（默认模拟）

```bash
python -m src.bot
```

## 重要提示

1. **Binance Convert API 文档明确写了：不适用于价格套利/价格利用等用途**，并保留随时限制或终止连接的权利。  
2. “0 手续费”并不等于“无风险”：你仍会承受点差、滑点、延迟、成交不确定性、风控/限频、规则变更等风险。  
3. 代码默认 `DRY_RUN=true`，请先跑纸面交易与日志验证，再考虑极小资金灰度。
