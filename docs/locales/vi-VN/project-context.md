# Bối cảnh dự án

[English](../en-US/project-context.md) · **Tiếng Việt**

Vaultia Skills cung cấp các skill dùng lại được cho agent: đặc tả sản phẩm, UI/UX, thiết kế hệ thống và công cụ cho agent. Bắt đầu từ [README](README.md) để biết các skill hiện có và nền tảng được hỗ trợ. Trang này chỉ cho biết mỗi thông tin nằm ở đâu, không chép lại nội dung.

## Tìm nguồn chính

- [AGENTS.md](../../../AGENTS.md): sửa ở đâu và file nào không được sửa tay.
- [CONTRIBUTING.md](../../../CONTRIBUTING.md): cài đặt, kiểm tra và quy trình pull request.
- [CHANGELOG.md](../../../CHANGELOG.md): thay đổi trên `main` và ghi chú chuyển đổi.
- [Issues](https://github.com/vaultia-app/vaultia-skills/issues): việc đang làm và tiêu chí hoàn thành.
- [Actions](https://github.com/vaultia-app/vaultia-skills/actions): bằng chứng build và test.
- [GitHub releases](https://github.com/vaultia-app/vaultia-skills/releases/latest) và [npm](https://www.npmjs.com/package/@vaultia/skills): kiểm tra cả hai để biết thực sự đã phát hành gì.

## Theo dõi công việc mà không chép bối cảnh

1. Mở một issue cho mỗi thay đổi cần lên kế hoạch. Ghi vấn đề, phạm vi (và những gì không làm, nếu cần), tiêu chí hoàn thành và link tới bằng chứng sẵn có. Chỉ thêm milestone khi đã thống nhất mốc phát hành.
2. Liên kết pull request với issue. Giải thích vì sao thay đổi và đã kiểm tra thế nào. Chỉ dùng `Closes #123` khi pull request làm xong toàn bộ issue; nếu không thì dùng `Refs #123`.
3. Ghi quyết định lâu dài vào tài liệu mà thay đổi ảnh hưởng, hoặc vào một ADR ngắn khi trade-off cần được ghi riêng. Link quyết định đó từ issue hoặc pull request. Tiến độ mang tính thời điểm để ở issue, không để trong tài liệu này.
4. Khi phát hành, làm theo quy tắc đóng góp và phát hành. Xác nhận phiên bản đã tag trên cả GitHub và npm: chỉ một lần validation xanh chưa phải bằng chứng phát hành.

## Tiếp tục công việc trong phiên mới

Đọc trang này và AGENTS.md, rồi mở issue hiện tại, pull request và lần chạy CI liên kết với nó, và bản phát hành mới nhất chỉ khi phiên bản quan trọng. Nếu thiếu bằng chứng, ghi câu hỏi còn mở vào issue thay vì dựng lại từ lịch sử chat.
