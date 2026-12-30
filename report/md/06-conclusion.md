# Conclusion

## Discussion and Assumptions

Mục *Discussion* của [1] dành riêng cho những điều kiện mà phương pháp đặt ra
và những giả định mà nó dựa vào. Phần này trình bày lại bảy điểm ấy, vì chúng
xác định phạm vi mà ba ràng buộc và metric AUT có hiệu lực. Bảy điểm không
cùng một dạng: vài điểm nới một ràng buộc cho trường hợp mà phát biểu gốc chưa
phủ, vài điểm nêu một giả định mà nếu nó sai thì kết luận đi kèm cũng sai, và
vài điểm để ngỏ một câu hỏi.

**Mở rộng C1 cho dữ liệu cũ.** C1 như phát biểu ở phần 3.2 chỉ cho phép kiểm
thử trên dữ liệu mới hơn tập huấn luyện. Có tình huống hợp lệ đi ngược lại:
một hãng diệt virus có thể cố ý huấn luyện trên mối đe doạ mới để kiểm xem mô
hình còn nhận ra được những mối đe doạ cũ nhưng vẫn còn liên quan hay
không. [1] nêu dạng sửa của ràng buộc cho trường hợp hai khung thời gian kiểm
thử nằm hai phía tập huấn luyện:

$$\mathit{time}(s_j) < \mathit{time}(s_i) < \mathit{time}(s_k),
\quad \forall\, s_i \in \mathit{Tr},\; \forall\, s_j, s_k \in \mathit{Ts}$$

Dạng sửa ấy đặt mẫu huấn luyện $s_i$ nằm giữa, còn hai khung kiểm thử chứa
$s_j$ và $s_k$ nằm về hai phía của nó trên trục thời gian, nên tri thức tương
lai vẫn không rò sang giai đoạn huấn luyện. Bài báo không giải quyết trường
hợp này mà ghi nhận nó là câu hỏi còn mở.

**Tổng quát sang miền an toàn thông tin khác.** Bài báo [1] trình bày phương
pháp trên ba miền nhưng cho rằng nó áp được cho mọi lĩnh vực an toàn thông tin
dùng học máy, với điều kiện chỉnh vài tham số riêng của miền như độ mịn thời
gian và độ dài kỳ kiểm thử. Bài báo coi việc phải chỉnh những tham số ấy là
đặc tính vốn có của phương pháp chứ không phải hạn chế. Điều kiện thực sự nằm
ở dữ liệu: muốn dùng được thì phải có tập dữ liệu lớn kèm mốc thời gian, phải
biết tỉ lệ lớp ngoài thực tế, và phải có mã hoặc mô tả đủ chi tiết để dựng lại
các baseline. Lập luận này nhất quán với cách Data Quality hiểu chất lượng:
một bộ quy tắc không mang theo ngưỡng cố định mà phải được thể hiện lại trong
từng bối cảnh, nên việc phải chỉnh tham số theo miền là hệ quả của định nghĩa
chứ không phải khiếm khuyết của phương pháp [4, Ch13 §1.3.1]. Ba điều kiện kia
thì thuộc về phía dữ liệu chứ không phải phía thuật toán, và chúng là thứ phải
có sẵn trước khi bất kỳ phép đánh giá nào bắt đầu [4, Ch13 §2.1].

**Ước lượng σ̂ theo từng miền.** Xác định đúng tỉ lệ malware trong một miền là
việc khó, và [1] không coi con số 10 % của mình là lời giải chung. Bài báo kêu
gọi thêm các nghiên cứu đo đạc và việc chia sẻ dữ liệu để có được tham số thực
tế cho từng miền an toàn thông tin khác nhau. Về bản chất σ̂ là tham số của
phép đánh giá chứ không phải thuộc tính đọc được từ tập dữ liệu: nó ước lượng
một tính chất của tổng thể nơi hệ thống sẽ chạy. Vì vậy tiêu chí dùng để định
nghĩa tổng thể ấy phải được ghi lại [4, Ch02 §3.4.4], và giá trị đã dùng phải
đi kèm kết quả dưới dạng operational metadata [4, Ch12 §1.3.2.3].

**Giả định nhãn đúng.** Bài báo [1] giả định nhãn trong các tập dữ liệu nó
dùng là chính xác. Giả định này không hiển nhiên: Miller và cộng sự cho thấy
các *antivirus engine* đôi khi đổi kết luận theo thời gian, nên một mẫu từng
được coi là lành tính có thể bị gán lại thành độc hại [12]. Lý do [1] vẫn chấp
nhận giả định là cùng nghiên cứu ấy cho thấy kết quả VirusTotal ổn định lại
sau khoảng một năm, mà dữ liệu của bài dừng ở tháng 12 năm 2018. Bài báo để
ngỏ hướng tích hợp các phương pháp xử lý *noisy oracle*, tức nguồn gán nhãn có
sai sót. Cách lập luận ở đây đúng là cách Data Quality định nghĩa chất lượng:
không phải nhãn đúng tuyệt đối, mà nhãn đủ tin cậy cho mục đích đang xét trong
khoảng thời gian đang xét [4, Ch13 §1.3.1].

**Mốc thời gian trong tập dữ liệu.** Đây là điểm mà [1] viết kỹ nhất, và nó
trực tiếp liên quan tới E8. Bài báo lấy *dex_date* theo khuyến nghị của nhóm
Allix và cộng sự [25], rồi tự kiểm chứng bằng cách tải lại báo cáo VirusTotal
cho 25.000 ứng dụng, khoảng 10 % tập dữ liệu, và xác nhận thuộc tính
*first_seen* luôn trùng *dex_date* trong khoảng thời gian đang xét. Giới hạn
của phép kiểm ấy là giới hạn số lần gọi API chứ không phải thiết kế. Từ đó [1]
đưa ra khuyến nghị chung: trước khi phân tích, hãy làm sạch mốc thời gian,
chọn mốc đáng tin nhất trong số các mốc sẵn có, và loại những mẫu có mốc bất
khả thi, chẳng hạn quá cũ hoặc nằm ở tương lai, vì chúng thường là hậu quả của
lỗi phân tích cú pháp. Bài báo cũng đề nghị cộng đồng báo ngay cho người duy
trì tập dữ liệu khi phát hiện mốc thời gian mâu thuẫn. Những gì [1] khuyến
nghị ở đoạn này không còn là phương pháp đánh giá nữa mà là một chuẩn dữ liệu
kèm quy trình, thứ mà DAMA-DMBOK coi là hoạt động thường trực cần được bảo trợ
chứ không phải việc làm một lần [4, Ch03 §2.13]. Hướng làm sạch dữ liệu này về
sau được [3] theo đuổi thành một công trình riêng.

***Robustness* của classifier.** Bài báo [1] chỉ phân tích hai mô hình, một
truyền thống và một học sâu, nên không loại trừ khả năng có mô hình khác giữ
được hiệu năng cao ngay cả khi đã khử thiên lệch không gian và thời gian. Bài
báo nói rõ đó chính là điều mà nghiên cứu về phân loại mã độc nên nhắm tới, và
vai trò của TESSERACT là cung cấp cơ chế đánh giá không thiên lệch để công
việc ấy diễn ra được.

**Quan hệ với adversarial ML.** Hai hướng cùng nói về *robustness*, và [1] mô
tả adversarial ML như một kịch bản *concept drift* trường hợp xấu nhất được
tạo ra có chủ đích. Thứ tự giữa hai vấn đề là điều bài báo muốn nhấn: thiên
lệch thực nghiệm phải được xử lý trước, vì nếu không thì mọi đánh giá về biện
pháp chống adversarial đều đặt trên một phép đo đã sai từ đầu.

## What the Paper Concludes

Kết luận của [1] gồm bốn phát biểu. Thứ nhất, bài báo xác định hai dạng thiên
lệch thực nghiệm, một theo thời gian và một theo không gian, rồi đề xuất ba
ràng buộc, một metric và một thuật toán tinh chỉnh để xử lý chúng. Thứ hai,
nhóm tác giả cài đặt phương pháp thành một công cụ nguồn mở. Thứ ba, bài báo
chứng minh rằng hai dạng thiên lệch ấy tồn tại phổ biến trong các bài toán
phát hiện, và cho thấy phương pháp bộc lộ được hiệu năng thật vốn bị che đi
bởi cách bố trí thực nghiệm sai trong bối cảnh dữ liệu không dừng. Thứ tư, bài
báo khẳng định phương pháp là điều kiện cần để so sánh các giải pháp với nhau,
đặc biệt khi so các chiến lược làm chậm *time decay*.

Bài báo [1] rút ra ba điều cụ thể cho người đọc. Metric AUT cho phép đo
*robustness* nội tại của một classifier trước *time decay*, điều đặc biệt có
ích trong những tình huống triển khai mà huấn luyện lại thường xuyên là bất
khả thi vì chi phí tài chính hoặc tính toán. Thực nghiệm của bài cho thấy ngay
cả khi có huấn luyện lại, classifier vẫn có thể không giữ được hiệu năng ổn
định, nên việc huấn luyện lại và tinh chỉnh định kỳ là cần thiết chứ không
phải tuỳ chọn. Và việc cho phép chọn độ mịn thời gian cùng độ dài cửa sổ quan
sát $\tau$ giúp so sánh *robustness* của các thuật toán trên những khung thời
gian cụ thể, chẳng hạn ba tháng sắp tới, mà vẫn giữ được tính không thiên
lệch.

Bài báo khép lại bằng một lời kêu gọi chứ không phải một tuyên bố kết quả:
mong rằng các công trình sau về phân loại mã độc sẽ dùng phương pháp này để
tạo ra kết quả thực tế, so sánh được và không thiên lệch, và mong cộng đồng áp
dụng nó để đánh giá tác động của thiên lệch thời gian và thiên lệch không gian
trong mọi miền an toàn thông tin có *concept drift*.

Hình thức của câu kết ấy đáng chú ý hơn nội dung của nó. Một chuẩn chỉ có hiệu
lực khi có một *authority* đứng sau việc thực thi nó, vì chỉ khi đó các quá
trình dùng chuẩn mới cho ra kết quả nhất quán [4, Ch03 §2.13]. Cộng đồng
nghiên cứu không có authority nào như vậy, nên [1] không thể kết thúc bằng một
quy định mà chỉ có thể kết thúc bằng một lời mời. Điều này giải thích vì sao
bài báo kể framework mã nguồn mở ngang hàng với ràng buộc và metric trong danh
sách đóng góp: một công cụ chạy được là cơ chế thúc đẩy tuân thủ duy nhất khả
dụng trong hoàn cảnh ấy, vì nó khiến việc theo chuẩn rẻ hơn việc không theo.
Mức độ mà cơ chế ấy thực sự hoạt động là thứ chương 4 đã đo, khi dựng lại các
kết quả bằng chính công cụ đó.

Đọc toàn bộ phần kết luận ấy từ phía quản trị dữ liệu thì thấy [1] làm đúng
một việc: biến những điều kiện vốn nằm trong phần mô tả phương pháp thành quy
tắc kiểm được, và quy tắc chất lượng kiểm được chính là dạng metadata mà Data
Quality đòi hỏi phải quản lý như một tài sản [4, Ch13 §2.7.1]. Những điều kiện
ấy vì vậy không còn là chú thích đi kèm phần mô tả phương pháp mà trở thành
một phần của đặc tả dữ liệu, thứ mà bất kỳ đánh giá nào muốn tự nhận là theo
TESSERACT đều phải thoả.

Phần còn thiếu nằm ở phía ngược lại. Ba ràng buộc và metric AUT được ghi thành
quy tắc, nhưng các tham số mà chính chúng phụ thuộc vào thì không: danh sách
10.000 chỉ số đặc trưng còn lại sau bước rút gọn, thời điểm quét VirusTotal
của mỗi nhãn, seed của phép hạ mẫu goodware, và quy tắc lọc đã đưa tập EMBER
của bài về tỉ lệ malware 36,7 %. Cả bốn đều là operational metadata theo đúng
định nghĩa, tức chi tiết của việc xử lý và truy cập dữ
liệu [4, Ch12 §1.3.2.3], và cả bốn đều là chỗ chương 4 dừng lại được: thiếu
danh sách đặc trưng thì cùng một mẫu cho hai vector đầu vào khác nhau, thiếu
thời điểm quét thì nhãn không dựng lại được, thiếu seed thì φ* dao động một
tới hai bước lưới, và thiếu quy tắc lọc thì tập dữ liệu EMBER không dựng lại
được. Khoảng cách giữa hai nhóm ấy, quy tắc thì công bố còn tham số sinh ra
chúng thì không, giải thích phần lớn các ô lệch của chương 4.
