# TabletopGames

| 套件 | 任务族 | 玩家数 | 每名对手的 MCTS 迭代数 |
|---|---|---|---|
| `sushi-go` | `duel` · `draft` · `full-table` | 2 / 3 / 5 | 128 / 384 / 768 |
| `colt-express` | `duel` · `heist` · `crowded-train` | 2 / 4 / 6 | 96 / 768 / 512 |
| `lawn-and-order` | `duel` · `neighborhood` · `full-committee` | 2 / 4 / 6 | 128 / 384 / 768 |

三个 benchmark 独立注册。`tabletopgames` 选择全部九项，`GameRecords` 分游戏报告。难度条件包括玩家人数、原生开局与对手搜索量。从 `tabletopgames` 套件 v0.3.0 起，Lawn and Order 三档的墙钟预算为 1,800 秒，Sushi Go! 和 Colt Express 各档为 600 秒。

```bash
harbor run --game-suite tabletopgames --standard --list
harbor run --game-suite tabletopgames --standard -c configs/harbor/oracle.json \
  --plugin game_harbor:GameRecords --plugin game_spectator:GameSpectator \
  --job-name tabletopgames-oracle
```

接入试测使用 `configs/harbor/codex-deepseek-high.json`。任务默认使用空网络白名单，试测配置只开放 `api.deepseek.com`，关闭 Codex 网页搜索和连接器。后续评测可以使用其他 Harbor 原生 agent 和模型，并在运行配置中声明模型 API。

## 原生引擎与观测

Java 21 执行 TAG 的 `Game.run()`。原生引擎负责发牌、对手和并行行动、游戏状态推进以及胜负结算。评估席位通过 Java 私有管道等待一个动作，Python adapter 从当前原生合法动作列表接受字符串 ID。每次调用推进至下一次评估席位的决策点或原生终局。启动时固定 TAG 对局和隐藏信息重采样的种子，每位对手使用独立种子和固定迭代数的原生 Information Set MCTS，搜索 rollout 限制为 40。

Agent 接收原生席位可见状态的结构化投影。序列化时逐字段选择可见信息，Colt Express 额外过滤被原生观测重采样的隐藏队列项和战利品价值，Lawn and Order 只传递可读的内幕线索。完整历史、未来牌序和其他席位的未揭示选择留在可信模拟器内。`initial_state_sha256` 绑定初始可见状态，实例摘要另行绑定种子与参数。

合法动作和终局来自 TAG。步骤的回报为 0，原生终局当步给出评估席位的结果值 `+1 / 0 / −1`。主评分为原生 `WIN_GAME` 得 1，其余得 0。终局原生分数、各席位结果、轮次与 tick 在可信记录中保留。每个实例有一段由原生搜索策略生成的参考胜局，用来检查可重放性。

## 引擎来源与可视化

模拟器构建下载经过 SHA-256 校验的 TAG 源码归档，固定上游提交 `d2d644844e130574863af466473e6a93d52530c3`。镜像保留上游 MIT 许可证。游戏与图像由该固定源码提供。 [上游源码与许可证](https://github.com/GAIGResearch/TabletopGames/tree/d2d644844e130574863af466473e6a93d52530c3)

隔离模拟器使用 TAG 自带 Swing 界面，从评估席位视角记录画面。每次评估席位决策时拍摄一帧，终局追加一帧。录像使用固定画面尺寸，TAG 界面通知通过其非阻塞消息接口处理。`replay.mp4` 和 `replay.last.png` 随可信游戏记录收集，`GameSpectator` 额外导出 `live/<trial>.png`。模型通过文本客户端操作。

## 本地验证与难度试测

Harbor oracle 在九个任务均达到原生胜利，九段 MP4 通过完整解码。三个 `duel` 的 `nop` 对照均得到有效 0 分。固定 Java 环境的回归还检查了初始指纹、非法动作、回报、终局、图像尺寸和未完成局评分。

接入试跑中，`deepseek-flash` high 使用 600 秒预算，每档各跑一局，共 0 胜。Sushi Go! 和 Colt Express 的六局均在原生终局落败。Lawn and Order 三局分别在提交 51、54、70 步后触发 Harbor 截止时间。Colt Express 的旧 `heist-i01` 配置四局全胜，`heist-i02` 将每位对手的搜索次数由 256 提高至 768，试跑一局落败。每档一局的样本量有限，无法稳定估计胜率。
