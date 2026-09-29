# NewGA-2：统计评分与缓存搜索

## 在其他电脑复现

需要Python 3.10+与NumPy。以下命令在仓库根目录执行。仓库不新增发布原始语料或抽样窗口；历史已跟踪语料保持原状。若没有原实验源数据，可按sample_bank_config.json字段格式准备自己的JSONL，所得结果不能声称复现原分数。

    python -m pip install -r research/NewGA/requirements.txt
    python build_unbiased_sample_bank.py --config sample_bank_config.json --data-dir . --output research/NewGA/v1/data/sample-bank-64.npz --window 64 --train-windows 8192 --validation-windows 4096 --test-windows 4096 --seed 20260928
    python research/NewGA/v2/test_v2.py
    python research/NewGA/v2/launch.py --hours 8 --workers 4

v2使用相对路径查找缓存。没有本机v1断点时，仍可使用随库43个历史种子及新穷举结果启动。结果快照的sample-manifest.json保留源数据规模与缓存指纹；由于不发布抽样窗口，未取得相同源数据不能逐位复现原结果。

下文保留原实验机运行说明和路径。run.cmd仍作为原实验机的便捷入口；跨机器推荐上面的python命令。



已实现可运行版本。模型定义与NewGA-1相同：电脑八指、三点圆弧、个人熟练度、字母流、原样本和权重。原始语料与v1结果不修改。它加速同一评分，不宣称新的人体正确性或实打提速。

## 运行

PowerShell命令：

    & 'D:\OneDrive\Project\Cyletix-Keyboard\research\NewGA\v2\run.cmd' --hours 8 --workers 4

默认先完成H≤4确定性穷举，再将剩余时间交给启发式搜索。已完成的穷举会跳过；两个阶段各有断点。当前已经完成两组H≤4枚举，后续默认运行会直接进入搜索。hours是本次时间预算；初始化、导出和收尾会使墙钟时间略超出。穷举单进程，workers只控制启发式阶段。

按一次Ctrl+C，等待当前阶段正常保存并结束。重新执行相同命令续跑。v1若仍在跑，可先正常停止以释放CPU；v2不会停止或写入v1进程。

结果统一在research/NewGA/v2/runs/default：
- exact/REPORT.md：小预算穷举冠军；checkpoint.json内complete为true才证明完成全部枚举。
- search/REPORT.md：验证集选出的候选与测试分项。
- search/PROGRESS.md：运行中的训练报告，每10分钟更新。
- search/improvements.jsonl：实时冠军布局及指标，终端也显示。
- search/checkpoint.json：启发式断点，每30秒保存。
- search/imported-seeds.json：首次启动导入的候选快照，全部重新评分。

## 算法文件

- model.py：单字母/相邻转移统计、逐指转移缓存、逐指移动贡献缓存。
- reference_model.py：冻结的v1逐字符评分器，作为独立复核基准。
- search.py：多起点遗传、64步局部交换改进、权重轮换与自适应任务分配。
- exact.py：无重复枚举指定汉明预算内所有布局。
- launch.py、run.cmd：先穷举后搜索的统一入口。
- test_v2.py、VALIDATION.json：等价性、枚举覆盖与性能验证。

## 加速的准确含义

单字母频率计算静态触及、熟练度成本和负荷；相邻矩阵计算同指跨键、同手连续和重复键。矩阵按原窗口、预热及语料权重统计。

每根手指的字母集合决定一张过滤后的转移表，含从初始home出发的特殊状态。中间夹杂其他手指输入时仍保留本指上次位置。转移表按字母集合缓存；移动贡献按手指、集合及字母位置缓存。交换只使受影响手指的移动贡献失效，其余直接复用。单字母与30×30相邻项仍整体进行小矩阵计算，不声称所有分项都使用了常数时间增量公式。

每个评分器最多缓存4096个字母集合和16384个逐指位置组合，LRU淘汰。每个进程独立缓存。每任务内对完整布局去重；没有全局永久去重保证。

主进程对工作进程提交的候选使用旧逐字符评分复核。首次缓存未命中仍需扫描样本，热缓存基准不是端到端加速承诺。

## 搜索与数据

继承43个历史桌面布局、首次启动时v1默认断点候选、当前输出目录下的穷举冠军。只继承排列，全部重新评分。初始化后不会持续导入正在变化的v1结果。

逗号、句号、斜杠固定；分号原位与P位分别搜索。汉明预算为2/3/4/5/6/7/8/9/10/11/12/14/16/20/26/27；原位组H27与H26空间相同，P组H27补足完全换位空间。

任务有20%按顺序覆盖各档，80%按近期每次评价的默认分改善随机分配，设最低权重。每任务轮换目标偏重。小预算档仍保留在调度中作搜索对照，但其全局最优判断只来自枚举。训练默认冠军保留，有限Pareto档案最多12个候选。最终由validation选型、test报告，不承诺各分项或测试值单调。

复用../v1/data/sample-bank-64.npz，每语料固定256训练窗口，共512段、24576个计分字符位置；validation/test各每语料4096段。采样种子固定20260928，--seed只改变搜索随机性。中文79%英文21%不是实测聊天比例。符号、空格、Shift仍不计入字母评分。

## 独立重复与更大穷举

独立随机搜索使用新目录：

    & 'D:\OneDrive\Project\Cyletix-Keyboard\research\NewGA\v2\run.cmd' --hours 8 --workers 4 --skip-exact --seed 20260929 --output 'D:\OneDrive\Project\Cyletix-Keyboard\research\NewGA\v2\runs\repeat-02'

若要枚举到5键，使用另一个目录：

    & 'D:\OneDrive\Project\Cyletix-Keyboard\research\NewGA\v2\run.cmd' --hours 8 --workers 4 --exact-h 5 --output 'D:\OneDrive\Project\Cyletix-Keyboard\research\NewGA\v2\runs\exact-5'

先枚举再用剩余时间搜索；时间到时若未枚举完会保存，下次相同命令继续。未完成时不得称全局最优。修改代码、配置或样本后也应使用新输出目录，不能强行复用不匹配断点。

## 已完成验证

500组跨预算、符号组、窗口边界的评分对照，最大绝对误差1.78e-15；另检查重复键、跨指间隔和缓存淘汰。验证H≤4无重复枚举完整数量：分号原位140076、P位926。实际默认目录也已完成两组枚举。

400个相同布局的单进程基准：旧评分0.943秒，新评分首次0.346秒、热缓存0.034秒，约2.72倍和28.14倍。仅为评分内核实测，不代表整晚搜索提速；机器并行负载影响测量。

统计压缩没有解决训练样本代表性、个人几何假设和真实输入动作缺失。穷举最优仅指固定训练数据、约束及目标下的最优。