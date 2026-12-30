# 1. Background

Quản lý dữ liệu là lĩnh vực bàn về cách dữ liệu được tạo ra, lưu giữ, mô tả,
kiểm soát chất lượng và chuyển giao trong suốt thời gian nó còn giá trị. Tài
liệu chuẩn của lĩnh vực này là DAMA-DMBOK bản thứ hai [4], do DAMA
International biên soạn; nó chia phạm vi trên thành các mảng chức năng và định
nghĩa từ vựng cho từng mảng.

## 1.1 Data Management Fundamentals

Dù được chia thành bao nhiêu mảng chức năng, quản lý dữ liệu vẫn đứng trên một
ý niệm chung: dữ liệu không phải vật tĩnh mà có vòng đời, và mọi vấn đề về nó
đều xảy ra tại một điểm nào đó trong vòng đời ấy. Ý niệm này quyết định cách
đọc toàn bộ chương: mỗi Knowledge Area dưới đây phụ trách một chặng của vòng
đời hoặc một thuộc tính phải được giữ xuyên suốt vòng đời, và hỏng hóc ở chặng
trước thì chặng sau không sửa được.

**Vòng đời dữ liệu.** DAMA-DMBOK đặt dữ liệu vào cùng một khung với các loại
tài sản khác: nó có vòng đời, và vòng đời ấy phỏng theo vòng đời sản phẩm chứ
không phải vòng đời phát triển phần mềm [4, Ch01 §2.5.9]. Vòng đời gồm các quá
trình tạo ra hoặc thu nhận dữ liệu, các quá trình di chuyển, biến đổi, lưu
trữ, duy trì và chia sẻ nó, các quá trình sử dụng nó, và cuối cùng là huỷ bỏ.
Vì dữ liệu sinh ra dữ liệu, vòng đời có những vòng lặp bên trong: một vector
đặc trưng trích từ một ứng dụng là dữ liệu mới, với vòng đời riêng của nó.

**Quá trình data science.** Khi dữ liệu được dùng để xây dựng mô hình, vòng
đời ấy mang một hình dạng cụ thể gồm bảy pha nối tiếp, đầu ra của pha trước là
đầu vào của pha sau: xác định chiến lược và nhu cầu nghiệp vụ, chọn nguồn dữ
liệu, thu nhận và nạp dữ liệu, xây dựng mô hình, tích hợp, khảo sát dữ liệu
qua mô hình, rồi triển khai kèm giám sát [4, Ch14 §1.3.2]. Mọi quyết định về
nguồn dữ liệu và về dữ liệu nào được đưa vào vì thế nằm ở thượng nguồn của
việc xây dựng mô hình.

**Bias.** Theo nghĩa thống kê, *bias* là độ lệch khỏi giá trị kỳ vọng, và độ
lệch ấy thường sinh ra từ sai số có hệ thống ở khâu lấy mẫu hoặc khâu chọn dữ
liệu. Nó phát sinh được ở nhiều thời điểm khác nhau trong vòng đời của một
thực nghiệm: khi dữ liệu được thu thập hoặc tạo ra, khi nó được chọn để đưa
vào phân tích, qua phương pháp phân tích, và qua cách trình bày kết
quả [4, Ch02 §3.4.4].

DAMA-DMBOK nêu tên năm loại thiên lệch. Bốn loại mô tả tình huống người phân
tích chịu sức ép đi tới một kết luận định sẵn, hoặc để bối cảnh và văn hoá chi
phối cách nhìn. Loại còn lại là *biased sampling methodology*: thiên lệch do
chính phương pháp chọn mẫu gây ra. Với loại này, nhận định đi kèm là gần như
không thể lấy mẫu mà không mang thiên lệch nào đó, nên khuyến nghị là dùng
công cụ thống kê để chọn mẫu và xác lập cỡ mẫu đủ lớn; riêng với các tập dữ
liệu dùng để huấn luyện, việc ý thức về thiên lệch được nhấn mạnh là đặc biệt
quan trọng.

Yêu cầu mà DAMA-DMBOK đặt ra không phải loại bỏ mọi thiên lệch — điều đó được
nói thẳng là không phải lúc nào cũng khả thi hay đáng mong muốn — mà là người
phân tích ghi lại tiêu chí đã dùng để định nghĩa tổng thể mình nghiên cứu.
Việc *bias* được bàn trong chương về đạo đức xử lý dữ liệu chứ không trong
chương về chất lượng dữ liệu phản ánh cách nhìn rằng thiên lệch do cách chọn
dữ liệu gây ra là vấn đề ở cách người phân tích hành xử với dữ liệu, không
phải một khiếm khuyết kỹ thuật của dữ liệu.

## 1.2 The DAMA-DMBOK Framework

DAMA-DMBOK mô tả phạm vi quản lý dữ liệu bằng ba hình, trong đó hình trung tâm
là DAMA Wheel. Hình này định nghĩa các Knowledge Area và đặt Data Governance ở
tâm, vì quản trị là điều kiện để các chức năng còn lại nhất quán với nhau và
cân bằng lẫn nhau. Có mười một Knowledge Area, ứng với Ch03 tới Ch13 của
DAMA-DMBOK [4, Ch01 §3.3]: Data Governance, Data Architecture, Data Modeling
and Design, Data Storage and Operations, Data Security, Data Integration and
Interoperability, Document and Content Management, Reference and Master Data,
Data Warehousing and Business Intelligence, Metadata Management, và Data
Quality.

Trong mười một mảng ấy, báo cáo tập trung vào ba mảng là Metadata Management,
Data Quality và Data Governance, mỗi mảng đóng góp một loại mệnh đề khác nhau
về điều kiện hợp lệ của một tập dữ liệu đánh giá.

| Knowledge Area | DAMA-DMBOK | Concepts used |
|---|:--:|---|
| Data Quality | Ch13 | định nghĩa dữ liệu đạt chất lượng theo từng bối cảnh; *data quality dimension*; quy tắc nghiệp vụ kiểm được trên dữ liệu; theo dõi thường trực thay cho khắc phục một lần |
| Data Governance | Ch03 | chuẩn dữ liệu dưới dạng mệnh đề quy định quan hệ giữa các trường; điều kiện để một chuẩn có hiệu lực |
| Metadata Management | Ch12 | *operational metadata*, tức các tham số của quá trình xử lý phải được ghi lại cùng kết quả |

### Metadata Management

Khi một hệ dữ liệu đủ lớn, bản thân dữ liệu không còn đủ để hiểu nó: không ai
nhớ hết tổ chức đang có dữ liệu gì, nó từ đâu tới, ai được dùng, và một con số
trong một bản báo cáo nghiệp vụ được tính ra sao. Knowledge Area này mở đầu
bằng một mệnh đề dứt khoát — không có metadata thì không quản lý được dữ liệu,
và bản thân metadata cũng phải được quản lý [4, Ch12 §1.1]. Metadata được quản
lý tốt làm tăng độ tin cậy của dữ liệu vì nó cung cấp ngữ cảnh và làm cho chất
lượng dữ liệu đo được, ngăn việc dùng nhầm dữ liệu cũ hoặc sai, và cho phép
đánh giá chính xác tác động của một thay đổi. Quản lý kém thì hậu quả không
phải là thiếu thông tin mà là thừa thông tin mâu thuẫn: nhiều nguồn và nhiều
phiên bản metadata cạnh tranh nhau, dẫn tới nghi ngờ về độ tin cậy của cả
metadata lẫn dữ liệu mà nó mô tả.

Metadata thường được chia làm ba loại: *business metadata* nói nội dung và ý
nghĩa nghiệp vụ của dữ liệu, *technical metadata* nói chi tiết kỹ thuật của dữ
liệu cùng các hệ thống lưu và di chuyển nó, còn *operational metadata* nói chi
tiết của việc xử lý và truy cập dữ liệu — nhật ký chạy tác vụ, lịch sử các lần
trích xuất và kết quả của chúng, bất thường về lịch, nhật ký lỗi, mức vá và kế
hoạch bảo trì phiên bản, ngày tạo, quy tắc lưu trữ và quy tắc
xoá [4, Ch12 §1.3.2.3]. DAMA-DMBOK lưu ý nên hiểu ba loại này theo nơi
metadata sinh ra chứ không theo ai dùng nó, vì xét theo cách dùng thì ranh
giới giữa chúng không chặt. Ngoài ngành công nghệ thông tin còn một cách phân
loại khác, của thư viện học, gồm *descriptive*, *structural* và
*administrative metadata*, trong đó loại thứ ba — số hiệu phiên bản, ngày lưu
trữ — dùng để quản lý một tài nguyên suốt vòng đời của nó.

Khái niệm cốt lõi thứ hai là lineage: đường đi của một phần tử dữ liệu từ
nguồn tới đích cuối cùng, kèm mọi phép biến đổi dọc đường. Lineage tồn tại ở
hai dạng không nhất thiết trùng nhau. Dạng dựng từ mã chương trình đang chạy
gọi là *as implemented*; dạng mô tả trong tài liệu đặc tả ánh xạ gọi là *as
designed*. Công việc của Knowledge Area này là nối hai dạng lại — nhập dạng
thứ nhất từ những công cụ trích được nó, bù dạng thứ hai vào chỗ không trích
được — và thao tác nối ấy gọi là *stitching* [4, Ch12 §4.1]. Việc nối chỉ đi
xa tới ranh giới mà hệ thống metadata quan sát được; những gì xảy ra với dữ
liệu bên ngoài ranh giới đó không hiện lên trong lineage.

Trong số các nguyên tắc triển khai của Knowledge Area này, có một nguyên tắc
nói riêng về nơi metadata được sinh ra: metadata phần lớn là sản phẩm phụ của
những quy trình vốn đã có, như mô hình hoá dữ liệu hay vòng đời phát triển
phần mềm, nên trách nhiệm về chất lượng của nó thuộc về người chủ các quy
trình ấy chứ không thuộc về một bộ phận riêng [4, Ch12 §1.2].

### Data Quality

Knowledge Area này phụ trách việc làm cho dữ liệu dùng được, và điểm đáng chú
ý là nó định nghĩa chất lượng theo quan hệ chứ không theo thuộc tính tuyệt
đối. Dữ liệu có chất lượng cao khi nó đáp ứng kỳ vọng và nhu cầu của người
tiêu thụ nó, tức khi nó *fit for purpose* với mục đích mà nó được dùng
cho [4, Ch13 §1.3.1]. Cùng một tập dữ liệu vì thế có thể đạt chất lượng cho
mục đích này và không đạt cho mục đích khác, mà bản thân nó không đổi; tính
phụ thuộc mục đích này là điều phân biệt chất lượng dữ liệu với một thuộc tính
cố hữu của dữ liệu. Khó khăn thường trực là kỳ vọng ấy ít khi được phát biểu
ra, nên phải chủ động thu thập mới xác định được. Bản thân việc bảo đảm dữ
liệu *fit for purpose* được xếp vào nhóm nguyên tắc nền của quản lý dữ
liệu [4, Ch01 §2.4].

Chất lượng chỉ trở thành thứ quản lý được, chứ không chỉ bàn luận được, khi nó
được đo. Khía cạnh dùng để đo gọi là *data quality dimension*, một đặc tính đo
được của dữ liệu; tên gọi mượn từ các chiều trong phép đo vật thể như dài,
rộng, cao. Một *data quality dimension* chỉ dùng được khi nó vừa có ý nghĩa
với quá trình nghiệp vụ vừa đo được trên thực tế; từ các dimension ấy mới dựng
ra những quy tắc đo cụ thể, gắn với rủi ro của các quá trình trọng
yếu [4, Ch13 §1.3.3]. Ví dụ mà DAMA-DMBOK dùng cho thấy đường đi từ dimension
tới quy tắc: nếu trường địa chỉ thư điện tử của khách hàng không đầy đủ thì
không gửi được thông tin sản phẩm và mất doanh số tiềm năng, nên đại lượng cần
đo là tỉ lệ khách hàng có địa chỉ dùng được, và mục tiêu cải thiện là đưa tỉ
lệ ấy lên ít nhất 98 %.

Không có một danh sách dimension nào được công nhận chung. DAMA-DMBOK dẫn lại
nhiều bộ dimension đã công bố, trong đó khung Strong-Wang xếp mười lăm
dimension vào bốn nhóm theo cảm nhận của người tiêu thụ dữ liệu — nhóm nội
tại, nhóm theo bối cảnh, nhóm biểu diễn, và nhóm khả năng truy cập — còn
Redman xây bộ dimension của mình trên cấu trúc dữ liệu, gắn dimension vào mô
hình, vào giá trị, và vào cách ghi. Điểm chung là dimension không phải thuộc
tính có sẵn của dữ liệu mà là thứ người dùng dữ liệu phải chọn và định nghĩa.

Cách DAMA-DMBOK hình dung việc cải thiện chất lượng mượn từ quản lý chất lượng
trong sản xuất: dữ liệu được coi là sản phẩm của một chuỗi quá trình, mỗi quá
trình biến đầu vào thành đầu ra, và dữ liệu có thể bị hỏng ở bất kỳ bước nào —
thu thập sai, thất lạc hoặc bị nhân bản khi chuyển giữa các hệ thống, gộp sai.
Vì đầu ra của quá trình này là đầu vào của quá trình kế tiếp, yêu cầu chất
lượng phải được định nghĩa dọc toàn bộ chuỗi chứ không chỉ ở điểm cuối. Quy
trình cải thiện là một biến thể của vòng lặp *plan-do-check-act*: đo tình
trạng dữ liệu đối chiếu với chuẩn, và nếu không đạt thì phải truy ra nguyên
nhân gốc của khoảng lệch rồi khắc phục; nguyên nhân gốc có thể nằm ở bất kỳ
bước nào của quá trình, kỹ thuật hoặc phi kỹ thuật. Khắc phục xong thì dữ liệu
phải tiếp tục được theo dõi để bảo đảm nó vẫn còn đáp ứng yêu
cầu [4, Ch13 §1.3.6].

DAMA-DMBOK không dừng ở khái niệm mà đặc tả một chuỗi hoạt động để đưa chúng
vào thực tế, và thứ tự của chuỗi ấy đáng chú ý. Việc đầu tiên không phải đo mà
là định nghĩa thế nào là dữ liệu chất lượng cao trong bối cảnh đang
xét [4, Ch13 §2.1]. Tiếp theo là xác định dữ liệu trọng yếu và các quy tắc
nghiệp vụ phát biểu kỳ vọng về chất lượng của nó; ở đây DAMA-DMBOK lưu ý rằng
các quy tắc ấy thường không được ghi lại tường minh ở đâu cả, nên phải dựng
ngược từ quy trình nghiệp vụ, từ chuẩn, từ chính mã chương trình và các thủ
tục đang chạy [4, Ch13 §2.3]. Sau đó mới tới đánh giá hiện trạng, chọn ưu tiên
cải thiện, đặt mục tiêu, và cuối cùng là vận hành: quản lý tập quy tắc, rồi đo
và theo dõi liên tục. Việc đo thường trực ấy phục vụ hai mục đích mà
DAMA-DMBOK coi là quan trọng ngang nhau — cho người tiêu thụ dữ liệu biết mức
chất lượng họ đang nhận, và quản lý rủi ro phát sinh khi quy trình nghiệp vụ
hoặc quy trình kỹ thuật thay đổi [4, Ch13 §2.7.2].

Mục vận hành ấy khép vòng với Knowledge Area trước: bản thân các quy tắc chất
lượng và chuẩn là một dạng metadata trọng yếu, nên muốn có hiệu lực thì phải
được quản lý như metadata, trước hết là được ghi lại theo một khuôn thống
nhất [4, Ch13 §2.7.1]. Metadata là phương tiện chính để làm việc đó. Chất
lượng dữ liệu là chuyện đáp ứng kỳ vọng, mà metadata là thứ nói rõ dữ liệu
biểu diễn cái gì, nên một quy trình định nghĩa dữ liệu chặt chẽ chính là thứ
cho phép tổ chức hình thức hoá và ghi lại các chuẩn dùng để đo chất lượng; kết
quả đo cũng được lưu trong kho metadata để dùng chung [4, Ch13 §1.3.4].

### Data Governance

Nằm ở tâm DAMA Wheel, Data Governance quy định ai có quyền quyết định gì về dữ
liệu và các quyết định ấy được thi hành ra sao. Nó bao quanh mười Knowledge
Area còn lại theo nghĩa mọi quy tắc mà các mảng kia đặt ra đều cần một nơi
quyết định ra chúng và một cơ chế buộc tuân thủ. Một trong những công cụ của
nó là chuẩn dữ liệu.

Chuẩn là thứ được một *authority* thiết lập để làm thước đo. Nó giúp định
nghĩa chất lượng vì cung cấp một cơ sở so sánh, và nó đơn giản hoá công việc
vì tổ chức ra quyết định một lần rồi ghi quyết định ấy thành một tập mệnh đề,
thay vì quyết lại cho từng dự án. Hiệu lực của chuẩn đến từ việc nó được thực
thi: có cơ chế buộc tuân thủ thì các quá trình dùng chuẩn mới cho ra kết quả
nhất quán. Đáng chú ý là DAMA-DMBOK không xếp chuẩn vào loại sản phẩm mà vào
loại hoạt động thường trực của Data Governance — đứng sau các chuẩn và thủ tục
dữ liệu — tức là chuẩn cần có người đứng sau nó liên tục, không chỉ có người
viết ra nó một lần [4, Ch03 §2.13]. Đây cũng là chỗ việc triển khai hay thất
bại trên thực tế: xây dựng hay tiếp nhận một chuẩn thường kéo theo thương
lượng giữa nhiều bên có lợi ích khác nhau, và phần lớn tổ chức không thạo cả
việc xây dựng chuẩn lẫn việc buộc tuân thủ, nên mức độ chặt chẽ của chuẩn
chênh lệch rất lớn cả trong một tổ chức lẫn giữa các tổ chức.

### Other Knowledge Areas

Tám Knowledge Area còn lại chia thành ba nhóm công việc. Nhóm thứ nhất làm
việc trước khi dữ liệu tồn tại: Data Architecture xác lập bản thiết kế chung
cho dữ liệu của tổ chức và cách nó khớp với chiến lược chung, còn Data
Modeling and Design phát hiện, phân tích và biểu diễn yêu cầu dữ liệu thành
các mô hình ở nhiều mức trừu tượng. Nhóm thứ hai làm việc với dữ liệu đã có.
Data Storage and Operations phụ trách thiết kế, cài đặt và vận hành nơi dữ
liệu thực sự nằm, trong đó có *data lifecycle management*, tập hoạt động giữ
cho dữ liệu đi hết các giai đoạn của nó [4, Ch06 §1.3.2]. Data Security bảo
đảm dữ liệu chỉ được truy cập đúng người và đúng mục đích, theo các nguyên tắc
như trách nhiệm rõ ràng kèm *chain of custody*, phân loại dữ liệu theo mức
nhạy cảm dựa trên metadata, và giảm rủi ro bằng cách thu hẹp phạm vi dữ liệu
bị để lộ [4, Ch07 §1.2.2]. Data Integration and Interoperability quy định cách
dữ liệu di chuyển và hợp nhất giữa các hệ thống, ứng dụng và tổ chức, còn
Document and Content Management phụ trách phần dữ liệu phi cấu trúc nằm trong
tài liệu và nội dung cùng các yêu cầu pháp lý đi kèm. Khép nhóm này là
Reference and Master Data, mảng giữ cho các bộ giá trị dùng chung nhất quán
giữa những hệ thống khác nhau: *reference data* là dữ liệu dùng để mô tả hoặc
phân loại dữ liệu khác, từ các bảng mã kèm diễn giải cho tới những bộ mang cả
ánh xạ lẫn phân cấp [4, Ch10 §1.3.2]. Vì các giá trị ấy thay đổi theo thời
gian, mảng này đòi phải duy trì thông tin về *lineage* và tính hiện hành của
từng bộ thì mới biết một giá trị cụ thể có hiệu lực ở thời điểm
nào [4, Ch10 §1.3.2.6]. Nhóm thứ ba chỉ có một mảng, Data Warehousing and
Business Intelligence, gom dữ liệu từ nhiều hệ thống nguồn vào một *data
warehouse* để phục vụ phân tích và ra quyết định [4, Ch11 §1.3.5].

## 1.3 Malware Detection

**Bài toán và hai cách trích đặc trưng.** Phát hiện malware bằng machine
learning được đặt như bài toán phân loại nhị phân trên biểu diễn vector của
một tệp hoặc một ứng dụng, nên toàn bộ khác biệt giữa các cách tiếp cận nằm ở
chỗ vector ấy được trích ra thế nào. Phân tích tĩnh đọc mã, tệp mô tả và cấu
trúc tệp mà không chạy đối tượng; nó rẻ và mở rộng được lên hàng triệu mẫu,
nhưng suy yếu trước các kỹ thuật làm rối mã và đóng gói [35]. Phân tích động
chạy đối tượng trong môi trường cách ly rồi ghi lại hành vi; nó quan sát được
thứ mà phân tích tĩnh không thấy, nhưng tốn tài nguyên cho mỗi mẫu và bị né
bằng các kỹ thuật phát hiện môi trường phân tích [36]. Vì lý do chi phí, các
nghiên cứu làm việc trên tập dữ liệu lớn phần lớn dùng đặc trưng tĩnh [35].

**Không gian đặc trưng.** Đặc trưng tĩnh thường là tập các dấu hiệu rời rạc,
chẳng hạn quyền truy cập, *API call*, chuỗi ký tự hay tên thành phần, mã hoá
thành vector nhị phân mà mỗi chiều cho biết một dấu hiệu có mặt hay không
trong mẫu [5]. Số chiều của không gian ấy lên tới hàng trăm nghìn hoặc hàng
triệu, trong khi mỗi mẫu chỉ bật một phần rất nhỏ trong số đó. Quy mô ấy là
trở ngại thực tế chứ không chỉ là một con số lớn, vì số tham số của mô hình và
thời gian của cả huấn luyện lẫn kiểm thử đều tăng theo số chiều, nên feature
selection là điều kiện để thực nghiệm chạy được chứ không phải một bước tuỳ
chọn.

Danh sách đặc trưng được giữ lại sau bước rút gọn là dữ liệu sinh ra từ dữ
liệu. Nó có vòng đời riêng và phải được lưu kèm tập dữ liệu: thiếu nó thì cùng
một mẫu cho hai vector đầu vào khác nhau, và hai lần đánh giá không còn so
được với nhau. Đây là trường hợp cụ thể của điều mà phần 1.1 đã nêu về việc dữ
liệu sinh ra dữ liệu, với yêu cầu mô tả và yêu cầu lưu trữ của riêng nó.

**Hai *baseline* được dẫn lại xuyên suốt.** Các chương sau nhắc tới hai
classifier cụ thể, cùng thuộc nhánh phân tích tĩnh và cùng đóng vai trò
*baseline*, tức mốc đối chiếu mà mọi cấu hình khác được đo so với. Drebin [5]
là *linear SVM* trên vector đặc trưng nhị phân trích từ tám khía cạnh của một
ứng dụng Android, trong đó có *permission*, *intent* và *API call*.
DeepDrebin [6] là *multi-layer perceptron* trên đúng tập đặc trưng đầu vào ấy,
nên nó đại diện cho nhánh *deep learning* trong mọi phép so sánh về sau. Vì
hai mô hình dùng chung một biểu diễn dữ liệu, mọi khác biệt giữa chúng đều quy
về thuật toán học chứ không về cách mô tả mẫu.

**Ground truth.** Theo định nghĩa, goodware là đối tượng không chứa hành vi
độc hại, còn malware là đối tượng đã bị xác định là có hành vi ấy. Trên thực
tế không có cơ quan nào phát hành danh sách chính thức, nên nhãn phải tổng hợp
từ kết quả của nhiều *antivirus engine*, thường thông qua dịch vụ VirusTotal,
rồi đặt một ngưỡng trên số engine kết luận mẫu là độc hại. Ba tính chất của
nguồn nhãn này đã được đo trong tài liệu. Thứ nhất, các engine bất đồng với
nhau, nên nhãn thu được phụ thuộc vào quy tắc tổng hợp chứ không phải một sự
thật có sẵn [37]. Thứ hai, nhãn của cùng một đối tượng thay đổi theo thời gian
khi các engine cập nhật *signature*, và chỉ ổn định sau một khoảng trễ tính
bằng tuần [38]. Thứ ba, ngưỡng đặt càng cao thì nhãn càng ổn định nhưng số mẫu
dùng được càng ít [38, 12].

Nhãn dựng theo cách đó là *reference data* theo đúng định nghĩa của
DAMA-DMBOK, tức dữ liệu dùng để phân loại dữ liệu khác [4, Ch10 §1.3.2]. Nhưng
nó biến động theo thời gian nhiều hơn một bảng mã thông thường, nên một nhãn
chỉ xác định được khi kèm theo thời điểm quét. Đây chính là yêu cầu mà
Knowledge Area ấy đặt ra cho mọi bộ reference data: vì chúng thay đổi theo
thời gian, phải duy trì metadata về lineage và tính hiện hành của từng
bộ [4, Ch10 §1.3.2.6]. Những mẫu rơi vào vùng giữa, tức có engine báo độc hại
nhưng chưa đủ chạm ngưỡng, được gọi là grayware và thường bị loại khỏi tập
đánh giá vì giữ lại thì nhãn của chúng phụ thuộc hoàn toàn vào ngưỡng đã chọn.

**Tỉ lệ giữa hai lớp.** Học trên dữ liệu mất cân bằng là bài toán đã được
nghiên cứu từ lâu ngoài phạm vi an toàn thông tin: tỉ lệ giữa hai lớp ảnh
hưởng tới cả quá trình học lẫn con số đo được, và phần lớn kỹ thuật xử lý mất
cân bằng thực chất là can thiệp vào tỉ lệ ấy [40, 33]. Trong phát hiện tấn
công có thêm một đặc thù: tỉ lệ thực tế của lớp dương thường rất nhỏ, và khi
đó precision sụp xuống ngay cả với tỉ lệ dương tính giả rất thấp, tức
*base-rate fallacy* [15].

Tỉ lệ thực tế khác nhau theo từng miền, nên việc đầu tiên khi dựng một tập
đánh giá là xác định xem ở miền đang xét, malware là lớp thiểu số, lớp đa số
hay ngang bằng goodware. Malware là lớp thiểu số trong lưu lượng mạng [15] và
trên Android [19], nhưng là lớp đa số trong các sự kiện tải phần mềm về
máy [23]. Vì vậy tỉ lệ lớp không phải một tham số tự do của thực nghiệm mà là
thuộc tính của tổng thể (*population*) nơi hệ thống sẽ chạy, tức toàn bộ các
đối tượng mà mô hình sẽ gặp khi triển khai, trong đó tập dữ liệu đánh giá chỉ
là một mẫu rút ra: nó phải được ước lượng từ nguồn bên ngoài, và tiêu chí dùng
để ước lượng phải được ghi lại cùng kết quả, vì cùng một mô hình đánh giá ở
hai tỉ lệ khác nhau cho hai con số khác nhau.

**Concept drift và time decay.** *Concept drift* xảy ra khi phân phối của dữ
liệu đến ở thời điểm kiểm thử lệch khỏi phân phối của dữ liệu huấn luyện, tức
khi giả thiết dữ liệu độc lập và cùng phân phối không còn đúng [39]; trong
cộng đồng machine learning hiện tượng này cũng được gọi là *dataset
shift* [22, 29]. *Time decay* là sự suy giảm hiệu năng của mô hình theo thời
gian do drift gây ra. Ở miền malware, nguyên nhân là hệ điều hành, thư viện,
thị trường ứng dụng và kỹ thuật tấn công đều thay đổi liên tục, và mức drift
tại đây nghiêm trọng hơn ở phân loại ảnh hay văn bản [21, 10].

Drift cộng thêm một đặc điểm riêng của dữ liệu malware là các mẫu trong cùng
một họ rất giống nhau. Hai thứ ấy cộng lại làm *k-fold cross validation* thiên
lệch theo hướng dương, vì phép chia ngẫu nhiên gần như chắc chắn đưa ít nhất
một mẫu của mỗi họ vào tập huấn luyện, trong khi lúc triển khai thật thì các
họ mới chưa từng có mặt lúc huấn luyện [11, 12]. Một phép đánh giá tại một
thời điểm duy nhất vì thế không nói được gì về mức suy giảm ấy.

**Ba nghĩa của từ *bias*.** Từ này mang ba nghĩa khác nhau trong ba văn cảnh
mà báo cáo này đều dùng tới, và ba nghĩa ấy không quy về nhau được.

| Context | Meaning of *bias* |
|---|---|
| machine learning | một vế của đánh đổi giữa độ chệch và phương sai |
| [1] | khoảng chênh giữa bố trí thực nghiệm và điều kiện triển khai thật |
| Data Handling Ethics [4, Ch02 §3.4.4] | độ lệch sinh ra từ sai số có hệ thống ở khâu chọn dữ liệu |

Hai nghĩa cuối mô tả cùng một hiện tượng đặt trong hai lĩnh vực khác nhau, nên
chúng dùng thay nhau được mà không đổi nội dung mệnh đề. Nghĩa đầu thì không:
nó nói về quan hệ giữa độ phức tạp của mô hình và sai số dự đoán, một chuyện
hoàn toàn khác, và [1] nói rõ không dùng nghĩa ấy.

Bốn điều sau cùng — nguồn gốc của nhãn, tỉ lệ giữa hai lớp, concept drift, và
ba nghĩa của từ *bias* — giải thích vì sao một phép đánh giá đúng đắn trong
lĩnh vực này phải tôn trọng trục thời gian và phải cố định tỉ lệ lớp theo thực
tế. Đó chính là nội dung ba ràng buộc mà phần 3.2 trình bày. Điểm đáng chú ý
là cả bốn điều ấy đều là mệnh đề về dữ liệu chứ không phải về thuật toán, nên
chúng kiểm được mà không cần biết classifier bên trong hoạt động thế nào.
