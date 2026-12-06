# OpenSpiel 接入

三个游戏各自注册 benchmark 和套件。`open-spiel` 同时选择九个任务，`GameRecords` 按 benchmark 分组。

| 套件 | 任务 | 对手搜索参数 |
|---|---|---|
| `oware` | `compact`、`standard`、`search` | Alpha-beta 搜索 4、9、10 层 |
| `dots-and-boxes` | `small`、`rectangle`、`square` | 搜索 13、6、7 条边，棋盘分别为 2×3、2×4、3×3 |
| `backgammon` | `opening`、`classic`、`search` | 对前 3、6、8 个候选走法搜索一轮回应 |

## 运行

```bash
harbor run --game-suite open-spiel --standard --list
harbor run --game-suite open-spiel --standard -c configs/harbor/oracle.json \
  --plugin game_harbor:GameRecords \
  --job-name open-spiel-oracle
```

接入校准使用 `configs/harbor/codex-deepseek-high.json`。该配置为当次运行放行 DeepSeek API，并关闭 Codex 搜索和连接器。冻结任务默认白名单为空，正式评测可用 `--allow-agent-host` 或 agent profile 的 `extra_allowed_hosts` 放行所选模型的 API。Verifier 离线。

## 程序锦标赛

每款游戏有三个公开练习例子。Harbor 给参赛模型相同的编程时间，模型可以在容器里用 OpenSpiel 2.0.2 调试 `/app/output/controller.py`。默认编程预算为 1800 秒，可用 `--author-seconds` 为整场锦标赛统一设置。正式对局只执行冻结后的 Python 程序，使用 1 CPU、1 GiB 的离线容器。决策时间默认 10 秒，可用 `--move-seconds` 统一设置。首步包含控制器初始化。

每对程序按固定赛程换边比赛。播棋和点格棋各取三个合法开局，双陆棋取三个掷骰种子。赛程在编程开始前固定，只有裁判读取正式种子和开局。换边两局使用相同的种子，实际骰序在每次原生掷骰节点推进。原生胜局得 1 分，平局各得 0.5 分。控制器给出非法动作、崩溃或决策超时时，该席位判负。各游戏单独排名，同分并列。

在仓库根目录安装 Harbor 及 OpenSpiel 依赖，并启动 Docker。宿主机需安装 DejaVu Sans Mono 字体以生成棋盘录像。`--model` 可重复传入不同模型的 Harbor 配置，也可用 `--entry NAME=/path/to/controller.py` 提交已冻结的程序。编程容器只放行配置中 `extra_allowed_hosts` 指定的模型 API。以下用 Harbor 参考程序验证编程、冻结和对局全流程。

```bash
python -m pip install -e . -r game_first_exam/benchmarks/open_spiel/requirements.txt
python game_first_exam/benchmarks/open_spiel/league.py oware \
  --model A=configs/harbor/oracle.json --model B=configs/harbor/oracle.json \
  --output /tmp/opencode/oware-league
```

输出目录必须是仓库外的新目录。`league-report.json` 保存排名、逐局积分和判负原因。`schedule.json` 和 `provenance.json` 保存赛程、控制器摘要及 Harbor 记录的位置。每场对局保留动作轨迹和棋盘录像。正式对局的程序可以用 `history` 和 `parameters` 在本地重建公开局面。

编程和决策时限目前是全场统一的试运行设置。正式比较前，应给同一模型多次编程试跑，并用有代表性的控制器检查每步耗时，确认两项预算都留有充分余量。

## 难度校准

`0.1.0` 和 `0.2.0` 各用 `deepseek-flash` high 试跑九局，模型分别赢了 8 局和 9 局。`0.3.0` 为三个游戏配置了专用的搜索对手。九个新配置均有参考胜局，并在各自的离线对照中拦住了通用 MCTS 对手。各版任务的 ID 和摘要独立。

`0.3.0` 试跑九局，模型赢了五局。`0.4.0` 调整了模型获胜的五档，并将九档的 agent 墙钟预算设为 90 秒。两轮共 18 局有效，模型赢了 6 局。`0.5.0` 调整了点格棋入门档的搜索深度、双陆棋入门档的搜索范围和掷骰种子，以及播棋高阶档的受评席位，沿用 90 秒预算。

`0.5.0` 用 `deepseek-flash` high 在每档试跑两次。下表为胜局数／有效局数，粗体表示观测胜率超过目标。

| 套件 | 入门（低于 60%） | 中阶（低于 30%） | 高阶（低于 30%） |
|---|---|---|---|
| `oware` | `compact` 1/2 | `standard` **1/2** | `search` 0/2 |
| `dots-and-boxes` | `small` **2/2** | `rectangle` 0/2 | `square` 0/2 |
| `backgammon` | `opening` 0/2 | `classic` **1/2** | `search` **1/2** |

18 局中有 12 局触发 Harbor 的 agent 截止时间，其中 2 局在截止前已获胜，2 局未提交动作。参考解全数获胜，九段录像均通过解码检查。套件仍处于开发阶段，逐档胜率需要更多样本。Harbor 的试跑记录未提供费用。

`0.6.0` 提高了四档的搜索强度，在相同 90 秒预算下每档试跑四局。36 局均有效，模型获胜 7 局。23 局触发截止，其中 8 局未提交动作。

| 套件 | 入门（低于 60%） | 中阶（低于 30%） | 高阶（低于 30%） |
|---|---|---|---|
| `oware` | `compact` 1/4 | `standard` 0/4 | `search` 0/4 |
| `dots-and-boxes` | `small` **3/4** | `rectangle` 0/4 | `square` 0/4 |
| `backgammon` | `opening` 2/4 | `classic` 0/4 | `search` 1/4 |

`0.7.0` 将 `dots-and-boxes/small` 的搜索深度从 9 增至 13。该档复测 4 局，2 胜、1 负、1 超时，观测胜率为 50%。其余八项的实例、提示词、agent 配置及对手实现与 `0.6.0` 一致，沿用上表的试测证据。这组胜率同时受对手强度和 90 秒预算影响。

`0.7.0` 的九局 Harbor 参考解均获胜，九段录像均通过解码检查，并导出了九张观战图。

`0.8.0` 将三个游戏各档的时间预算统一恢复到 600 秒。`deepseek-flash` high 每档重测两局，共 18 局有效，17 局达到原生终局，1 局在提交 26 次动作后超时。下表为胜局数／有效局数，粗体表示观测胜率达到或超过目标上限。

| 套件 | 入门（低于 60%） | 中阶（低于 30%） | 高阶（低于 30%） |
|---|---|---|---|
| `oware` | `compact` 0/2 | `standard` 0/2 | `search` **1/2** |
| `dots-and-boxes` | `small` **2/2** | `rectangle` **1/2** | `square` **2/2** |
| `backgammon` | `opening` 0/2 | `classic` 0/2 | `search` **2/2** |

8 场模型胜局均无被拒绝的动作。Harbor `agent_execution` 记录的胜局耗时为 62.3–369.6 秒，7 场超过了原先的 90 秒上限。最慢胜局仍有约 230 秒余量。九局参考解均通过 Harbor 隔离评分，九段录像均通过解码检查。

本套件以 600 秒作为各档共同的校准基线，按棋盘、开局、席位和对手调整难度。只有在同一模型、同一配置下取得多次低失误的成功记录，并为正常的模型调用和工具执行波动留出充分余量，才可以缩短预算。两局样本用于筛选任务，难度分档和目标胜率仍待校准。

另一个 `0.8.0` 批次在同一 600 秒预算下各跑一局，九局均达到原生终局。模型赢了 Oware 中阶、点格棋入门、双陆棋中阶和高阶，耗时分别为 227.2、63.1、290.8 和 421.2 秒，均无被拒绝的动作。该批次最慢胜局还剩 178.8 秒，五局落败均发生在正常终局。

## 原生接口和取证

模拟器安装 OpenSpiel 2.0.2 的公开 PyPI wheel，许可证为 Apache-2.0。上游 `v2.0.2` 对应 `d7c4fc2dac825cb34b50131042a151b43c12edc5`。[上游版本](https://github.com/google-deepmind/open_spiel/tree/v2.0.2) · [PyPI](https://pypi.org/project/open-spiel/2.0.2/)

游戏规则、动作、棋盘观测、回报和终局由 `pyspiel.State` 决定。每次调用提交受评席位的一次合法动作。模拟器执行原生骰子节点和对手回合，直到轮到受评席位或原生终局。对手使用固定搜索参数，平分候选时按确定顺序选择。Backgammon 用独立的 `random.Random(instance.seed)` 按引擎声明的概率采样掷骰。

Agent 看见原生棋盘文本、合法动作的 ID 与标签，以及终局胜负。固定随机状态、对手配置和参考解留在隔离环境。可信模拟器每个 agent 决策点将原生棋盘文本渲染成审计画面，保存 `replay.mp4`、`replay.last.png`、`episode.jsonl` 和 `final.json`。独立 verifier 校验终局标志和双席位回报。原生胜利计 1 分，和棋、负局和提前结束计 0 分。

同一实例的 `solution/actions.json` 包含可复现的参考胜局。参考胜局用于回归，不代表模型强度。当前各档仅冻结一个种子和席位。
