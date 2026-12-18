# Cài bằng npm (Claude Code, Codex, Cursor)

[English](../en-US/install-npm.md) · **Tiếng Việt**

Gói [`@vaultia/skills`](https://www.npmjs.com/package/@vaultia/skills) chép skill thẳng vào thư mục skill của agent, không cần plugin hay marketplace. Cần Node.js 20 trở lên.

```bash
npx @vaultia/skills install
```

Lệnh này cài mọi skill cho Claude Code trong project hiện tại. Mở session mới để agent nạp skill. Skill cài theo cách này không có tiền tố plugin: gọi là `/product-spec`, không phải `/vaultia-skills:product-spec`.

## Chọn skill, agent và phạm vi

```bash
npx @vaultia/skills list                                    # các skill có trong gói
npx @vaultia/skills install product-spec system-design      # chỉ cài các skill này
npx @vaultia/skills install --agent claude,codex,cursor     # hoặc --agent all
npx @vaultia/skills install --global                        # dùng cho mọi project
npx @vaultia/skills install --dry-run                       # xem thay đổi, không ghi gì
```

| `--agent` | Thư mục trong project | Với `--global` |
|---|---|---|
| `claude` (mặc định) | `.claude/skills/` | `~/.claude/skills/` |
| `codex` | `.agents/skills/` | `~/.agents/skills/` |
| `cursor` | `.cursor/skills/` | `~/.cursor/skills/` |

Commit thư mục trong project để cả team cùng dùng.

## Cập nhật

```bash
npx @vaultia/skills@latest install --force
```

Skill đã cài sẽ được bỏ qua nếu không có `--force`. `--force` thay toàn bộ thư mục skill, nên mọi chỉnh sửa tại chỗ trong đó sẽ mất.

Chạy `npx @vaultia/skills --help` để xem mọi tùy chọn.

## Cài bằng skills CLI

[skills CLI](https://skills.sh) là công cụ mã nguồn mở, cài skill từ GitHub cho nhiều agent. Nó đọc thẳng repository này thay vì gói npm:

```bash
npx skills add vaultia-app/vaultia-skills --list                  # các skill trong repository
npx skills add vaultia-app/vaultia-skills --skill product-spec    # một skill
```

Nó cài từ commit mới nhất trên `main`, có thể mới hơn bản phát hành gần nhất, và ghi commit đó vào `skills-lock.json`. Dùng `@vaultia/skills` khi bạn muốn một phiên bản đã phát hành.
