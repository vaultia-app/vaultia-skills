<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../../assets/vaultia-brand-kit/logos/vaultia-horizontal-dark.svg">
    <img src="../../../assets/vaultia-brand-kit/logos/vaultia-horizontal-light.svg" alt="Vaultia" width="260">
  </picture>
</p>

<p align="center">
  <a href="../../../README.md">🇺🇸 English</a> | <strong>🇻🇳 Tiếng Việt</strong>
</p>

<p align="center">
  <a href="https://github.com/vaultia-app/vaultia-skills/releases/latest"><img src="https://img.shields.io/badge/release-v1.1.5-FFC533?style=for-the-badge&labelColor=3a3a3a" alt="Release v1.1.5"></a>
  <a href="https://www.npmjs.com/package/@vaultia/skills"><img src="https://img.shields.io/npm/v/@vaultia/skills?style=for-the-badge&labelColor=3a3a3a&color=CB3837&logo=npm" alt="npm @vaultia/skills"></a>
  <a href="../../../skills"><img src="https://img.shields.io/badge/skills-4-2EA043?style=for-the-badge&labelColor=3a3a3a" alt="Skills: 4"></a>
  <a href="#cài-đặt"><img src="https://img.shields.io/badge/works_with-Claude_Code_%C2%B7_Codex_%C2%B7_ChatGPT_%C2%B7_Cursor-6E40C9?style=for-the-badge&labelColor=3a3a3a" alt="Works with Claude Code, Codex, ChatGPT, Cursor"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-D9A400?style=for-the-badge&labelColor=3a3a3a&logo=python&logoColor=white" alt="Python 3.10+">
  <a href="../../../LICENSE"><img src="https://img.shields.io/badge/license-MIT-8A8A8A?style=for-the-badge&labelColor=3a3a3a" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="https://github.com/vaultia-app/vaultia-skills/actions/workflows/validate.yml"><img src="https://github.com/vaultia-app/vaultia-skills/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="https://github.com/vaultia-app/vaultia-skills/stargazers"><img src="https://img.shields.io/github/stars/vaultia-app/vaultia-skills?style=flat&logo=github&label=stars" alt="GitHub stars"></a>
  <a href="https://github.com/vaultia-app/vaultia-skills/commits/main"><img src="https://img.shields.io/github/last-commit/vaultia-app/vaultia-skills?style=flat" alt="Last commit"></a>
</p>

<p align="center">
  Bộ Agent Skill biến ý tưởng sản phẩm thành tài liệu spec sẵn sàng để triển khai: PRD trước, rồi đến màn hình và thiết kế hệ thống.<br>Skill làm việc <strong>cùng</strong> bạn: đề xuất phương án và hỏi bạn chốt từng quyết định một thay vì đoán.
</p>

## Danh sách skill

| Skill | Làm gì | Trả lời câu hỏi |
|---|---|---|
| [`product-spec`](../../../skills/product-spec/SKILL.md) | Tài liệu yêu cầu sản phẩm (PRD): mục tiêu, người dùng, hành trình, yêu cầu chức năng, tiêu chí chấp nhận, chỉ số thành công, phạm vi, kế hoạch phát hành | **CÁI GÌ / TẠI SAO** |
| [`ui-ux-design`](../../../skills/ui-ux-design/SKILL.md) | Sơ đồ màn hình, user flow, bố cục, các trạng thái giao diện, accessibility, theme thương hiệu và màn hình mẫu từ [vaultia-templates](https://github.com/vaultia-app/vaultia-templates) | **TRÔNG RA SAO / DÙNG THẾ NÀO** |
| [`system-design`](../../../skills/system-design/SKILL.md) | Kiến trúc và thiết kế hệ thống: yếu tố dẫn dắt, thành phần, API, mô hình dữ liệu, NFR, bảo mật, triển khai, ADR | **NHƯ THẾ NÀO / RÀNG BUỘC** |
| [`agent-tools`](../../../skills/agent-tools/SKILL.md) | Viết và rà soát bộ rule mà repo đưa cho AI agent (AGENTS.md, CLAUDE.md, rule của Cursor và Copilot): tạo AGENTS.md đầu tiên, thêm rule vào đúng chỗ, sửa rule đã cũ hoặc bị trùng, gợi ý công cụ cho agent như CodeGraph và Context7 | **GIỮ RULE LUÔN ĐÚNG** |

```text
Ý tưởng sản phẩm
  → product-spec   (CÁI GÌ / TẠI SAO)
  → ui-ux-design   (TRÔNG RA SAO / DÙNG THẾ NÀO)
  → system-design  (NHƯ THẾ NÀO / RÀNG BUỘC)
  → triển khai
```

Mỗi skill cũng có thể dùng độc lập nếu bạn đã có sẵn đủ thông tin đầu vào. `agent-tools` nằm ngoài chuỗi trên: dùng bất cứ khi nào bạn viết hoặc cần kiểm tra lại bộ rule cho agent.

## Cài đặt

Cài Vaultia Skills dạng plugin theo nền tảng bạn dùng — xem [hướng dẫn cài đặt plugin](installs-plugin.md):

* [Claude (Web, Desktop, Claude Code)](install-claude.md)
* [Codex CLI & ChatGPT](install-codex-chatgpt.md)
* [Cursor](install-cursor.md)

Hoặc chép skill thẳng vào Claude Code, Codex hay Cursor bằng npm — xem [Cài bằng npm](install-npm.md):

```bash
npx @vaultia/skills install
```

Cũng có thể dùng [skills CLI](install-npm.md#cài-bằng-skills-cli): `npx skills add vaultia-app/vaultia-skills`.

## Cách dùng

Cứ hỏi agent bằng ngôn ngữ tự nhiên, tiếng Việt cũng được:

- *"Viết PRD cho app quản lý chi tiêu cá nhân."*
- *"Chuyển biên bản họp này thành yêu cầu kèm tiêu chí chấp nhận."*
- *"Thiết kế màn hình trang quản trị từ PRD này."*
- *"Từ PRD này làm thiết kế kỹ thuật."*
- *"Review kiến trúc này xem còn thiếu gì và có rủi ro gì."*
- *"Rà lại toàn bộ rule cho agent trong repo này."*

Trong Claude Code bạn cũng có thể gọi trực tiếp, ví dụ `/product-spec`. Muốn bỏ qua phần hỏi đáp để có bản nháp ngay thì nói *"viết luôn"*.

## Skill chạy và tải những gì

- `agent-tools` chạy script Python trên máy bạn ([`skills/agent-tools/scripts/`](../../../skills/agent-tools/scripts/), chỉ dùng thư viện chuẩn). Các script đọc file trong repo để kiểm tra rule của agent, và không bao giờ mở file thường chứa thông tin đăng nhập. `settings_permissions.py` chỉ sửa một file, là file settings của Claude Code, và chỉ để thêm các deny rule bạn đã duyệt. Các script không gửi request mạng nào.
- `ui-ux-design` tải UI kit từ GitHub, chỉ sau khi bạn đồng ý cài. Sau đó package manager của bạn cài các dependency của kit.
- `product-spec` và `system-design` không chạy và không tải gì. Template của hai skill này có sẵn trong gói.

Không có gì được gửi về Vaultia. [Chính sách quyền riêng tư](../../../PRIVACY.md#network-requests) (tiếng Anh) liệt kê mọi request mạng.

## Đóng góp

Rất hoan nghênh issue và pull request. Xem [hướng dẫn viết skill](skill-authoring.md).

## Giấy phép

[MIT](../../../LICENSE). Xem thêm [chính sách quyền riêng tư](../../../PRIVACY.md) và [điều khoản sử dụng](../../../TERMS.md) (tiếng Anh).
