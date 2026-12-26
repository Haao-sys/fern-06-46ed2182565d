# FERN 06　蕨间咖啡

![窗边望向吧台](views/01.png)

这件静态咖啡店内景可以直接作为参考工程。先把 `Fern06.blend` 复制到空目录，使用 Blender 4.5 LTS 打开。文件的单位为米，默认渲染器是 Cycles。按小键盘 0 看欢迎视角，F12 出图。无需安装插件、载入外部资源或启用自动执行。

## 先看哪些地方

| 相机 | 检查位置 | 图像 |
| --- | --- | --- |
| 01 Welcome | 入口视角，木格栅与拱龛 | [01](views/01.png) |
| 02 Banquette | 靠墙卡座、挂画、远处吧台与散座 | [02](views/02.png) |
| 03 Morning table | 盘中羊角包、拉花、刊物与石材 | [03](views/03.png) |
| 04 Counter | 正立面的木饰条、黄铜脚踏、备餐区 | [04](views/04.png) |
| 05 Groupheads | 压力表、冲煮头、旋钮、沥水盘与蒸汽管 | [05](views/05.png) |
| 06 West windows | 工程内附的检查视角，可查看庭院和临街门扇 | 用 F12 自行渲染 |

用大纲视图选相机，鼠标移入 3D 视口后按 Ctrl + 小键盘 0 切换。若要查看编辑控制或轮廓，可用 Shift + Alt + Z 或视口右上角的叠加显示按钮开启叠加显示，再用数字键盘小数点聚焦所选对象。主视口的实体色仅用于定位，程序材质请在渲染视图看。

11 个集合依次为建筑与地面、门窗与庭院、吧台、拱龛与砖作、座椅、咖啡设备、器物与食品、植物、照明、字标与挂画、相机。柜体拱门和杯具是独立网格，菜单和字标保留字体，椅背与曲形管路保留曲线。石材与木纹节点可按实际尺寸调整。场景没有动画、骨架、动态模拟、几何节点、链接库、外部字体或贴图。无需缓存与视频。

## 可直接给答题者的任务

给一份 `Fern06.blend` 的副本。调整服务台正面的等距木饰条，数量从 83 改为 69。保持首尾外沿各自的世界 X 坐标不变，允许误差 0.1 mm。不得更改单根尺寸、原始倒角、物体变换、左右回边或台面。保留可编辑阵列，视口与渲染均有效。以单个 `candidate.blend` 交卷。

## 仅给评测者的参考

1. 在 `Counter - assembly` 下找到 `Counter Flutes`。源网格为 8 个顶点，修改器从上到下是 BEVEL、WEIGHTED_NORMAL、ARRAY。检查阵列 `Vertical rhythm` 使用固定计数和单一恒定偏移。初始中心距 57.6 mm，82 个间隔合计 4723.2 mm。
2. 将计数改为 69，在 X 恒定偏移框输入 `4.7232/68` 米。保留 Y 和 Z 为 0，关闭相对偏移和物体偏移。原中心跨度除以 68 个新间隔，约为 69.458824 mm。
3. 在几何求值后，左右外沿分别为 −2.8425 m、1.9197 m，总宽 4.7622 m。只改计数会使右侧偏移 806.4 mm。正确结果中两端都应通过。顶部石板保持 4.99 × 0.957 × 0.074 m，两侧各 14 根回边，间距 57 mm。
4. 要检查其他层级，可另开原件，将 `Street entry / swing` 绕 Z 轴旋转 70°。玻璃中心相对铰点的 XY 应为约 (161.947, 444.944) mm，邻窗保持静止。
5. 评分建议为阵列数量、间距与方向 30 分，外沿实测 30 分，原生堆栈与变换 25 分，台面和回边 15 分。四项全通过方可判定符合本题。另需人工确认画面中无重叠替身或其他无关改动。程序只对上述具名结构负责。

## 复现记录

工作目录设为本文件所在目录。在全新进程中运行以下命令。仅对已获信任的本地场景执行检查。以下 `blender` 可替换为已安装的可执行文件路径。检查通过会打印 PASS，未通过会报告失败并返回非零。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python check_scene.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python score_edit.py -- --selftest
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python score_edit.py -- candidate.blend
```

第三行仅在有答卷时使用。实测用 Windows x64、CPython 3.11、官方 bpy 4.5.18 LTS，分别执行 `python check_scene.py` 与 `python score_edit.py --selftest`。脚本以禁自动执行模式载入文件。第一项在内存中做两处编辑并复位。第二项用六种状态检验评分器，含原件、错误间距、正确编辑、整体偏移和关闭渲染。均不写入工程。

- [重开与两次编辑的输出](evidence/structure.txt)　[判卷自测输出](evidence/scoring.txt)
- [逐文件 SHA-256](SHA256SUMS.txt)　[来源与许可](RIGHTS.md)

日志保留测试输出，去掉 Blender 自动附带的本机路径行。预览采用 Cycles 1440 × 960、64 采样上限、自适应采样和降噪。图片移除了本地路径、日期和 EXIF，图像压缩数据保持不变。工程内默认 48 采样用于快速复查。版本、设备与采样会轻微影响像素，几何验收使用坐标。
