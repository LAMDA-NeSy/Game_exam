# GameBench 接入

这里接入论文配套的 [GameBench](https://github.com/Joshuaclymer/GameBench) 中两款棋类游戏，每款注册为独立 benchmark。上游研究让对话式 LLM 选择每个动作，再用原生胜负比较代理。此处用 Harbor 的 coding agent 控制一个席位，对战固定搜索策略。原生胜利计 1，其他结果计 0，两个 benchmark 各自汇总。详见 [GameBench 论文](https://arxiv.org/abs/2406.06613)。

```bash
harbor run --game-suite gamebench --standard --list
harbor run --game-suite gamebench --standard -c configs/harbor/oracle.json \
  --plugin game_harbor:GameRecords --plugin game_spectator:GameSpectator \
  --job-name gamebench-oracle
```

各任务统一使用 600 秒墙钟预算。默认禁止 agent 出网，校准配置 `configs/harbor/codex-deepseek-high.json` 只放行 DeepSeek API 并关闭 Codex 网页搜索和连接器。每局只运行一个不可重置的实例。使用 `GameRecords` 复测时，为每次运行指定独立的 `--job-name`。

可信 sim 保留 `episode.jsonl`、`final.json` 和 `replay.mp4`。`GameSpectator` 将最新棋盘导出到 job 的 `live/` 目录。文本输入与录像都来自同一局，但录像只提供给评测者。

## 难度校准

最终采用的任务配置用 `deepseek-flash` high 各试跑四局，胜局数如下。

| Benchmark | 入门配置 | 进阶配置 A | 进阶配置 B |
|---|---:|---:|---:|
| Santorini | `towers` 2/4 | `counterplay` 0/4 | `lookahead` 1/4 |
| Hive | `surround` 1/4 | `defense` 1/4 | `planning` 0/4 |

入门配置的观测胜率低于 60%，进阶配置低于 30%。Santorini 的两种进阶配置同时改变了搜索预算和随机种子，观测胜率相差一局，难度顺序待验证。24 局中有 20 局达到原生终局，3 局触发 Harbor 截止时间，所有对局均提交了动作。

## 上游来源

上游源码固定在 `2968355fcf3d9a0870e4ff9f53f201ca404c3415`。`native/` 仅包含所用引擎与 MIT 许可证。为支持 Python 3.12+，游戏类的 `Rules` 默认值改为工厂函数。Hive 原生 Matplotlib 渲染写入内存，画面布局和标记沿用上游。Santorini 的棋盘引擎来自 Apache-2.0 的 `santorinai==1.3.3`。
