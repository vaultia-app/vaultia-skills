# Cài đặt trên Claude

[English](../en-US/install-claude.md) · **Tiếng Việt**

## Claude Web (`claude.ai`) & Claude Desktop

1. Tải `vaultia-plugin.zip` từ [bản release mới nhất](https://github.com/vaultia-app/vaultia-skills/releases/latest).
2. Vào **claude.ai** (hoặc Claude Desktop) → **Plugins → Upload**, chọn file `vaultia-plugin.zip`.

Khi có bản mới, xóa plugin cũ rồi upload lại file zip mới.

## Claude Code

```bash
claude plugin marketplace add vaultia-app/vaultia-skills
claude plugin install vaultia-skills@vaultia-skills
```

Ngay trong session, bạn cũng có thể dùng `/plugin marketplace add …` và `/plugin install …`. Tên skill sẽ có tiền tố theo plugin (ví dụ: `/vaultia-skills:product-requirements`).

* **Cập nhật:** Chạy `claude plugin marketplace update vaultia-skills`, rồi mở session mới.
* **Cài cho cả team:** Cấu hình sẵn trong `.claude/settings.json` của project:
  ```json
  {
    "extraKnownMarketplaces": {
      "vaultia-skills": { "source": { "source": "github", "repo": "vaultia-app/vaultia-skills" } }
    },
    "enabledPlugins": { "vaultia-skills@vaultia-skills": true }
  }
  ```
