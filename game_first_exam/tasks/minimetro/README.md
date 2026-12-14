# Mini Metro 评测与复跑

套件 `minimetro` v1.2.0 使用 Game Exam standard 协议。目标是在有限时间内用程序读取像素、拖拽线路、调配车辆并尽可能多地送达乘客。每个 Agent 与模型组合启动一个作业，每局独立编程和运行。没有跨局传递的控制器。

| 地图 v1 | 地形 | 隧道额度 | 种子 | 离线参考平均送达 |
|---|---|---:|---|---:|
| Classic | 无河流 | 无上限 | 0–9 | 18.9 |
| River | 单河 | 3 | 0–9 | 19.0 |
| Delta | 双河 | 4 | 0–9 | 19.2 |
| Lake | 湖泊 | 3 | 0–9 | 19.3 |

每图的 i01 对应种子 0，i10 对应种子 9。40 局均使用显式种子，便于逐局比较。该选择与上游训练脚本按随机流抽取评估局的流程不同。实例及参考动作随仓库公开，适合固定面板比较。正式发布时应注明公开种子及网络条件，防范按实例记忆答案。评测独立泛化能力时需另设未公布的留出集。

## 共享玩家手册

v1.1.0 为四张地图的 40 个任务增加同一份[英文玩家手册](../../benchmarks/minimetro/public/PLAYER_MANUAL.md)。每份题面保留目标、地图限制、必要的操作规则和客户端示例。Agent 可以在容器里执行 `grep -n '^## ' /app/PLAYER_MANUAL.md` 查看目录，或用 `cat /app/PLAYER_MANUAL.md` 阅读全文，无需联网。

手册第 2 节列出 192×108 输入网格上固定工具栏的点击位置。它们是所有玩家共有的界面控件，地图上的站点、乘客、线路和库存变化仍须从像素判断。规则来自固定版本的 [GAME_RULES.md](https://github.com/yanfengliu/python_mini_metro/blob/09ff4df952f41fffafee60363fab9d6e8ca9c6a5/GAME_RULES.md) 和玩家输入实现。操作说明仅涵盖当前玩家模式支持的功能。

手册由独立的 [minimetro-manual-files](../../images/minimetro-manual-files/FILES.json) 镜像提供。更新时只维护一份正文，随后更新镜像版本、哈希、40 个 main 镜像引用、套件版本和任务 DIGEST。v1.2.0 明确按松开位置触发的操作、终局画面、客户端错误和两种计时起点。原生环境、种子、观测、计分和墙钟均与 v1.0.0 一致。v1.0.0 无手册，v1.1.0 与 v1.2.0 使用不同题面和手册。不同任务摘要的成绩分开报告。

## 原生实现和边界

使用 [python_mini_metro 固定版本](https://github.com/yanfengliu/python_mini_metro/tree/09ff4df952f41fffafee60363fab9d6e8ca9c6a5) 的 PlayerPixelEnv。参见 [来源清单](../../benchmarks/minimetro/SOURCE.json)、[MIT 许可](../../benchmarks/minimetro/native/LICENSE) 和 [逐文件校验值](../../images/minimetro-files/FILES.json)。只复制玩家运行所需的原样 Python 文件。原生对照运行于 Python 3.13.5。任务沿用框架的 Python 3.12.10 基础镜像和相同版本的游戏依赖，另加图像和录像包。不同平台的渲染结果需重新验证。

- sim 每局只初始化一次。玩家看到带光标的 192×108 RGB PNG。鼠标和键盘经 `k x y` 传输。点击、拖拽、暂停和倍速沿用原生规则。每次被接受的新决策先处理输入，再推进至多六个 tick。观察和相同请求 ID 的重试不会推进。具体用法见 [任务说明](minimetro-classic-i01-standard/instruction.md)。
- main 提供公开客户端、玩家手册与通用依赖。原生引擎、实例、审计指纹和隐藏坐标都不经客户端返回。参考输入只供 oracle 使用。main 沿用公共网络策略，独立 verifier 禁网。录像按 6 fps 播放，不能从视频时长推算模拟时间。
- 两人等车达到 40 秒触发原生结束。36,000 次决策截断，同步触发时优先原生结束。每局 Agent 墙钟 600 秒。暂停仍消耗决策。main 为 1 CPU、1 GiB，sim 为 1 CPU、2 GiB。

## 计分和排名

每局按累计送达人数 deliveries 计分，购买线路只消费余额。每图取十局算术平均，总分取四图等权平均，等价于总送达量除以 40。总榜及各地图榜均降序，同分并列，下一名按人数顺延。success 表示至少送达一人，仅作诊断。

保留原生结束、达到上限、Agent 提前退出、墙钟耗尽的局数。后两者按封存时送达数计入预算内成绩。达到上限也保留已观察成绩。缺局、基础设施故障、重复任务、摘要变化或证据冲突均阻止出榜。按 Agent 和模型名去重。评测组织者应统一模型预算、网络、硬件和并发条件，保存原始任务副本、作业目录与对应代码版本。

在仓库根目录安装项目及 Harbor 0.23.0，使用启用 containerd 镜像存储的 Docker。外网构建需可访问依赖源。先列出任务，再用无模型对照验证。

```bash
harbor run --game-suite minimetro --standard --list
for agent in oracle nop; do
  harbor run --game-suite minimetro --standard -i minimetro-delta-i05-standard \
    -c "configs/harbor/$agent.json" --plugin game_harbor:GameRecords \
    --jobs-dir "$PWD/jobs" --job-name "metro-$agent" -y
done
python ci_checks/check-minimetro.py jobs/metro-oracle jobs/metro-nop
```

正式作业使用各自的单 Agent 配置，每任务一次尝试且禁用自动重试。[Mini Metro 的 Claude Code 配置](../../../configs/harbor/minimetro-claude-deepseek.json) 每局最多 200 轮，不设美元上限。通用 Claude 示例的 12 轮和费用限制不适用于该配置。Codex 配置沿用自身的工具设置，不限制回合数。两者均受 600 秒墙钟和游戏决策上限约束。请记录各 Agent 的工具和交互限制，分别配置模型服务的认证和地址。以下示例会调用模型并产生费用。用新作业名运行，保留 jobs/prepared 供检查锁文件。排名脚本重建 game-report，读取各局 final.json 独立复核，打印 JSON 并可新建 CSV。

```bash
harbor run --game-suite minimetro --standard \
  -c configs/harbor/codex-deepseek.json --plugin game_harbor:GameRecords \
  --jobs-dir "$PWD/jobs" --job-name metro-codex -y
harbor run --game-suite minimetro --standard \
  -c configs/harbor/minimetro-claude-deepseek.json --plugin game_harbor:GameRecords \
  --jobs-dir "$PWD/jobs" --job-name metro-claude -y
python scripts/rank_minimetro.py jobs/metro-codex jobs/metro-claude --csv jobs/metro.csv
```

## 原生回归

上游 demonstrator 只在离线生成参考动作时读取真值。先在三站间拖线，再配机车和车厢，随后等待至终局。回放程序只能调用 GameClient。40 局共 43,179 步、764 人，均值 19.1。该数据只用于验证引擎，不能作为视觉 Agent 实力或地图难度依据。

[原生摘要](../../tests/benchmarks/minimetro/native.json) 每行记录步数、送达数及轨迹 SHA-256。轨迹是紧凑 JSON 数组，首项为初始 CHW 像素字节的 SHA-256，第二项为逐步记录数组。每步依次记录整数动作三元组、CHW 像素哈希、浮点增量、结束和截断布尔值、模拟毫秒和累计送达。常规测试覆盖全部初始状态和每图一条完整轨迹。使用以下命令复查全部轨迹。

```bash
python ci_checks/check-games.py
docker build -f game_first_exam/tests/envs/minimetro.Dockerfile -t game-tests:minimetro .
docker run --rm -e MINIMETRO_FULL=1 -v "$PWD:/repo:ro" game-tests:minimetro bash game_first_exam/tests/run.sh minimetro
```
