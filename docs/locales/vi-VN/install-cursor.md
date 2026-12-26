# Cài trên Cursor

[English](../en-US/install-cursor.md) · **Tiếng Việt**

Vaultia Skills chưa có trên Cursor Marketplace. Bạn cài dạng plugin cục bộ, hoặc nhờ admin của team thêm repo này làm team marketplace.

## Plugin cục bộ (mọi gói)

Chép thư mục plugin vào `~/.cursor/plugins/local/`:

```bash
git clone --depth 1 https://github.com/vaultia-app/vaultia-skills.git
mkdir -p ~/.cursor/plugins/local
cp -R vaultia-skills/plugins/cursor/vaultia-skills ~/.cursor/plugins/local/
```

Sau đó chạy **Developer: Reload Window** hoặc khởi động lại Cursor.

* **Chỉ một skill:** Chép `plugins/cursor/<skill>` thay vào đó, ví dụ `plugins/cursor/product-spec`.
* **Từ bản release:** Tải `vaultia-plugin.zip` từ [bản release mới nhất](https://github.com/vaultia-app/vaultia-skills/releases/latest) (1.1.5 trở lên) rồi giải nén vào `~/.cursor/plugins/local/vaultia-skills/`.
* **Cập nhật:** Pull repo, chép lại thư mục rồi reload cửa sổ.

## Team marketplace (gói Teams và Enterprise)

Admin của team có thể thêm `https://github.com/vaultia-app/vaultia-skills` làm team marketplace trong dashboard của Cursor. Cursor đọc danh sách plugin từ `.cursor-plugin/marketplace.json`. Sau đó thành viên cài `vaultia-skills`, hoặc từng skill riêng, từ marketplace đó.

## Chỉ cài skill, không cần plugin

Để chỉ chép skill vào `.cursor/skills/`, xem [Cài bằng npm](install-npm.md).
