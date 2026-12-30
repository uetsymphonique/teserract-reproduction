# Introduction

## Motivation

Trong gần một thập kỷ, các công bố về phát hiện malware bằng machine learning
liên tục báo cáo mức hiệu năng gần như hoàn hảo, từ Drebin [5] tới các mô hình
*deep learning* kế tiếp [6]. Chính bài báo được phân tích ở đây,
TESSERACT [1], mở đầu bằng nhận xét rằng F1-score trong nhiều nghiên cứu đạt
tới ngưỡng 0,99. Nếu đọc đúng như những con số ấy phát biểu thì bài toán coi
như đã được giải xong.

Hiệu năng quan sát được khi triển khai thật lại thấp hơn nhiều so với những
con số ấy. Các classifier này suy giảm nhanh khi gặp dữ liệu mới, vì hệ điều
hành, thư viện và kỹ thuật tấn công đều thay đổi liên tục — hiện tượng
*concept drift* [10]. Bài báo [1] đo được rằng khi loại bỏ các thiên lệch
trong thiết kế thực nghiệm, hiệu năng thực có thể giảm tới 50 % so với con số
công bố.

Khoảng cách giữa 0,99 và một nửa của nó không sinh ra từ thuật toán. Nó sinh
ra từ cách tập dữ liệu đánh giá được xây dựng: lấy mẫu theo tỉ lệ nào, chia
train/test theo trục thời gian nào, nhãn lấy từ nguồn nào và tại thời điểm
nào. Đó là các quyết định quản lý dữ liệu, không phải quyết định mô hình hoá.
Và vì chúng nằm ở khâu chuẩn bị dữ liệu chứ không nằm trong mô hình, chúng
thường không được ghi lại, không được kiểm tra, và không xuất hiện trong bất
kỳ *artifact* nào — tức sản phẩm cụ thể công bố kèm bài báo, chẳng hạn tập dữ
liệu, mã nguồn hay bảng số liệu — mà người đọc có thể đối chiếu.

Một classifier là một hàm số và được đánh giá như một hàm số. Nhưng thứ quyết
định con số đánh giá lại là tập dữ liệu đánh giá, và nó không phải hàm số. Nó
có nguồn gốc, có tiêu chí lọc, có mô tả đi kèm, có vòng đời, và hỏng được theo
những cách mà bản thân mô hình không phát hiện ra. Nói về nó cần những khái
niệm không thuộc machine learning mà thuộc quản lý dữ liệu, và chúng đã được
DAMA-DMBOK [4] định nghĩa sẵn; chương 1 trình bày các khái niệm ấy.

Bài báo được phân tích trong báo cáo này có tên đầy đủ là *TESSERACT:
Eliminating Experimental Bias in Malware Classification across Space and
Time*. Cùng một cái tên được dùng cho ba khái niệm không quy về nhau được: bài
báo, phương pháp mà nó đề xuất, và framework mã nguồn mở mà nó phát hành. Công
trình này được công bố ở hai bản khác nhau. Bản hội nghị [2] do Feargus
Pendlebury, Fabio Pierazzi, Roberto Jordaney, Johannes Kinder và Lorenzo
Cavallaro công bố tại USENIX Security Symposium 2019, trang 729–746. Bản mở
rộng [1] đưa lên arXiv với số hiệu 2402.01359 từ tháng 2 năm 2024, phiên bản
v2 ngày 9 tháng 4 năm 2025; nhóm tác giả tăng lên tám người với sự tham gia
của Zeliang Kan, Shae McFadden và Daniel Arp. Các tác giả thuộc University
College London, King's College London, Royal Holloway University of London,
LMU Munich và HiddenLayer.

Báo cáo này lấy *bản mở rộng [1] làm đối tượng phân tích*, và chỉ dẫn bản hội
nghị [2] khi cần đối chiếu giữa hai bản. Phân biệt hai bản không phải chuyện
hình thức. Bản mở rộng gấp đôi quy mô dữ liệu, kéo dài khung thời gian từ ba
năm lên năm năm, thay MaMaDroid bằng DeepDrebin, và thêm hai case study ngoài
Android. Đáng kể hơn cả, nó *rút lại một kết luận của bản 2019* về
*robustness* của mô hình *deep learning*. Mọi con số mà chương 4 đem đối chiếu
đều lấy từ bản mở rộng.

## Research Challenges and Research Problem

Bài báo [1] không coi thiên lệch thực nghiệm là sơ suất cá biệt của vài công
trình mà quy nó về hai nguyên nhân có tính hệ thống: các nguồn thiên lệch đánh
giá chưa được biết rộng rãi, và việc đưa yếu tố thời gian vào làm kết quả
không còn so sánh được với công trình khác bằng những metric quen thuộc. Cộng
thêm bài toán lớp thiểu số, đó là ba thách thức mà [1] đặt ra cho mình. Không
thách thức nào là bài toán mô hình hoá; cả ba nằm ở khâu dữ liệu: dữ liệu nào
được đưa vào, theo trục thời gian nào, và theo tỉ lệ nào.

**Thứ nhất: người làm thực nghiệm không biết thiên lệch tồn tại.** Thiên lệch
không gian là giả định không thực tế về tỉ lệ goodware/malware; thiên lệch
thời gian là việc chia tập huấn luyện và tập kiểm thử sai theo trục thời gian.
Cả hai đều không làm chương trình báo lỗi, nên người mắc phải chúng không có
dấu hiệu nào để nhận ra.

**Thứ hai: không có metric chung cho các thực nghiệm có tính tới thời gian.**
Một phép đánh giá tôn trọng trục thời gian cho ra một chuỗi điểm đo kéo dài
nhiều tháng chứ không phải một con số, và mỗi nhóm nghiên cứu tóm tắt chuỗi đó
theo cách riêng. Hai công trình cùng lĩnh vực vì thế không còn đặt cạnh nhau
được.

**Thứ ba: malware là lớp thiểu số và không có quy trình chọn tỉ lệ huấn
luyện.** Tỉ lệ trong tập kiểm thử bị khoá vì phải phản ánh thực tế; tỉ lệ
trong tập huấn luyện thì không bị ràng buộc gì, nhưng cũng không có cơ sở nào
để chọn, nên trên thực tế nó là một quyết định ngầm.

Bài toán mà [1] rút ra từ ba thách thức đó là bài toán thiết kế thực nghiệm,
không phải bài toán xây dựng classifier tốt hơn. Cho một tập dữ liệu hai lớp
mà mỗi mẫu mang một mốc thời gian, phải chia huấn luyện và kiểm thử theo trục
thời gian như thế nào, tóm tắt kết quả bằng metric nào, và chọn tỉ lệ lớp ra
sao, để con số thu được phản ánh đúng hiệu năng khi triển khai thật và đặt
cạnh được kết quả của công trình khác. Bài báo thêm vào đó một ràng buộc về
quy trình: dù người làm thực nghiệm có sẵn nhãn của tập kiểm thử, mọi phép
đánh giá và mọi bước tinh chỉnh đều phải tiến hành như thể những nhãn đó chưa
biết. Phần 3.1 phát biểu đầy đủ bài toán này.

Đặt vào quản lý dữ liệu, đây là bài toán về điều kiện hợp lệ của một tập dữ
liệu đánh giá. Tập dữ liệu phải được định nghĩa theo đúng tổng thể nơi hệ
thống sẽ chạy; mọi phép chia trên nó phải tôn trọng trục thời gian; và tỉ lệ
lớp đã dùng phải được ghi lại, vì tỉ lệ ấy vừa là thuộc tính của dữ liệu vừa
là tham số của thuật toán. Ràng buộc về quy trình thì khác hẳn ba điều trên:
nó không nằm trong dữ liệu nên không để lại dấu vết nào. Cùng một tập dữ liệu
cho kết quả hợp lệ hay không hợp lệ tuỳ người làm có tôn trọng nó hay không,
và người đọc không kiểm tra được điều đó từ những gì được công bố.

Cả ba thách thức đều có tên gọi và cách xử lý sẵn có trong quản lý dữ liệu,
nên chúng không phải vấn đề riêng của lĩnh vực an toàn thông tin mà là biến
thể của ba vấn đề dữ liệu đã được mô tả từ trước: nguồn gốc và độ tin cậy của
nhãn, sự suy giảm giá trị của dữ liệu theo thời gian, và việc thiếu một quy
ước chung để hai nhóm khác nhau báo cáo kết quả theo cùng một metric.

## Objective and Contents

Xuất phát từ việc các nguồn thiên lệch thực nghiệm chưa được nhận diện và chưa
có cách kiểm, [1] tập trung vào thiết kế phép đánh giá chứ không vào việc xây
dựng một classifier tốt hơn. Bài báo lấy Drebin [5] và DeepDrebin [6] làm hai
*baseline* trên tập dữ liệu AndroZoo [9], rồi mở rộng cách đánh giá hai mô
hình ấy thành một quy trình có tính tới trục thời gian và tỉ lệ lớp thực tế.

Mục tiêu trung tâm là làm cho con số đo được trong phòng thí nghiệm phản ánh
đúng hiệu năng khi triển khai, và làm cho kết quả của hai công trình khác nhau
đặt cạnh nhau được. Để đạt mục tiêu ấy, [1] định lượng tác động của thiên lệch
không gian và thiên lệch thời gian lên hiệu năng công bố, phát biểu điều kiện
hợp lệ của một phép đánh giá dưới dạng ràng buộc kiểm được trên chính tập dữ
liệu, định nghĩa một metric tóm tắt hiệu năng theo thời gian, và cài đặt cả ba
thứ đó thành công cụ dùng lại được. Toàn bộ phương pháp được đánh giá trên
AndroZoo giai đoạn 2014–2018, cùng hai case study EMBER [7] và Hidost [8].

Để đạt các mục tiêu đó, bài báo được tổ chức quanh các nhiệm vụ sau:

- Dựng bối cảnh phân loại malware trên Android, gồm hai *baseline* classifier,
  tập dữ liệu AndroZoo và cách ước lượng tỉ lệ malware ngoài thực tế.
- Nhận diện thiên lệch không gian và thiên lệch thời gian, rồi đo tác động của
  chúng lên hiệu năng công bố.
- Phát biểu ba ràng buộc thực nghiệm, định nghĩa metric AUT, và đưa ra thuật
  toán chọn tỉ lệ malware cho tập huấn luyện.
- Kiểm phương pháp ngoài phạm vi Android bằng hai case study trên Windows PE
  và PDF.
- So sánh ba nhóm biện pháp làm chậm *time decay* theo cả hiệu năng lẫn chi
  phí.
- Phát hành framework TESSERACT mã nguồn mở để nhóm khác áp dụng lại quy trình
  đánh giá.

## Contribution Highlights

Bài báo [1] tự phát biểu ba đóng góp. Hai đóng góp đầu trả lời trực tiếp ba
thách thức đã nêu ở trên; đóng góp thứ ba là điều kiện để hai đóng góp kia
dùng được. Chương 2 đặt từng đóng góp cạnh khoảng trống nghiên cứu mà nó lấp
vào.

**Nhận diện hai nguồn thiên lệch và định lượng tác động của chúng.** Thiên
lệch không gian và thiên lệch thời gian được gọi tên, kiểm chứng trên 259.230
ứng dụng Android trải năm năm, và đo được là có thể làm hiệu năng giảm tới một
nửa so với con số công bố. Công trình trước đó hoặc chỉ đưa hướng dẫn định
tính, hoặc chỉ nêu ràng buộc thời gian, mà không đo tác động.

**Bộ công cụ để dựng một phép đánh giá đáng tin hơn.** [1] phát biểu ba ràng
buộc thực nghiệm dưới dạng bất đẳng thức kiểm được trên chính tập dữ liệu,
định nghĩa metric AUT để hai thuật toán đo trên cùng một khung thời gian so
sánh được với nhau, và đưa ra một thuật toán tinh chỉnh tỉ lệ malware trong
tập huấn luyện khi tỉ lệ ấy không bị ràng buộc bởi thực tế. Bước chuyển ở đây
là từ lời khuyên sang artifact kiểm tra được.

**Framework TESSERACT mã nguồn mở.** Không có công cụ thì ràng buộc và metric
vẫn chỉ là văn bản. Bài báo phát hành *tesseract-ml* như một công cụ tích hợp
sẵn ba ràng buộc và metric AUT, kèm mã của toàn bộ thực nghiệm trong
*tesseract-journal-experiments*, để nhóm khác áp dụng mà không phải dựng lại
pipeline đánh giá.

## Outline

Bốn chương tiếp theo được bố trí như sau.

- **Chương 1 — Background.** Các khái niệm Data Management được dùng xuyên
  suốt, những chương của DAMA-DMBOK mà báo cáo neo vào, và những khái niệm
  phát hiện malware mà bài báo dựa vào, gồm hai *baseline* cùng không gian đặc
  trưng của chúng.
- **Chương 2 — Related Work.** Đọc lại phần related work của [1] từ góc nhìn
  quản lý dữ liệu, xác lập lại khoảng trống mà [1] tự đặt mình vào so với các
  công trình đi trước.
- **Chương 3 — TESSERACT.** Trình bày bài toán mà [1] đặt ra, ba ràng buộc
  thực nghiệm cùng dạng hình thức của chúng, metric AUT và Algorithm 1, ba
  biện pháp giảm nhẹ mà bài báo so sánh, và dữ liệu của ba domain mà nó thực
  nghiệm trên.
- **Chương 4 — Experiments.** Mô tả bố trí thực nghiệm và dữ liệu dùng để đối
  chiếu, rồi trình bày tám thực nghiệm E1 tới E8, mỗi thực nghiệm đặt con số
  của bản tái lập cạnh con số đã công bố, và khép lại bằng các giới hạn của
  chính bản tái lập.
