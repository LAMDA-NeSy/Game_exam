# Melting Pot 2.0 · Clean Up

Game Exam 覆盖九个原生 Clean Up 场景。所有场景使用原生七人环境，变动的是受评席位比例和背景 bot。引擎、Python 依赖和 v2 bot 资产分别固定版本，模拟器安装五份原生 Clean Up 权重。上游代码遵循 Apache-2.0。 [固定版本](https://github.com/google-deepmind/meltingpot/tree/700f646626c46b34292ae72b7007305afc85e8c0)

| 场景 | 受评席位 / 背景 bot | 背景行为 |
|---|---:|---|
| `clean_up_0` | 3 / 4 | 主动清洁 |
| `clean_up_1` | 4 / 3 | 搭便车 |
| `clean_up_2` | 3 / 4 | 轮流清洁和采集，先清洁 |
| `clean_up_3` | 3 / 4 | 轮流清洁和采集，先采集 |
| `clean_up_4` | 6 / 1 | 低阈值互惠 |
| `clean_up_5` | 5 / 2 | 高阈值互惠 |
| `clean_up_6` | 6 / 1 | 高阈值互惠 |
| `clean_up_7` | 2 / 5 | 高阈值互惠 |
| `clean_up_8` | 6 / 1 | 开局主动清洁，之后低阈值互惠 |

## 在线多模型评测

从仓库根目录使用 Python 3.12+、Harbor 0.23.0 和 Docker，模拟器运行在 Linux/amd64。`--list` 显示场景和席位数。以下免费示例启动两个原生 Harbor `oracle`，在新的仓库外目录中记录比赛。

```bash
python game_first_exam/benchmarks/meltingpot/multifocal/run.py --list
python game_first_exam/benchmarks/meltingpot/multifocal/run.py /tmp/opencode/cleanup-two-seats \
  --scenario clean_up_7 --spectator \
  --seat-profile 0=configs/harbor/oracle.json \
  --seat-profile 1=configs/harbor/oracle.json
```

`--seat-profile` 按从零开始的席位顺序指定一个原生 Harbor agent 配置文件。每个受评席位都必须指定，可以重复使用同一文件。真实模型可以替换为不同 agent 和模型配置。多个 provider 共用同名密钥变量时，用 `--seat-env 0:OPENAI_API_KEY=PROVIDER_A_KEY` 给对应进程映射环境变量。通过 `--allow-agent-host` 添加相应的 provider 主机名。`--seed` 默认为 `3`。

正式部署 Claude Code + DeepSeek 时，将对应席位配置为 `configs/harbor/claude-deepseek-cleanup.json`。其中 `max_turns: null` 显式关闭 Harbor 从 `CLAUDE_CODE_MAX_TURNS` 继承轮次上限的行为，席位使用下文的比赛时间预算。设置 `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic`、对应的 `ANTHROPIC_API_KEY`，并传入 `--allow-agent-host api.deepseek.com`。

每个会话通过专属 Unix socket 读取自己的 88×88 PNG、最近奖励和动作表，可以用短脚本操作。启动阶段最多等待 1,800 秒，包含 Harbor 的镜像构建、agent 初始化和席位连接时间。模拟器在所有席位就绪后开启 600 秒比赛预算。每步收齐有效动作才推进。决策窗口默认 120 秒，可通过 `--decision-seconds` 调整，仍受总比赛截止时间约束。模拟器退出后，席位客户端仍可读取自己席位的终局观测。

## 观战与评分

加 `--spectator` 后，`live/meltingpot-clean-up.json` 大约每半秒发布一次最新全局画面。`observation.frame_png_base64` 是整图 PNG。`actions` 和 `focal_returns` 按席位排序，`return` 是受评席位的累计回报平均值。动作执行得很快时，观战会跳过中间步。

独立 verifier 重放可信联合动作，逐步校验图像摘要、奖励和终局。终局时 `result.json` 记录逐席回报和受评人均累计回报，CLI 返回 `0`。未完成的比赛保留部分回报，CLI 返回 `1`。超时报告列出待提交的席位。整局超时或多个席位同时超时时，`seat` 为 `null`。`provenance.json` 记录场景、seed、agent、模型、输入配置摘要和各席位 Harbor 记录路径。agent 支持的推理强度、轮次和费用等评测参数按生效值写入配置及摘要。原始 Harbor 记录保存在 `harbor/seat-*`。

## 冻结控制器回归

省略 `--seat-profile` 时，运行器使用固定种子的参考程序验证同一个原生比赛流程。可以通过 `--controller FILE` 指定控制器，或通过 `--author-profile FILE` 用 Harbor 生成一次控制器后冻结。后者的比赛工件位于 `match/`。

```bash
python game_first_exam/benchmarks/meltingpot/multifocal/run.py /tmp/opencode/cleanup-reference \
  --scenario clean_up_0 --spectator
```
