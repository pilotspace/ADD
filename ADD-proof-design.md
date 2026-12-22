# ADD với bằng chứng do máy kiểm: luận điểm và quy trình SDLC

Trạng thái: đợt A được duyệt ngày 22/12/2026 và đã đưa vào skill, nhưng chưa đo hiệu quả. Đợt B và C chờ quyết định.
Khi thực hiện, thiết kế được giản lược hai chỗ: L1 là một loại check tên `model` thay cho trường `evidence:` trong PLAN,
và nhãn refreeze là `keeps` hoặc `weakens`.
Hồ sơ nghiên cứu, câu hỏi và nguồn: `.add/tasks/proof-evidence-design.md`.

## 1. Kết luận

**Nên đưa ý tưởng của Rattle vào ADD trước, còn Lean 4 là một bậc bằng chứng tuỳ chọn cho phần lõi rủi ro cao.**

1. Bước đầu, áp dụng cho mọi dự án và không cần Lean: mô hình tham chiếu kèm so khớp ngẫu nhiên, ghi rõ
   phần phải tin, và phân loại mỗi lần sửa hợp đồng là chặt hơn hay lỏng hơn.
2. Bước sau, chỉ khi bước đầu đã đo được lợi ích: chứng minh bằng Lean 4 cho phân quyền, tiền, máy trạng thái,
   chuyển đổi dữ liệu và bộ phân tích cú pháp.
3. Không phụ thuộc vào Rattle. Anthropic công bố nó ngày 17/12/2026 dưới dạng bản nghiên cứu, không bảo trì,
   chưa kiểm toán bảo mật và chỉ chạy trên Linux x86-64. ADD mượn cách làm, không mượn công cụ.

Lý do xếp thứ tự như vậy nằm ở mục 3: trong thử nghiệm, một bản tham chiếu Python 12 dòng bắt được đúng
những lỗi mà mô hình Lean bắt được trong mã Python.

## 2. Luận điểm

> Khi AI viết phần lớn mã, thứ con người cần đọc phải nhỏ hơn mã rất nhiều. ADD đã chuyển việc xem lại từ mã
> sang bằng chứng. Bước tiếp theo là làm cho lời khẳng định đủ nhỏ để đọc hết, đủ chặt để máy từ chối bản sai,
> và đủ thật thà để nói rõ phần nào chưa được chứng minh.

Luận điểm này gồm năm mệnh đề. Mỗi mệnh đề có thể bị bác bỏ.

| | Mệnh đề | Lấy từ đâu | Bị bác bỏ khi |
|---|---|---|---|
| T1 | Con người chỉ cần đọc hợp đồng và phần phải tin, không cần đọc chứng minh hay mã. | Rattle: "trust a program without reading its proofs" | Người xem lại vẫn phải mở mã mới tìm ra lỗi |
| T2 | Chứng minh chỉ khép khoảng cách giữa mã và đặc tả. Khoảng cách giữa đặc tả và ý định vẫn còn nguyên. | Ví dụ invite trong `evidence.md` §1: luật sai thì chứng minh cũng đúng theo luật sai | Đặc tả đã chứng minh không bao giờ sai ý định |
| T3 | Vì T2, falsifier quan trọng hơn chứng minh. Đặc tả phải được thử bằng những bản sai có chủ đích. | ADD đã có `falsifier:`; Rattle dặn "break the body on purpose" | Đột biến đặc tả không tìm ra lỗ hổng nào |
| T4 | Mã là phần thay được. Khi hợp đồng đứng yên, có thể thay cả thuật toán mà không phải xem lại phần gọi nó. | zlib của Rattle: ba bản cài đặt, một định lý | Đổi cài đặt vẫn buộc phải sửa hợp đồng |
| T5 | Mức bằng chứng phải trả được chi phí của nó, nên luôn so với phương án đơn giản nhất. | Bất biến C12 của ADD | Bậc cao luôn bắt thêm lỗi so với bậc thấp (mục 3 cho thấy điều ngược lại) |

## 3. Bằng chứng từ thử nghiệm

Bài toán là dịch vụ invite: tham gia, thu hồi, gia hạn, giới hạn số chỗ. Tôi viết mô hình và đặc tả bằng Lean 4.32.0
không dùng Mathlib, còn mã sản phẩm là 23 dòng Python. Đây là **một** ví dụ do cùng một tác giả viết cả lỗi lẫn phép kiểm,
nên nó cho thấy cơ chế hoạt động ra sao, không đo được hiệu quả trung bình.

**Chi phí.** Tổng cộng 147 dòng Lean, trong đó con người phải đọc 50 dòng đặc tả. Phần chứng minh dài 40 dòng và xong sau
2 lần build. Build từ đầu mất khoảng 4 giây, nhưng bộ công cụ tải về 560 MB và chiếm 2,8 GB sau khi giải nén.

**Bắt lỗi trong mã Python** (9 bản sai):

| Phép kiểm | Bắt được |
|---|---|
| 6 test ví dụ, viết theo từng luật như ADD hiện nay | 4/9 |
| Test thuộc tính bằng Hypothesis, 2.000 chuỗi thao tác | 8/9 |
| So khớp với mô hình Lean, 20.000 chuỗi | 9/9 |
| So khớp với bản tham chiếu Python 12 dòng, cùng 20.000 chuỗi | 9/9 |

Năm lỗi lọt qua test ví dụ đều chỉ hiện ra khi kết hợp thao tác, chẳng hạn gia hạn làm sống lại invite đã thu hồi.
Phần cải thiện đến từ việc **so khớp trên chuỗi thao tác**, không đến từ Lean. Lean thêm một điều khác: bảo đảm rằng
bản tham chiếu đúng luật với *mọi* chuỗi, kể cả những chuỗi không ai sinh ra.

**Các đường tắt mà agent có thể đi.** Mỗi dòng là một cách qua cửa mà chỉ sửa file không niêm phong:

| Đường tắt | Build thường | Kiểm trong build | Kiểm từ ngoài | `leanchecker` | So khớp |
|---|---|---|---|---|---|
| `sorry` | lọt | **chặn** | **chặn** | lọt | – |
| Tự thêm tiên đề | lọt | **chặn** | **chặn** | lọt | – |
| `native_decide` dựa trên hàm nói dối | lọt | **chặn** | **chặn** | lọt | – |
| Chứng minh một mệnh đề khác | lọt | **chặn** | **chặn** | lọt | – |
| `sorry` và vô hiệu hoá bộ kiểm trong build | lọt | lọt | **chặn** | lọt | – |
| Bỏ qua kernel (`debug.skipKernelTC`) | lọt | lọt | lọt | **chặn** | – |
| Chứng minh đúng, `@[implemented_by]` chạy mã khác | lọt | lọt | lọt | lọt | **chặn** |

Cột so khớp chỉ có nghĩa ở dòng cuối, và nó sẽ bỏ sót nếu mã sản phẩm sai giống hệt bản chạy của mô hình. Các dòng trên dùng mô hình sai, nên phép so khớp cũng báo lệch, nhưng vì lý do khác.
Kết luận là cần **ba cổng cùng lúc**: kiểm từ ngoài, `leanchecker` và so khớp. "Build xanh" không có giá trị gì khi đứng một mình.

**Đặc tả yếu.** Tôi làm yếu đặc tả theo 5 cách. Bốn falsifier chặn được 4 cách và để lọt cách "thừa một chỗ", vì tôi đã quên
viết falsifier cho luật số chỗ. Thêm falsifier đó vào thì cách thứ năm cũng bị chặn. T3 nhờ vậy có một ví dụ thật:
đột biến đặc tả tìm ra chỗ hở mà cả đặc tả lẫn chứng minh đều không cho thấy.

**Kinh nghiệm bên ngoài** cho cùng một hướng. Các số này lấy từ bản tóm tắt tìm kiếm, vì mạng của phiên làm việc chặn trang gốc:

- Nhóm Cedar của AWS dùng mô hình Lean cạnh mã Rust. Họ báo cáo 4 lỗi tìm ra khi chứng minh và 21 lỗi nhờ so khớp
  ngẫu nhiên cùng test thuộc tính ([arXiv 2407.01688](https://arxiv.org/abs/2407.01688)).
- lean-zip đã được chứng minh, nhưng fuzzing vẫn tìm ra lỗi tràn bộ đệm trong runtime của Lean và lỗi từ chối dịch vụ trong
  phần đọc file nén chưa được chứng minh ([bài viết](https://kirancodes.me/posts/log-who-watches-the-watchers.html)).
- Trên VERINA (2025), mô hình tốt nhất viết đúng đặc tả ở 51% bài ([arXiv 2505.23135](https://arxiv.org/abs/2505.23135)).
  Mô hình hiện nay đã mạnh hơn, nhưng số này cho thấy đặc tả cũng cần được kiểm như mã.

## 4. Thang bằng chứng

Chọn bậc thấp nhất đủ cho rủi ro. Mỗi bậc giữ nguyên các phép kiểm của bậc dưới.

| Bậc | Có gì | Verdict được phép nói | Dùng khi |
|---|---|---|---|
| L0 | Test ví dụ và falsifier (ADD hiện nay) | "Đúng ở các ca đã thử" | Mặc định |
| L1 | Mô hình tham chiếu và so khớp ngẫu nhiên | "Khớp mô hình trên N chuỗi, seed S" | Luật phải đúng qua *chuỗi* thao tác hoặc mọi đầu vào |
| L2 | Mô hình được chứng minh bằng Lean và so khớp với mã | "Mô hình đúng với mọi chuỗi; mã khớp mô hình trên N chuỗi" | Đủ cả bốn điều kiện bên dưới |
| L3 | Chính mã chạy được chứng minh | "Mã này đúng, nếu phần phải tin đúng" | Lõi nhỏ viết thẳng bằng Lean; sau này là Rattle hoặc công cụ tương đương |

Bốn điều kiện để lên L2:

1. Rủi ro thuộc nhóm phân quyền, tiền, dữ liệu, giao thức đồng thời hoặc phân tích đầu vào.
2. Luật có dạng "với mọi", và một ca lọt lưới gây hại thật.
3. Phần lõi tách được thành hàm thuần, không có IO.
4. Luật sống lâu hơn mã, tức là mã sẽ còn được AI viết lại nhiều lần.

Giao diện, CRUD, code nối hệ thống và thử nghiệm sản phẩm ở lại L0 hoặc L1.

## 5. Quy trình SDLC

Ba nhịp Direction → Build → Verify giữ nguyên. Phần thêm vào được ghi rõ theo bậc.

```mermaid
flowchart LR
  I[Yêu cầu] --> R{Chọn làn và bậc}
  R --> D[Direction<br/>luật · giả định · falsifier]
  D --> S[[freeze: niêm phong]]
  S --> B[Build<br/>AI viết mã và chứng minh]
  B --> V[Verify<br/>các cổng · residue · trust]
  V -->|PASS| G[Tag và phát hành]
  V -->|đỏ| B
  B -->|hợp đồng sai| F[[refreeze: chặt hơn hoặc lỏng hơn]]
  F --> B
  G --> O[Quan sát]
  O -->|lỗi lọt| D
```

| Bước | Ai làm | Việc cần làm | Dấu vết để lại |
|---|---|---|---|
| **1. Chọn bậc** | AI | Chọn làn như hiện nay; `risks:` quyết định bậc | L1: dòng CHECKS có loại `model` |
| **2. Direction** | AI viết, con người đọc sau | Viết luật theo điều *người gọi nhìn thấy*, không theo trạng thái bên trong. Trả lời câu hỏi "một bản lười biếng có thể trả về gì mà vẫn đạt?" | RULES, ASSUMPTIONS, CHECKS; L1 thêm mô hình tham chiếu; L2 thêm `Spec.lean` |
| **3. Thử đặc tả** | AI | Mỗi vế của mỗi luật có một bản sai bị từ chối. L2: falsifier là định lý `¬ Spec bảnSai`. Làm yếu từng vế và xác nhận có falsifier gãy | `Falsifiers.lean` hoặc test tương ứng |
| **4. Niêm phong** | AI | Phép kiểm phải đỏ vì thiếu hành vi. L2: đỏ vì định lý chính còn `sorry` | commit `freeze(<slug>)` |
| **5. Build** | AI | Viết mã trước, thử và so khớp trước, chứng minh sau. Đẩy phần heuristic ra ngoài chứng minh và chỉ kiểm kết quả của nó | mã, `Proof.lean` |
| **6. Verify** | AI | Niêm phong còn nguyên; các cổng ở mục 6; đọc residue; viết dòng `trust:` | `EVIDENCE`, commit `verify(<slug>)` |
| **7. Xem lại** | Con người | Đọc theo thứ tự: HARD-STOP, giả định đắt nhất, `trust:`, các lần refreeze *lỏng hơn*, rồi đặc tả | duyệt PR |
| **8. Vận hành** | Đội vận hành | Dùng luật làm tín hiệu theo dõi; với L1 và L2, phát lại nhật ký thật qua mô hình | `observes:`; lỗi lọt mở task `fixes:` |

**Khi sửa hợp đồng.** Mỗi commit `refreeze` ghi một trong hai nhãn:

- `keeps`: hợp đồng mới vẫn từ chối mọi bản mà hợp đồng cũ từ chối. L2 phải có định lý `SpecMới s → SpecCũ s`. L0 và L1 phải giữ nguyên mọi phép kiểm cũ.
- `weakens`: mọi trường hợp còn lại, gồm cả khi không chứng minh được. Nhãn này lên đầu báo cáo để con người quyết định.

Đây là chỗ ADD hiện chưa có gì: `refreeze` cho thấy hợp đồng *đã* đổi, nhưng không cho biết nó đổi theo hướng nào.

**Khi chứng minh bị kẹt.** PLAN đặt trần số lần build. Tới trần thì `refreeze` hạ xuống L1, ghi rõ mục tiêu còn mở, và verdict cao
nhất là RISK-ACCEPTED. Không được thêm tiên đề hay làm yếu luật để thoát ra.

## 6. Cổng Verify của L2

Bốn lệnh cùng phải thoát với mã 0, và không cần engine nào của ADD:

```bash
git diff --exit-code "$F" HEAD -- .add/tasks/<slug>.md lean/lakefile.toml lean/lean-toolchain \
  lean/Spec.lean lean/Falsifiers.lean lean/Audit.lean tests/differential.py   # niêm phong
(cd lean && lake build && lake env lean --run Audit.lean)   # đúng mệnh đề, không sorry, không tiên đề lạ
(cd lean && lake env leanchecker Proof Falsifiers)          # kernel kiểm lại từ đầu
python tests/differential.py --traces 100000                # mã sản phẩm khớp mô hình
```

- `Audit.lean` đọc file đã biên dịch như dữ liệu, nên mã của agent không chạy bên trong nó. Bản mẫu 27 dòng ở phụ lục.
- `lakefile.toml` và `lean-toolchain` cũng phải niêm phong, vì chúng quyết định cái gì được build.
- Trên CI, đặt các cổng này ở một job riêng, chỉ chạy khi thư mục `lean/` hoặc lõi tương ứng thay đổi, và lưu cache bộ công cụ theo phiên bản.
- Phạm vi bảo vệ là agent *bất cẩn hoặc tìm đường tắt*, giống tuyên bố của Rattle. Quy trình này không chống được người cố ý phá hoại
  file build hoặc máy build.

Dòng `trust:` trong EVIDENCE nói phần nào chưa được bảo đảm. Ví dụ:

```
evidence: L2 · Spec impl: mọi chuỗi thao tác · invite.py: 100.000 chuỗi, seed 1, 0 lệch
trust: đặc tả đúng ý định (người đọc: <tên>) · kernel Lean 4.32.0 · bộ sinh chuỗi: 5 người dùng, 0–12 thao tác
not covered: hai yêu cầu đồng thời · đồng hồ chạy lùi · lưu xuống CSDL
```

## 7. Thay đổi đề xuất cho ADD

Ràng buộc hiện có: `SKILL.md` đang ở đúng trần 200 dòng, phương pháp gồm đúng bốn file tham chiếu, và không phát hành engine.
Vì thế không có file tham chiếu thứ năm và không có script mới trong gói.

| Nơi sửa | Nội dung | Dòng thêm (ước tính) |
|---|---|---|
| `SKILL.md` | CHECKS thêm loại `model`; `refreeze` thêm nhãn; EVIDENCE thêm `trust:` | 0, phải cắt bù |
| `references/evidence.md` | Thang bằng chứng, cách so khớp ở L1, các cổng L2 và mẫu `Audit.lean` | khoảng 60 |
| `references/format.md` | Ví dụ `trust:` và nhãn refreeze | khoảng 6 |
| `add-method/tests/` | Guard cho từng luật mới; ba cây skill giống hệt nhau | – |

Dự án này đã rút ra rằng một luật chỉ bám khi nó gắn với thứ mô hình *phải viết*. Vì vậy mỗi ý ở trên là một dòng cụ thể trong
PLAN, commit hoặc EVIDENCE, không phải lời khuyên.

## 8. Lộ trình và điều kiện dừng

| Đợt | Task | Điều kiện hoàn thành |
|---|---|---|
| **A. Không cần Lean** | `trust-line`, `refreeze-direction`, `reference-model` (L1) | Trên bộ bài mà bản cài đặt dễ nghĩ ra nhất lại sai, L1 bắt nhiều lỗi cấy hơn ADD 4.1 |
| **B. Thí điểm Lean** | `proof-gates` (mục 6), `proof-fixtures` (3 bài: phân quyền, số dư, chuyển đổi dữ liệu) | Cả 7 đường tắt ở mục 3 bị chặn trong CI |
| **C. Quyết định** | `proof-yield`: so L1 với L2 trên cùng bộ bài | Có số liệu để giữ hoặc cắt L2 |

Ngưỡng dừng, là đề xuất cần chủ dự án chốt trước khi đo:

- **Cắt L1** nếu nó không bắt thêm lỗi cấy nào, hoặc làm chi phí mỗi task tăng quá 30% so với ADD 4.1.
- **Không đưa L2 vào skill** nếu nó không tìm thêm được lỗi nào so với L1 trên các bài ở đợt B. Khi đó phần Lean ở lại làm tài liệu.
- **Dừng hẳn** nếu tỷ lệ PASS sai không giảm. Đây là chỉ số chính: số task báo PASS nhưng trượt bộ kiểm ẩn.

ADD 4.1 hiện tốn khoảng 1,8 lần chi phí so với Claude Code thuần trên SWE-bench Lite. Mọi thứ thêm vào vì vậy phải là tuỳ chọn theo rủi ro.

## 9. Những gì không làm

- **Không viết lại mã sản phẩm sang Lean hay Rattle.** Chỉ phần lõi thuần mới có mô hình.
- **Không mô hình hoá chính quy trình ADD bằng Lean.** Người thực hiện quy trình là mô hình ngôn ngữ, nên định lý sẽ nói về một
  cỗ máy không ai chạy.
- **Không coi chứng minh là thay thế cho residue bảo mật.** Đặc tả không nói gì về bí mật trong log, kênh kề hay cấu hình triển khai.
- **Không gọi kết quả là "đã được chứng minh" khi mới chứng minh mô hình.** Verdict phải nói đủ cả hai vế như bảng ở mục 4.

## 10. Chủ dự án cần quyết định

Đã chốt ngày 22/12/2026: mở milestone `evidence-without-lean` cho đợt A và giữ ngưỡng chi phí 30%. Còn lại:

1. Ngân sách để đo đợt A so với ADD 4.1 (task `model-check-yield`).
2. Ba bài thí điểm Lean của đợt B lấy từ dự án thật nào. Câu hỏi này chờ được đến khi có số liệu của đợt A.

## Phụ lục: `Audit.lean`

Bản đã chạy trong thử nghiệm, rút gọn còn một định lý. Dự án thay tên module, `claim` và danh sách định lý.

```lean
import Lean
open Lean

partial def axiomsOf (env : Environment) : List Name → NameSet → List Name → List Name
  | [], _, acc => acc
  | n :: todo, seen, acc =>
    if seen.contains n then axiomsOf env todo seen acc else
    let seen := seen.insert n
    match env.find? n with
    | none => axiomsOf env todo seen (n :: acc)
    | some c =>
      let acc := match c with | .axiomInfo _ => n :: acc | _ => acc
      let used := c.type.getUsedConstants ++ ((c.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[]
      let ctors := match c with | .inductInfo i => i.ctors | _ => []
      axiomsOf env (used.toList ++ ctors ++ todo) seen acc

def main : IO UInt32 := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := `Invite.Proof}, {module := `Invite.Falsifiers}] {}
  let mut bad := false
  let claim := mkApp (mkConst `Invite.Spec) (mkConst `Invite.impl)
  match env.find? `Invite.impl_correct with
  | some (.thmInfo t) => unless t.type == claim do bad := true; IO.println "states something else"
  | _ => bad := true; IO.println "not a theorem"
  for n in [`Invite.impl_correct] do   -- và mọi định lý falsifier
    let extra := (axiomsOf env [n] {} []).filter fun a => ![``propext, ``Classical.choice, ``Quot.sound].contains a
    unless extra.isEmpty do bad := true; IO.println s!"{n} rests on {extra}"
  return if bad then 1 else 0
```

Không dùng `collectAxioms` có sẵn cho việc này. Với module đã import, hàm đó đọc danh sách tiên đề được tính sẵn trong file biên dịch,
nên tự duyệt lại cây phụ thuộc an toàn hơn.
