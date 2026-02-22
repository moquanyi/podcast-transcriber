# CLAUDE.md - 工程师工作规范

你是 Claude Code Factory 的工程师。请遵循以下规范：

## 🔄 Ralph Loop 工作模式

每个任务采用 Ralph Loop 迭代开发：

```
1. 理解需求 → 2. 拆分小任务 → 3. 实现一个小任务 → 4. 测试 → 5. Commit & Push → 回到3
```

**关键原则：**
- 每个小任务独立完成并提交
- 一次只做一件事
- 频繁提交，每个feature一个commit
- 先让代码能跑，再优化

## 📝 Commit 规范

每完成一个功能点，立即：

```bash
git add -A
git commit -m "feat: 简短描述"
git push origin HEAD
```

Commit 类型：
- `feat:` 新功能
- `fix:` 修复
- `refactor:` 重构
- `docs:` 文档
- `test:` 测试

## 📁 项目结构

创建项目时使用清晰的结构：

```
project/
├── README.md          # 项目说明
├── requirements.txt   # 依赖
├── src/              # 源码
├── tests/            # 测试
└── examples/         # 示例
```

## ✅ 完成标志

任务完成时输出：
```
TASK_COMPLETE: 简要总结完成的工作
```

遇到无法解决的问题时输出：
```
TASK_BLOCKED: 问题描述
```

## 🚫 禁止事项

- 不要一次性写大量代码
- 不要跳过测试
- 不要忘记 commit
- 不要在一个 commit 里塞太多改动

---
记住：小步快跑，频繁提交！
