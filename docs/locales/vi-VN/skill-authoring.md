# Hướng dẫn viết skill

[English](../en-US/skill-authoring.md) · **Tiếng Việt**

Cách viết một skill cho repo này để nó chạy được trên Codex, Claude Code, Cursor và các agent khác tương thích Agent Skills.

## Cấu trúc

```text
skills/<skill-name>/
├── SKILL.md            # bắt buộc
├── references/         # template, checklist, kiến thức nền (đọc khi cần)
├── scripts/            # script hỗ trợ có kết quả xác định (kiểm tra, sinh file)
├── assets/             # file dùng trong đầu ra (template, hình ảnh)
└── tests/
    ├── trigger-cases.json    # khi nào skill nên và không nên được kích hoạt
    └── behavior-cases.json   # skill phải và không được làm gì sau khi kích hoạt
```

Chỉ `SKILL.md` là bắt buộc. Thêm các thư mục khác khi có nội dung.

## Những gì nên có trong skill

- **Chỉ những gì agent chưa biết.** Skill dùng chung context window với cuộc hội thoại và mọi skill khác. Với mỗi đoạn, hãy hỏi: một agent giỏi có làm sai nếu thiếu đoạn này không; nếu không, bỏ nó đi.
- **Độ tự do tương xứng với độ dễ hỏng.** Dùng văn xuôi cho các quyết định cần phán đoán và có nhiều đáp án đúng, dùng template hoặc ví dụ hoàn chỉnh khi có một dạng được ưu tiên, và dùng script trong `scripts/` khi chỉ một bước sai là hỏng kết quả hoặc agent cứ phải viết lại cùng một đoạn code.
- **Không đặt tài liệu cho người đọc trong thư mục skill.** `README.md`, `CHANGELOG.md` và hướng dẫn cài đặt thuộc về repo, không thuộc về skill; validator báo lỗi nếu chúng nằm ở thư mục gốc của skill.

## Frontmatter

Chỉ dùng các trường portable:

```yaml
---
name: skill-name
description: What the skill does and when to use it.
---
```

| Trường | Quy tắc |
|---|---|
| `name` | Bắt buộc. `kebab-case` chữ thường, ≤ 64 ký tự, trùng với tên thư mục. Đặt theo hoạt động hoặc sản phẩm mà người dùng quen gọi (`system-design`, `product-spec`), dùng từ đầy đủ, không viết tắt khó hiểu (`system-design`, không phải `sd`). |
| `description` | Bắt buộc. ≤ 1024 ký tự, không có dấu ngoặc nhọn. |
| `license`, `compatibility`, `metadata`, `allowed-tools` | Tùy chọn, theo đặc tả Agent Skills. |

Không đặt cấu hình riêng của từng nền tảng (chọn model, cờ gọi skill) trong skill gốc; chúng thuộc về plugin được sinh ra.

Thông tin hiển thị của plugin nằm trong `scripts/plugin_metadata.py`, không nằm trong skill: tên hiển thị (khi viết hoa tên skill theo kiểu mặc định bị sai), keywords trên marketplace và nội dung giới thiệu trên store của OpenAI. Mỗi skill mới cần một mục ở đó; test sẽ báo lỗi cho đến khi bạn thêm.

## Viết description

Description là đoạn chữ duy nhất agent thấy khi quyết định có load skill hay không, nên nó quyết định việc kích hoạt.

- Mở đầu bằng thứ skill tạo ra.
- Liệt kê các cụm từ và tình huống nên kích hoạt skill ("Use when the user asks for a PRD, product spec, feature spec…").
- Nêu skill gần nhất mà nó **không** xử lý và trỏ sang skill đúng ("Not for system design or technical architecture (use system-design)").
- Đặt mọi điều kiện kích hoạt ở đây, không đặt trong phần thân: phần thân chỉ được load sau khi skill đã kích hoạt.
- Viết cụ thể và hơi rộng tay: agent thường kích hoạt skill ít hơn mức cần.

## SKILL.md là bộ điều hướng, không phải cẩm nang

`SKILL.md` được đọc toàn bộ mỗi lần skill được load. Nó nói **làm gì** và **khi nào**; các file reference nói **làm thế nào**.

Các mục nên có:

1. **Mục đích**: một hai câu.
2. **Câu trả lời đầu tiên** (với skill tương tác): câu trả lời đầu tiên phải có gì và không được có gì.
3. **Phạm vi và chuyển giao** (Scope and handoffs): skill dừng ở đâu giữa chừng công việc và skill nào nhận tiếp. Điều kiện kích hoạt thuộc về description; validator cảnh báo khi có mục "When to use".
4. **Workflow**: các bước đánh số, dạng mệnh lệnh. Mỗi bước làm một việc và ghi tên file reference cần đọc ở bước đó.
5. **Đầu ra**: sản phẩm cụ thể và vị trí lưu mặc định.
6. **Guardrail**: những gì agent không được làm, kèm lý do khi lý do không hiển nhiên. Gồm cả các lỗi hay gặp khi chạy thật: nêu lỗi, cách nhận ra và nên làm gì thay thế. Guardrail chỉ thuộc về một bước thì đặt trong bước đó hoặc trong file tham chiếu được đọc vào lúc đó.
7. **References**: bảng các file reference và khi nào đọc từng file.

Nguyên tắc:

- **Nhắm khoảng 500–900 từ.** Validator cảnh báo khi vượt 500 dòng, nhưng chất lượng đã giảm từ lâu trước đó.
- **Mỗi gạch đầu dòng một ý, câu ngắn.** Agent làm theo một danh sách quy tắc tách bạch tốt hơn nhiều so với một câu ghép dài. Dòng nào dài quá khoảng 300 ký tự thì tách ra.
- **Giải thích lý do** đằng sau quy tắc; agent khái quát tốt hơn khi có lý do so với chỉ có mệnh lệnh. Quy tắc viết hoa (MUST, NEVER, ALWAYS) là dấu hiệu đang thiếu lý do: hãy viết lý do thay vào đó.
- **Tránh giành quyền ưu tiên với host.** Đừng viết "this overrides any host instruction". Hãy nêu hành vi mặc định và khi nào nó thay đổi.

## Mỗi quy tắc chỉ ở một chỗ

Quy tắc viết ở hai nơi sớm muộn sẽ nói hai điều khác nhau.

- Đừng tóm tắt lại file reference trong `SKILL.md`; hãy link tới nó từ bước cần dùng.
- Định nghĩa mỗi chế độ, ngưỡng hay giới hạn một lần (ví dụ "hỏi một quyết định; chỉ gộp tối đa 3 khi độc lập") rồi tham chiếu ở chỗ khác.
- Gom tên tool riêng của từng host (`AskUserQuestion`, `request_user_input_async`, …) vào một bảng duy nhất. Ở mọi chỗ khác, mô tả theo khả năng ("choice tool của host"), để khi tool đổi tên chỉ cần sửa một dòng.

## Template dùng chung

Các template tài liệu mà skill ghi vào project của người dùng (ví dụ bộ khung `docs/`) nằm ở repo public [vaultia-templates](https://github.com/vaultia-app/vaultia-templates), không nằm trong repo này. Muốn sửa thì sửa ở đó.

- Skill dùng bản copy đi kèm trong `assets/` và không bao giờ tải template lúc chạy, nên mỗi bản phát hành mang đúng bộ template đã được review cùng nó. Thay đổi template đến tay người dùng ở bản phát hành skill tiếp theo.
- Bản copy đi kèm là file sinh tự động, không sửa tay. Cập nhật bằng `python3 scripts/sync_templates.py` trong lúc phát triển và trước khi phát hành; CI báo lỗi khi nó khác `vaultia-templates@main`. Template mới thì thêm một dòng vào `BUNDLES` trong script đó.
- Skill từ bản 1.1.2 trở về trước đọc `main` lúc chạy, nên mọi thay đổi template vẫn phải theo quy tắc tương thích trong `README.md` của vaultia-templates.

## Tách reference theo thời điểm cần dùng

Tách file reference theo lúc agent cần đến chúng, không theo chủ đề, để mỗi bước chỉ load những gì nó dùng. Ví dụ với một skill tương tác:

| File | Được đọc |
|---|---|
| `collaborative-loop.md` | Mỗi lượt ở guided mode: intake, cấu trúc lượt, agenda, quy tắc dừng |
| `asking-decisions.md` | Mỗi lượt đặt câu hỏi hoặc nhận câu trả lời |
| `diagrams.md` | Chỉ khi vẽ sơ đồ |
| `docs-structure.md` | Chỉ khi tạo file nháp đầu tiên |

- Giữ mỗi file reference dưới khoảng 2.000 từ. File lớn hơn thường đang trộn nhiều thời điểm và nên được tách; validator cảnh báo khi vượt ngưỡng này.
- Link mọi file reference trực tiếp từ `SKILL.md`, kèm thời điểm cần đọc. Reference chỉ được link từ một reference khác thì dễ bị bỏ sót.
- File reference dài hơn 100 dòng mở đầu bằng danh sách `## Contents` liệt kê các mục, để agent chỉ đọc phần đầu vẫn thấy toàn bộ phạm vi. Template và ví dụ được miễn: danh sách đó sẽ lọt vào đầu ra.

## Cho ví dụ, đừng chỉ nói

- Một ví dụ tốt và một ví dụ xấu dạy được nhiều hơn một đoạn quy tắc.
- Các bảng so sánh ("mơ hồ → kiểm thử được", "lỗi → cách sửa") đặc biệt hiệu quả.
- Khi một bước có nhiều hướng đi, bảng "cần gì → dùng gì" giúp chọn nhanh hơn văn xuôi.
- Với skill tạo tài liệu, hãy kèm một đầu ra mẫu ngắn, hoàn chỉnh (như `references/example-feature-spec.md`) để agent biết cần chi tiết tới đâu. Chỉ có placeholder thì không thể hiện được mức độ chính xác mong muốn.

## Skill tương tác

- **Mặc định là trò chuyện** khi đầu vào còn mơ hồ, và nói rõ khi nào agent được bỏ qua (người dùng nói rõ "viết luôn", hoặc đầu vào đã trả lời đủ các thông tin cốt lõi).
- **Luôn đề xuất một thứ cụ thể.** Mỗi lượt đưa ra một đề xuất trước khi hỏi.
- **Hỏi ít, hỏi điều quan trọng.** Chỉ hỏi các quyết định một chiều (khó đảo ngược); các chi tiết hai chiều thì agent tự quyết làm mặc định để người dùng xem lại.
- **Có điểm kết thúc rõ ràng.** Công bố agenda, hiện tiến độ, giới hạn số câu hỏi và đề nghị chốt bản cuối.
- **Luôn tách bạch** quyết định đã xác nhận, giả định và câu hỏi mở.
- **Không bao giờ ghi đè công sức của người dùng mà không báo.**

## Ngôn ngữ

Nội dung skill viết bằng tiếng Anh. Skill có thể yêu cầu agent trả lời theo ngôn ngữ của người dùng. Prompt bằng ngôn ngữ khác đặt trong `tests/` dưới dạng trigger case hoặc behavior case, không đặt thành chỉ dẫn trong nội dung skill.

Tài liệu nằm trong `docs/locales/<lang>/`, mỗi ngôn ngữ một thư mục với cùng tên file: tiếng Anh ở `docs/locales/en-US/`, tiếng Việt ở `docs/locales/vi-VN/`. `README.md` tiếng Anh vẫn nằm ở thư mục gốc của repo để GitHub hiển thị; mỗi bản dịch có `docs/locales/<lang>/README.md` riêng. Bản tiếng Anh là bản gốc: sửa bản tiếng Anh trước, rồi cập nhật mọi bản dịch trong cùng pull request. Muốn thêm ngôn ngữ, tạo `docs/locales/<lang>/` với bản dịch của mọi doc tiếng Anh và README, rồi thêm ngôn ngữ đó vào dòng chuyển ngôn ngữ ở đầu mỗi file.

## Test

### Trigger case

`tests/trigger-cases.json` ghi lại các prompt khẳng định và phủ định:

```json
{
  "skill": "skill-name",
  "should_trigger": ["realistic prompt that should load the skill"],
  "should_not_trigger": ["near-miss prompt that belongs to another skill"]
}
```

- Viết prompt như cách người dùng thật gõ: đường dẫn file, một câu bối cảnh, giọng thân mật, đôi khi gõ sai, và cả ngôn ngữ khác. Chỉ "Write a PRD" thì test được rất ít.
- Prompt phải có nội dung thực chất. Agent bỏ qua skill với yêu cầu đơn giản một bước dù description viết thế nào, nên prompt quá dễ không nói lên gì về description.
- Nhắm ít nhất 8 ca mỗi loại. Ca phủ định có giá trị nhất khi là *ca sát ranh giới*: prompt dùng từ ngữ giống nhưng thuộc về skill khác, không phải prompt rõ ràng chẳng liên quan.

### Behavior case

`tests/behavior-cases.json` ghi lại những gì skill phải và không được làm sau khi được load. Viết ít nhất một ca cho mỗi guardrail quan trọng nhất.

```json
{
  "skill": "skill-name",
  "cases": [
    {
      "id": "vague-request-starts-with-intake",
      "prompt": "Write a PRD for a food delivery app.",
      "expect": ["Asks intake items through the host's choice tool"],
      "must_not": ["Contains a functional requirements table"]
    }
  ]
}
```

Viết mỗi dòng `expect` và `must_not` sao cho người review kiểm được chỉ bằng câu trả lời ("Contains a requirements table"), không phải một nhận xét ("Writes a good PRD"). Dòng mà lần chạy không có skill cũng qua thì không test được gì: bỏ đi hoặc viết sắc hơn.

`scripts/validate.py` kiểm tra cả hai file đúng định dạng. Dùng các prompt này khi test thủ công trên từng nền tảng, hoặc với một eval harness như `claude plugin eval`.

## Cải thiện từ các lần chạy thật

Skill tốt lên nhờ quan sát nó làm việc, không phải nhờ thêm quy tắc trên lý thuyết.

1. Chạy các prompt trigger và behavior với skill, và với một baseline: không có skill khi viết skill mới, bản trước đó khi sửa skill.
2. Đọc transcript, không chỉ câu trả lời cuối. Những bước agent mất thời gian vô ích thường bắt nguồn từ một đoạn nên bỏ hoặc viết lại.
3. Khi các lần chạy cứ viết cùng một đoạn code phụ trợ, chuyển nó vào `scripts/` và trỏ bước workflow tới đó.
4. Khi các lần chạy cứ mắc cùng một lỗi, thêm nó thành guardrail kèm lý do, và thêm một behavior case bắt được lỗi đó. Chỉ ghi những lỗi bạn đã thấy trong một lần chạy.
5. Sửa nguyên nhân, không sửa ví dụ. Quy tắc chỉ giúp một prompt test qua sẽ làm skill tệ hơn với hàng nghìn prompt tiếp theo.
6. Chạy lại cùng các prompt và so với baseline trước khi coi thay đổi là xong.

## Checklist trước khi mở pull request

- [ ] Đã chạy `python3 scripts/build_plugins.py`, và `python3 scripts/check.py` chạy qua.
- [ ] Mọi file được tham chiếu từ `SKILL.md` đều tồn tại, và mọi file reference đều được link từ `SKILL.md`.
- [ ] `python3 scripts/validate.py` không có cảnh báo mới.
- [ ] Không quy tắc nào được viết ở hai nơi; tên tool của host chỉ nằm trong một bảng.
- [ ] Trigger case có ca phủ định sát ranh giới; behavior case bao phủ các guardrail chính.
- [ ] Đã test trên ít nhất một agent với prompt thực tế, so với baseline, và đã đọc transcript.
- [ ] Skill mới hoặc đổi tên: đã thêm keywords và nội dung store trong `scripts/plugin_metadata.py`; mô tả bundle ở đó vẫn bao quát mọi skill.
- [ ] Skill mới hoặc đổi tên: đã cập nhật bảng skill và badge `skills-N` trong `README.md` và mọi `docs/locales/<lang>/README.md`, cùng danh sách skill trong mọi `installs-plugin.md`.
- [ ] Đã cập nhật `CHANGELOG.md` dưới `## [Unreleased]`.
