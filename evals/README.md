# Zyntax 离线评测

在仓库根目录运行，无需模型服务或依赖包。

```sh
python -B scripts/run_evals.py --list
python -B scripts/run_evals.py --check
python -B scripts/run_evals.py --grade candidate.js --case async-race-stale-response --json
```

- `--list` 列出 ID、命令和标题。把用例的 `prompt` 交给待评模型，将回答存为 UTF-8 文本，例如 `candidate.js`。
- `--check` 是默认只读模式。检查唯一 ID 和字段，使用真实 Hook 处理提示，核对单一场景及全部文件，并要求反例至少失败一项、参考解全部通过。空会话 ID 和关闭回退避免写入用户状态。
- `--grade` 配合 `--case` 对候选文本逐项评分，显示规则 ID、描述与结果。全部通过返回 0，有失败或数据错误返回 1。三种模式均可加 `--json`。用 `--repo-root` 选择待检查的数据根目录。
- 九个样本覆盖搜索乱序、延迟导入、互斥布尔属性、RSC 字段裁剪、宿主恢复、表格焦点、布局与动效、个人视觉门禁及[折角气泡安全盒](cases/09-folded-manga-safe-box.json)。第九例核对像素重算、外层焦点与场景色。实际效果见[默认样板](../skills/personal-frontend/assets/starter-pop-zine/index.html)和[几何控制器](../skills/personal-frontend/assets/starter/folded-frame.js)。新增样本可参考[搜索竞态](cases/01-async-race-stale-response.json)。

## 用例约定

在 `cases/` 新增 UTF-8 无 BOM、LF 换行的 JSON 文件。提供非空字符串 `id`、`title`、`command`（场景名不含斜杠）、`prompt`（含斜杠命令）、`buggyCode` 与 `referenceSolution`。非空数组 `expectedFiles` 列出以 `skills/` 开头的正斜杠相对路径，`rubric` 的每项提供用例内唯一的 `id`、`description`、`kind` 和 Python 正则 `pattern`。使用 `re.MULTILINE` 搜索全文，`must_match` 要求命中，`must_not_match` 要求不命中。

评分不会执行候选代码或请求模型。正则只验证样本中的可观察特征，注释也可能命中，等价写法可能被拒绝。请使用可信规则，结合实际运行、乱序和卸载测试判断行为，勿将样本得分当成生产正确性证明。
