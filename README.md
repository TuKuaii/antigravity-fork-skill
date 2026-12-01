# Antigravity Fork Skill (`/fork`)

一个用于 **Google Antigravity** 的自定义全局 Skill，让你可以在任意对话中通过 `/fork` 命令快速创建对话分支（类似 Codex / ChatGPT 的“分支到新聊天”），同时保持原对话不受影响。

A custom skill for **Google Antigravity** that lets you branch (fork) the current conversation into a new conversation via `/fork`, carrying over context from the current turn or an earlier point in the chat.

## 特性 / Features

- **一键分叉**：在任意对话中输入 `/fork`，自动在同一项目下新建 `[Fork] 原标题` 对话，并打上 `fork` 标签。
- **支持指定历史分叉点**：可指定从前面的某一轮或某个主题分叉，自动读取 `transcript.jsonl` 截取截至该节点的上下文，丢弃之后的试错与分支。
- **零外部依赖**：辅助脚本 `fork_conversation.py` 仅使用 Python 3 标准库，通过 Antigravity 本地 `ConversationService`（Connect HTTP+JSON）创建会话，原生支持 UTF-8 / 中文。
- **双向溯源**：新对话自动附带原对话链接，原对话也会返回指向新分支的可点击链接（`conversation://<id>`）。

## 安装 / Installation

### 方式一：通过 `skills` CLI 安装

```bash
npx skills add TuKuaii/antigravity-fork-skill
```

### 方式二：手动安装到全局配置目录

将本仓库中的 `skills/fork` 目录复制到 Antigravity 全局配置目录下：

- **Windows (PowerShell)**:
  ```powershell
  git clone https://github.com/TuKuaii/antigravity-fork-skill.git
  Copy-Item -Recurse .\antigravity-fork-skill\skills\fork "$HOME\.gemini\config\skills\fork"
  ```
- **macOS / Linux**:
  ```bash
  git clone https://github.com/TuKuaii/antigravity-fork-skill.git
  mkdir -p ~/.gemini/config/skills
  cp -r ./antigravity-fork-skill/skills/fork ~/.gemini/config/skills/fork
  ```

安装完成后，新开对话或重启 Antigravity 即可在输入框中使用 `/fork`。

## 使用示例 / Usage

1. **从当前位置分叉并尝试新方向**
   ```text
   /fork 改用方案 B 来实现，先给出接口设计
   ```
2. **仅创建分支，等待后续指令**
   ```text
   /fork
   ```
3. **从历史某一步分叉**
   ```text
   /fork 从刚才讨论数据库表结构那里分叉，改用 PostgreSQL
   ```

## 环境要求 / Requirements

- Google Antigravity（提供本地 `ConversationService` 及环境变量 `ANTIGRAVITY_LS_ADDRESS`、`ANTIGRAVITY_CSRF_TOKEN`）
- Python 3.8+

> **注意**：首次执行时如果开启了终端沙箱，可能会弹出一次允许访问本地回环地址（localhost）的确认提示。

## License

[MIT](./LICENSE)
