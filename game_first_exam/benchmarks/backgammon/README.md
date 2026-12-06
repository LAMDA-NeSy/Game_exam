# Backgammon

`backgammon` 使用经典双陆棋和原生 `winloss_scoring`。`opening`、`classic` 和 `search` 依次控制席位 0、1、0，开局和后续掷骰由冻结种子驱动。原生 500 回合上限、双骰和过牌规则保留。

OpenSpiel 2.0.2 的 Hyper-backgammon 会在收完 3 枚棋子时终止，但该版本原生 `Returns()` 仍要求收完 15 枚才记胜，因此三个任务都使用经典设置。数据、网络和录像约定见 [OpenSpiel 接入](../open_spiel/README.md)。
