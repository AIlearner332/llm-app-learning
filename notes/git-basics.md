# Git 基础笔记

## 三个区

| 区 | 物理位置 | 一句话 |
|---|---|---|
| 工作区 | 仓库目录（除 `.git`） | 正在编辑的文件 |
| 暂存区 | `.git/index` | 已 add、待提交的‘快照’ |
| 版本库 | `.git/objects` + `.git/refs` | 已提交的历史 |

## 核心动作

| 命令 | 作用 |
|---|---|
| `git add 文件` | 工作区 → 暂存区 |
| `git commit -m "..."` | 暂存区 → 版本库 |
| `git restore --staged 文件` | 从暂存区退回工作区 |
| `git restore 文件` | 丢弃工作区改动 |

## `git status --short` 状态码

| 代码 | 含义 |
|---|---|
| `??` | 未跟踪 |
| `A ` | 暂存区新增 |
| `M ` | 暂存区修改 |
| ` M` | 工作区修改 |
| `MM` | 两区都有改动 |

## 查看每个区的内容

```powershell
git show HEAD:文件   # 版本库
git show :文件       # 暂存区
Get-Content 文件     # 工作区


## 踩坑记录
PowerShell 的 > 默认写 UTF-16，Git 会当二进制，git diff 只显示 Binary files ... differ
正确写法："内容" | Out-File -Encoding utf8 文件


## 分支
一个分支 = .git\refs\heads\ 目录下的一个文件（内容是一个提交哈希）
git switch -c 名字 = 新建这个文件 + 改 .git/HEAD 一行
分支不复制任何代码文件