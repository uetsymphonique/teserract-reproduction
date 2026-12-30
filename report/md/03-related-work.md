# 2. Related Work

Thiên lệch thực nghiệm trong đánh giá hệ thống an toàn thông tin không phải
phát hiện của [1]. Nó đã được nêu từ trước dưới nhiều tên gọi, ở nhiều lĩnh
vực, và với những mức độ cụ thể rất khác nhau — từ nhận xét về việc chọn
metric, qua các bộ hướng dẫn thực hành, tới một ràng buộc hình thức về trục
thời gian. Điều [1] tuyên bố là mới không phải việc nhận ra vấn đề, mà là việc
đo nó và đưa ra giải pháp kiểm tra được.

## 2.1 Experimental Bias in Security Evaluations

*Base-rate fallacy* [15] là dạng thiên lệch thực nghiệm được biết tới sớm nhất
trong an toàn thông tin. Nó chỉ ra giới hạn của TPR và FPR khi hai lớp lệch
nhau nhiều: trong phát hiện xâm nhập mạng, nơi phần lớn lưu lượng là lưu lượng
bình thường, một FPR thấp cỡ 1 % vẫn có thể ứng với hàng triệu cảnh báo sai
trong khi số cảnh báo đúng chỉ vài nghìn. [1] phân biệt công trình của mình
với mạch này ở một điểm: *base-rate fallacy* nói rằng một số metric gây hiểu
nhầm, còn các bố trí thực nghiệm mà [1] chỉ ra thì sai bất kể dùng metric nào,
kể cả khi metric đã chọn đúng. Một nhánh khác nhấn mạnh việc chọn metric cho
đúng để khỏi diễn giải sai kết quả, chẳng hạn các phân tích cho thấy đường
cong ROC gây hiểu nhầm trên tập dữ liệu mất cân bằng [31, 32].

Một mạch khác là các bộ hướng dẫn thực hành cho thực nghiệm an toàn thông tin:
Sommer và Paxson [13], Rossow và cộng sự [14], van der Kouwe và cộng
sự [24]. [1] ghi nhận giá trị của chúng nhưng chỉ ra rằng chúng không nhắm vào
thiên lệch thời gian và thiên lệch không gian trên nền tảng Android, và rằng
làm theo chúng cũng không loại trừ hết các nguồn thiên lệch mà [1] nêu. Ví dụ
cụ thể mà bài đưa ra là Rossow và cộng sự [14] đo tỉ lệ đối tượng bị gán nhãn
sai trong các tập dữ liệu đã được dùng trước đó, nhưng không đánh giá xem sai
sót ấy ảnh hưởng thế nào tới hiệu năng của classifier.

Chỉ bản mở rộng mới phải xử lý Arp và cộng sự [18], công trình nêu mười cạm
bẫy của machine learning trong an toàn thông tin. [1] thừa nhận bốn cạm bẫy
chồng lên hai loại thiên lệch mà mình bàn: *sampling bias* và *base-rate
fallacy* chồng lên thiên lệch không gian, còn *data snooping* và *spurious
correlation* chồng lên thiên lệch thời gian. Bài giải thích rằng sự chồng lấn
này một phần là vì [18] xây trên bản phát hành TESSERACT gốc [2], và phân biệt
hai bên ở chỗ [18] đưa ra mức phổ biến, hệ quả và khuyến nghị cho từng cạm
bẫy, còn [1] đưa ra giải pháp cụ thể cho thiên lệch không-thời gian. Cần ghi
nhận thêm một chi tiết mà bài không nêu: bốn trong tám tác giả của [18] — Arp,
Pendlebury, Pierazzi và Cavallaro — cũng là tác giả của [1], nên đây không hẳn
là hai nhóm độc lập.

## 2.2 Time-aware Evaluation

Allix và cộng sự [11] là công trình đầu tiên đánh giá classifier malware có
tính tới thời gian và chỉ ra rằng kiến thức về tương lai làm hiệu năng bị thổi
phồng. Nhưng họ không đề xuất giải pháp cho việc so sánh được giữa các công
trình, và chỉ nhận ra một ràng buộc, chính là ràng buộc mà [1] gọi là C1. Cũng
nhóm tác giả ấy [25] khảo sát khoảng cách giữa kịch bản trong phòng thí nghiệm
và kịch bản ngoài thực tế, và thấy rằng tỉ lệ goodware càng cao thì hiệu năng
đo được càng thấp.

Miller và cộng sự [12] nêu khái niệm *temporal sample consistency*, tương
đương C1, nhưng không nhận ra C2 và C3, hai ràng buộc mà [1] lập luận là thiết
yếu. Họ cũng coi toàn bộ giai đoạn kiểm thử là một khoảng thời gian đồng nhất,
trong khi [1] chia nhỏ giai đoạn ấy để nhìn thấy mức *time decay*. Roy và cộng
sự [26] đặt câu hỏi nên lấy malware mới hay malware cũ làm dữ liệu huấn luyện,
và bàn tới mức suy giảm hiệu năng khi kiểm thử ở tỉ lệ sát thực tế, nhưng thực
nghiệm của họ được thiết kế không tính tới thời gian, nên theo [1] kết luận
rút ra kém tin cậy.

MaMaDroid [30] là ví dụ mà [1] dùng để cho thấy C1 một mình là chưa đủ: công
trình này tôn trọng C1 nhưng vẫn vi phạm các ràng buộc còn lại. Sau khi bản
hội nghị [2] được công bố, nhiều nghiên cứu đã áp dụng đánh giá có tính tới
thời gian để trình bày hiệu năng của mình qua các giai đoạn khác nhau. Việc
chọn hai mô hình để so sánh cũng nằm trong mạch này: [1] giữ Drebin [5] vì nó
là *baseline* phổ biến trong nghiên cứu machine learning cho an toàn thông
tin, đưa DeepDrebin [6] vào vì mô hình *deep learning* có khả năng tìm ra
không gian đặc trưng tiềm ẩn nên về nguyên tắc có thể chịu *time decay* tốt
hơn, và loại MaMaDroid khỏi phạm vi so sánh vì trong phân tích giai đoạn
2014–2016 của chính nhóm tác giả, hiệu năng của đặc trưng chuỗi Markov đã
chững lại.

Bài báo [1] nêu thêm một nhận xét chung cho cả mạch này: các công trình đi
trước đã chỉ ra một số nguồn thiên lệch thực nghiệm nhưng ít quan tâm tới mục
tiêu của classifier. Những kịch bản triển khai khác nhau có mục tiêu khác
nhau, và không phải kịch bản nào cũng nhằm tối đa hoá F1.

## 2.3 Bias Outside the Security Domain

Việc theo đuổi các phương pháp không thiên lệch không phải chuyện riêng của an
toàn thông tin. [1] ghi nhận nhiều công trình ở các lĩnh vực khác, nhưng chỉ
ra rằng vì không xuất phát từ bối cảnh an toàn thông tin, chúng chỉ chạm tới
vài khía cạnh của thiên lệch không gian và không xét tới thiên lệch thời gian.
Bài cũng lưu ý *concept drift* trong malware trên Android nghiêm trọng hơn
nhiều so với phân loại ảnh hay văn bản [21, 10].

Fawcett [27] nêu các thách thức trong lọc thư rác, trong đó một thách thức
giống thiên lệch không gian, nhưng không đưa ra giải pháp. Torralba và
Efros [28] bàn về thiên lệch tập dữ liệu trong thị giác máy tính; [1] phân
biệt bối cảnh ấy với bối cảnh an toàn thông tin ở hai điểm, là an toàn thông
tin có ít tập chuẩn hơn, và lớp âm trong phân loại ảnh có thể mở rộng tuỳ ý,
còn lớp goodware thì không. Cuối cùng, Moreno-Torres và cộng sự [29] hệ thống
hoá các dạng dataset shift và có nhắc tới *sample-selection bias*, một khái
niệm gần với thiên lệch không gian, nhưng không đề xuất giải pháp và cũng
không có thực nghiệm đo tác động của nó lên hiệu năng.

## 2.4 Research Gaps

Câu chốt mà [1] rút ra từ toàn bộ mạch trên là không công trình nào trong số
đó xử lý trọn vẹn vấn đề trong bối cảnh dữ liệu thay đổi theo thời gian, nơi
giả thiết dữ liệu độc lập và cùng phân phối không còn đúng. Phát biểu thành ba
khoảng trống cụ thể, chúng ứng đúng với ba thách thức đã nêu ở chương
Introduction.

**Khoảng trống thứ nhất: vấn đề được mô tả nhưng không được đo.** Thiên lệch
không gian và thiên lệch thời gian đều đã có tên trước [1], dưới dạng cạm bẫy
cần tránh [18], dưới dạng hướng dẫn định tính [13, 14, 24], hoặc dưới dạng
*sample-selection bias* trong một bảng phân loại các dạng dataset shift [29].
Không công trình nào trong số đó đo tác động của chúng lên hiệu năng; ngay
cả [14], công trình có đo một metric cụ thể là tỉ lệ nhãn sai, cũng dừng ở chỗ
đếm lỗi mà không nối sang hiệu năng.

Đặt vào Data Quality thì cái còn thiếu có tên gọi rõ ràng: một *data quality
dimension*. Knowledge Area này yêu cầu một *data quality dimension* phải vừa
có ý nghĩa với quá trình đang xét vừa đo được, và giá trị của nó nằm ở chỗ nó
làm cơ sở cho các quy tắc đo được gắn với rủi ro [4, Ch13 §1.3.3]. Chiếu theo
đó, một hướng dẫn định tính không phải là dimension vì không đo được; một nhận
xét rằng metric nào đó gây hiểu nhầm cũng không phải là dimension vì nó nói về
metric chứ không nói về tập dữ liệu. Trước [1], thiên lệch không-thời gian là
một vấn đề đã được đặt tên nhưng chưa được đưa về dạng đo được trên chính tập
dữ liệu, nên cũng chưa có quy tắc nào để kiểm.

**Khoảng trống thứ hai: không có chuẩn chung nên kết quả không đặt cạnh nhau
được.** Allix và cộng sự [11] chỉ ra vấn đề nhưng không đề xuất cách so sánh;
Miller và cộng sự [12] nêu một ràng buộc nhưng coi giai đoạn kiểm thử là một
khối đồng nhất. Hệ quả là mỗi nhóm tôn trọng trục thời gian theo cách riêng và
tóm tắt chuỗi kết quả theo cách riêng, nên hai công trình cùng lĩnh vực không
còn đặt cạnh nhau được.

Với Data Governance, đây là vấn đề của chuẩn dữ liệu. Chuẩn là thứ do một
*authority* thiết lập làm thước đo, và hiệu lực của nó đến từ việc được thực
thi, vì chỉ khi có cơ chế buộc tuân thủ thì các quá trình dùng chuẩn mới cho
ra kết quả nhất quán [4, Ch03 §2.13]. Cộng đồng nghiên cứu không có authority
như vậy, nên không có cơ chế nào buộc hai nhóm cùng lĩnh vực chia dữ liệu theo
cùng một quy tắc hay tóm tắt chuỗi kết quả theo cùng một metric. Khả năng so
sánh vì thế không phải thuộc tính có sẵn của các con số mà là sản phẩm của
những quy ước được thống nhất trước.

**Khoảng trống thứ ba: tỉ lệ lớp huấn luyện là quyết định không để lại dấu
vết.** Ảnh hưởng của tỉ lệ lớp lên hiệu năng đã được quan sát: Allix và cộng
sự [25] thấy goodware càng nhiều thì hiệu năng càng thấp, Roy và cộng sự [26]
bàn tới mức suy giảm khi kiểm thử ở tỉ lệ sát thực tế. Nhưng quan sát ấy chưa
được chuyển thành một quy trình chọn tỉ lệ cho tập huấn luyện, và như [1] nhận
xét, các công trình đi trước ít quan tâm tới việc mục tiêu của classifier khác
nhau thì tỉ lệ tốt nhất cũng khác nhau.

Tỉ lệ lớp có một tính chất kép làm nó khó xử lý, và hai nửa của nó rơi vào hai
chỗ khác nhau. Ở tập kiểm thử, tỉ lệ là thuộc tính của tổng thể nơi hệ thống
sẽ chạy nên không được phép chọn tuỳ ý; đây là tình huống mà Data Handling
Ethics đặt ra yêu cầu ghi lại tiêu chí đã dùng để định nghĩa tổng
thể [4, Ch02 §3.4.4]. Ở tập huấn luyện thì ngược lại, tỉ lệ là một tham số của
quy trình, nên nó thuộc về Metadata Management dưới dạng *operational
metadata*, tức chi tiết của việc xử lý dữ liệu [4, Ch12 §1.3.2.3]. Vì tham số
ấy không nằm trong bản thân tập dữ liệu, không ghi lại thì không ai tái dựng
được, kể cả khi có đủ dữ liệu trong tay.

Ba khoảng trống trên có chung một điều kiện để lấp: phải có artifact. Hướng
dẫn định tính, ràng buộc hình thức và định nghĩa metric đều chỉ là văn bản cho
tới khi có một công cụ chạy được để kiểm chúng. Điều này nối lại với vấn đề
thực thi chuẩn ở khoảng trống thứ hai: Data Governance ghi nhận rằng phần lớn
tổ chức không thạo cả việc xây dựng chuẩn lẫn việc buộc tuân
thủ [4, Ch03 §2.13], và một cộng đồng nghiên cứu thì không có cơ chế buộc tuân
thủ nào cả, nên một công cụ chạy được là thứ gần nhất với một cơ chế buộc tuân
thủ mà cộng đồng ấy có. Đó là lý do [1] kể framework mã nguồn mở là một đóng
góp ngang hàng với ràng buộc và metric, và cũng là đóng góp mà chương 4 kiểm
lại bằng một bản tái lập độc lập.
