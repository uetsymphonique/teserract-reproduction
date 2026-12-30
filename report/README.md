# Báo cáo

Bản báo cáo cho bài tập giữa kỳ môn Quản lý dữ liệu, tái lập TESSERACT
Extended. Thư mục này tự chứa: sửa markdown rồi chạy hai lệnh là ra
`latex/report.tex` mới.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `md/` | Nguồn thật của báo cáo. Sáu chương cộng mục lục và danh mục tham khảo |
| `md/terminology.md` | Quy ước thuật ngữ: từ nào giữ tiếng Anh, từ nào không được mượn |
| `latex/report.tex` | **Sinh ra tự động, đừng sửa tay.** Mọi thay đổi vào `md/` |
| `latex/citation.bib` | 40 mục, đánh số ref1–ref40 khớp với `[N]` trong markdown |
| `latex/figs/*.pdf` | Hình của bản tái lập, chép từ `results/figures/` |
| `latex/figs/paper/` | Hình gốc của bài báo, dùng để đối chiếu |
| `tools/` | Chuỗi chuyển đổi markdown sang LaTeX |

## Dựng lại

```sh
python3 tools/rewrap.py      # ngắt dòng markdown ở 78 cột
python3 tools/assemble.py    # sinh latex/report.tex
```

Chạy theo đúng thứ tự ấy, từ thư mục nào cũng được: hai script tự xác định
đường dẫn theo vị trí của chính chúng. Đặt biến môi trường
`TESSERACT_REPORT` nếu muốn trỏ sang một bản khác.

`tools/md2tex.py` là thư viện chuyển đổi, `assemble.py` gọi tới nó. Nó lo
việc đổi `[N]` thành `\cite{refN}`, `[4, ChNN §x.y]` thành
`\cite[ChNN §x.y]{ref4}`, `*chữ*` thành `\emph{chữ}`, và đổi mọi tham chiếu
"chương N" hay "phần N.M" thành `\ref`. Bảng, caption và hai hình TikZ nằm
trong `assemble.py`.

## Vẽ lại hình

Hình xuất PDF vector ở đúng bề ngang nó chiếm trên trang, bảng
`PAGE_FRACTION` trong `src/tesseract_repro/core/plotting.py` giữ các tỉ lệ
ấy. Nhờ vậy nhãn giữ nguyên cỡ điểm thay vì bị `\includegraphics` thu nhỏ.

Mọi script hình đều nhận cờ `--replot`: vẽ lại từ kết quả đã lưu trong
`results/`, không nạp tập dữ liệu và không huấn luyện gì. Mỗi hình mất
khoảng năm giây thay vì một trăm.

```sh
python experiments/fig07_algorithm1.py --replot --model drebin --scenarios a b c
```

Sau khi vẽ lại, chép sang đây:

```sh
cp results/figures/<ten>.pdf report/latex/figs/
```

## Còn thiếu

Logo trường, `latex/figs/uet.jpg`. Trang bìa tham chiếu tới nó nên chưa
biên dịch được nếu không có.
