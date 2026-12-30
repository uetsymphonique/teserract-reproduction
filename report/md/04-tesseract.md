# 3. TESSERACT: The Method Under Analysis

## 3.1 Problem Statement

Bài toán đặt ra trên một tập dữ liệu có nhãn hai lớp, malware là lớp dương và
goodware là lớp âm, trong đó mỗi mẫu mang một mốc thời gian. Tập dữ liệu được
chia làm hai phần: một tập huấn luyện trải trên một cửa sổ thời gian, và một
tập kiểm thử trải trên một cửa sổ dài hơn. Bài báo yêu cầu cửa sổ kiểm thử
phải dài hơn cửa sổ huấn luyện, vì mục tiêu là ước lượng hiệu năng dài hạn và
khả năng giữ được hiệu năng trước *time decay*, chứ không phải hiệu năng tại
một thời điểm.

Tập kiểm thử tiếp tục được chia thành các khoảng thời gian bằng nhau.
Trong [1], mỗi khoảng là một tháng. Độ dài khoảng do người làm thực nghiệm
chọn, với ràng buộc thực tế là mỗi khoảng phải còn đủ mẫu để các chỉ số có ý
nghĩa thống kê.

Một điểm bài báo nhấn mạnh và có hệ quả trực tiếp tới thiết kế thực nghiệm: dù
người làm thực nghiệm có sẵn nhãn của tập kiểm thử, mọi phép đánh giá và mọi
bước tinh chỉnh đều phải tiến hành như thể những nhãn đó chưa biết. Đây là
ràng buộc về quy trình chứ không phải về dữ liệu. Cùng một tập dữ liệu có thể
cho kết quả hợp lệ hoặc không hợp lệ tuỳ theo người làm có tôn trọng nó hay
không, và không có artifact nào trong quy trình nghiên cứu thông thường ghi
lại việc đó đã được tôn trọng. Bài toán của [1] vì vậy không phải xây dựng một
classifier tốt hơn. Nó là bài toán thiết kế thực nghiệm sao cho con số đo được
phản ánh đúng hiệu năng khi triển khai thật.

Đặt vào Data Quality, việc mà mục này làm chính là hoạt động đứng đầu chuỗi
triển khai của Knowledge Area ấy: định nghĩa thế nào là dữ liệu đạt chất lượng
trong bối cảnh cụ thể đang xét, trước khi đo bất cứ thứ gì [4, Ch13 §2.1].
Định nghĩa ở đây là định nghĩa một tập dữ liệu đánh giá hợp lệ, và nó mang
đúng tính chất mà DAMA-DMBOK gán cho chất lượng dữ liệu: nó phụ thuộc mục
đích [4, Ch13 §1.3.1]. Cùng một tập dữ liệu có thể đạt cho mục đích so sánh
hai thuật toán trong phòng thí nghiệm và không đạt cho mục đích ước lượng hiệu
năng triển khai.

## 3.2 The Three Experimental Design Constraints

Bài báo hình thức hoá ba ràng buộc phải được áp khi chia dữ liệu thành tập
huấn luyện và tập kiểm thử. Ràng buộc thứ nhất đã được nêu trong công trình
trước [11, 12]; hai ràng buộc còn lại là đóng góp của [1]. Cả ba đều nói về
phép chia dữ liệu chứ không về mô hình, nên chúng áp được cho bất kỳ
classifier nào và kiểm được trước khi một dòng mã huấn luyện nào chạy.

Ba ràng buộc này, nhìn từ Data Quality, là các quy tắc phát biểu kỳ vọng về
chất lượng của tập dữ liệu, ở dạng kiểm được trên chính dữ liệu. Điểm đáng chú
ý nằm ở hình thức: DAMA-DMBOK ghi nhận rằng những quy tắc loại này thường
không tồn tại ở dạng văn bản mà phải dựng ngược từ quy trình, từ chuẩn hay từ
mã chương trình đang chạy [4, Ch13 §2.3], còn [1] thì viết hẳn chúng ra dưới
dạng bất đẳng thức, nên chúng kiểm được bằng một phép so sánh trên chính tập
dữ liệu thay vì bằng việc đọc lại mô tả quy trình.

Nhìn từ Data Governance thì ba ràng buộc ấy là một chuẩn dữ liệu, và chúng
mang đúng hình thức mà DAMA-DMBOK liệt kê cho loại chuẩn này, tức các mệnh đề
quy định quan hệ giữa các trường của tập dữ liệu [4, Ch03 §2.13]. C1 quy định
quan hệ giữa trường thời gian của tập huấn luyện và trường thời gian của tập
kiểm thử; C2 quy định quan hệ giữa trường thời gian và trường nhãn bên trong
cùng một khoảng kiểm thử; C3 quy định quan hệ giữa phân phối của trường nhãn
và một đại lượng ước lượng từ bên ngoài tập dữ liệu. Giá trị của việc phát
biểu chúng thành chuẩn nằm ở chỗ quyết định được đưa ra một lần rồi ghi lại
thành một tập mệnh đề, nên mỗi công trình sau không phải tự quyết lại cách
chia dữ liệu; và chỉ khi các công trình chia theo cùng một tập mệnh đề thì kết
quả của chúng mới đặt cạnh nhau được, tức đúng mục tiêu thứ hai mà [1] đặt ra.

### C1 — Temporal Training Consistency

Ràng buộc thứ nhất khoá thứ tự thời gian giữa hai tập. Gọi $\mathit{Tr}$ là
tập huấn luyện và $\mathit{Ts}$ là tập kiểm thử, mọi mẫu huấn luyện phải có
mốc thời gian thực sự trước mọi mẫu kiểm thử, không chỉ trung bình mà với từng
cặp mẫu một:

$$\forall\, s_i \in \mathit{Tr},\; \forall\, s_j \in \mathit{Ts}
\;:\; \mathrm{time}(s_i) < \mathrm{time}(s_j)$$

Bất đẳng thức là nghiêm ngặt, nên không mẫu nào được phép trùng mốc. Vi phạm
ràng buộc này nghĩa là đưa thông tin của tương lai vào giai đoạn huấn luyện,
và kết quả bị thổi phồng. Điều đáng chú ý là k-fold cross-validation với xáo
trộn ngẫu nhiên vi phạm nó một cách mặc định: phép xáo trộn đẩy mẫu của tháng
cuối cùng vào tập huấn luyện của fold chứa mẫu tháng đầu tiên, nên mô hình
không bao giờ phải dự đoán tương lai.

### C2 — Temporal Goodware/Malware Window Consistency

Trong mỗi khoảng kiểm thử, mọi mẫu phải đến từ cùng khoảng thời gian đó. Ràng
buộc này bị vi phạm khi goodware và malware được thu thập từ hai giai đoạn
khác nhau — chẳng hạn malware lấy từ một bộ sưu tập cũ còn goodware tải mới từ
chợ ứng dụng.

Hậu quả tinh vi hơn C1. Khi hai lớp đến từ hai giai đoạn, classifier có thể
đạt hiệu năng cao bằng cách học những đặc điểm hoàn toàn không liên quan tới
hành vi độc hại, ví dụ phiên bản API mà ứng dụng sử dụng. Nó phân biệt được
hai lớp vì chúng được biên dịch ở hai thời điểm, chứ không vì một bên độc hại.
Bài báo lưu ý rằng vi phạm ràng buộc này trong tập huấn luyện không làm sai
lệch phép đánh giá, nhưng làm classifier nhạy với các đặc điểm nhiễu loạn
không liên quan.

### C3 — Realistic Malware Ratio in Testing

Ràng buộc thứ ba nói về tỉ lệ giữa hai lớp, nên nó cần ba đại lượng mà hai
ràng buộc trước không dùng tới: một tỉ lệ cho tập huấn luyện, một cho tập kiểm
thử, và một cho thực tế mà tập kiểm thử phải mô phỏng.

| Symbol | Meaning |
|:--:|---|
| $\varphi$ | tỉ lệ malware trung bình trong tập huấn luyện |
| $\delta$ | tỉ lệ malware trung bình trong tập kiểm thử |
| $\hat{\sigma}$ | tỉ lệ malware ước lượng ngoài thực tế |

Với ba ký hiệu ấy, ràng buộc thứ ba phát biểu gọn trong một dòng: tỉ lệ
malware của tập kiểm thử phải xấp xỉ tỉ lệ malware ngoài thực tế, chứ không
phải một tỉ lệ do người làm thực nghiệm chọn cho tiện. Dấu xấp xỉ ở đây là có
chủ ý, vì tỉ lệ thực tế chỉ ước lượng được chứ không đo được trực tiếp:

$$\delta \simeq \hat{\sigma}$$

Với Android trong giai đoạn 2014–2018, [1] ước lượng tỉ lệ thực tế vào khoảng
10 %. Nếu tập kiểm thử chứa nhiều malware hơn thực tế thì kết quả bị thổi
phồng theo chiều dương, vì mẫu dương trở nên dễ gặp hơn so với điều kiện mà mô
hình sẽ gặp khi triển khai.

Hai tỉ lệ này không có cùng địa vị trong một thiết kế thực nghiệm. Tỉ lệ ở tập
kiểm thử bị khoá, vì nó phải phản ánh thực tế. Tỉ lệ ở tập huấn luyện thì
không, vì nó chỉ là một lựa chọn của người xây dựng mô hình. Khe hở đó chính
là chỗ Algorithm 1 khai thác.

## 3.3 AUT — The Central Metric

Một classifier được đánh giá đúng ba ràng buộc trên không còn cho ra một con
số duy nhất. Nó cho ra một đường cong hiệu năng theo thời gian. Điều đó làm
mất khả năng so sánh bằng các metric quen thuộc như F1 hay AUROC, và theo [1]
đây là một trong hai lý do khiến các thiên lệch này tồn tại dai dẳng: tính tới
thời gian làm phép đánh giá phức tạp lên và khiến kết quả không còn so sánh
được với công trình khác.

Trước khi định nghĩa metric mới, bài báo phân biệt hai cách đọc hiệu năng của
từng khoảng thời gian. Cách thứ nhất chỉ dùng các dự đoán và nhãn *trong riêng
khoảng đó*. Cách thứ hai dùng toàn bộ dữ liệu tích luỹ từ đầu tập kiểm thử tới
hết khoảng đó. [1] khẳng định cách thứ nhất luôn được ưu tiên, vì nó bám sát
hiệu năng thật tại từng thời điểm. Cách tích luỹ chỉ nên dùng để làm mượt xu
hướng, và có thể gây hiểu nhầm nếu báo cáo một mình, nhất là khi một số khoảng
có quá ít mẫu. Toàn bộ phần thân bài của [1] dùng cách thứ nhất.

*AUT, viết tắt của Area Under Time, là diện tích dưới đường cong hiệu năng
theo thời gian.* Nói bằng lời: nối các điểm đo hàng tháng thành một đường gấp
khúc, lấy diện tích dưới đường đó theo quy tắc hình thang, rồi chia cho bề
rộng để kết quả luôn nằm trong khoảng từ 0 tới 1.

Phát biểu chính xác thì AUT là trung bình của các hình thang dựng trên hai
điểm đo liên tiếp. Với $\mathbb{P}$ là metric được chọn và $N$ là số ô kiểm
thử, mỗi hình thang có đáy nhỏ là giá trị đo tại ô này và đáy lớn là giá trị
đo tại ô kế tiếp, còn chiều cao luôn bằng một ô:

$$\mathrm{AUT}(\mathbb{P}, N) \;=\; \frac{1}{N-1} \sum_{k=1}^{N-1}
\frac{\mathbb{P}(X_{k+1}) + \mathbb{P}(X_{k})}{2}$$

trong đó $\mathbb{P}(X_k)$ là giá trị metric đo tại ô thứ $k$, và thừa số
$1/(N-1)$ chuẩn hoá để $\mathrm{AUT} \in [0, 1]$. Một classifier hoàn hảo và
không chịu *time decay* đạt AUT bằng 1. Cách viết $\mathrm{AUT}(F_1, 12m)$
nghĩa là AUT của F1 trong 12 tháng với bước một tháng. Nếu tính trên cách đọc
tích luỹ thì bài báo yêu cầu ghi rõ bằng ký hiệu riêng.

AUT là một *data quality dimension* theo đúng nghĩa Data Quality định nghĩa:
một đặc tính đo được, vừa đáng đo đối với quá trình đang xét vừa tính ra được
từ dữ liệu [4, Ch13 §1.3.3]. Việc đo nó lặp lại theo từng khoảng thời gian
cũng ứng với lý do thứ hai mà DAMA-DMBOK nêu cho việc đo thường trực — không
chỉ để biết mức chất lượng hiện tại, mà để phát hiện rủi ro phát sinh khi điều
kiện xung quanh thay đổi [4, Ch13 §2.7.2].

Bài báo chủ động bảo vệ sự đơn giản của metric này. Theo [1], đơn giản là ưu
điểm chứ không phải nhược điểm, vì một metric đơn giản mới có khả năng được
cộng đồng áp dụng rộng rãi, và chỉ khi được áp dụng rộng thì nó mới tạo ra
được sự so sánh công bằng giữa các công trình.

## 3.4 Algorithm 1 — Tuning the Training Malware Ratio

Đây là thành phần thứ ba trong bộ công cụ mà [1] đề xuất, sau ba ràng buộc và
metric AUT. Ý tưởng xuất phát từ bất đối xứng đã nêu ở C3. Khi malware là lớp
thiểu số, huấn luyện ở đúng tỉ lệ thực tế không nhất thiết cho kết quả tốt
nhất. Có thể tồn tại một tỉ lệ huấn luyện khác làm hiệu năng trên lớp thiểu số
cao hơn, trong khi tập kiểm thử vẫn giữ nguyên tỉ lệ thực tế và do đó phép
đánh giá vẫn hợp lệ.

Thuật toán tìm tỉ lệ huấn luyện làm cực đại một metric mục tiêu, với điều kiện
sai số không vượt quá một ngưỡng cho trước. Metric mục tiêu là F1, Precision
hoặc Recall của lớp malware. Sai số được định nghĩa khác nhau tuỳ theo metric
mục tiêu, và cột thứ ba dưới đây cho công thức tương ứng:

| Target | Bounded error | Formula |
|---|---|---|
| F1 | tỉ lệ phân loại sai nói chung | *1 − Accuracy* |
| Recall | tỉ lệ báo động giả | *FP / (TN + FP)* |
| Precision | tỉ lệ bỏ sót | *FN / (TP + FN)* |

Mỗi lựa chọn nhằm chặn đúng loại sai số mà metric tương ứng dễ bỏ qua. Khi mục
tiêu là F1, sai số dùng phần bù của Accuracy, vì F1 tìm sự cân bằng giữa hai
lớp nên cần một phép đo bao trùm cả báo động giả lẫn bỏ sót.

Thuật toán chạy hai pha. **Pha khởi tạo** chia tập huấn luyện thành một phần
huấn luyện thật và một phần *validation*, vẫn áp đủ cả ba ràng buộc; chia phần
*validation* thành các khoảng thời gian không chồng lấn; huấn luyện một lần để
lấy giá trị nền; và đặt tỉ lệ tốt nhất ban đầu bằng tỉ lệ thực tế. **Pha tìm
kiếm** quét tỉ lệ huấn luyện theo một lưới đều: tại mỗi bước, hạ mẫu
(*downsampling*) goodware để đạt tỉ lệ đang xét, huấn luyện lại, đo AUT và sai
số trên phần *validation*, rồi cập nhật kết quả tốt nhất nếu AUT cao hơn và
sai số vẫn trong ngưỡng.

Hai chi tiết trong đặc tả quyết định cách thuật toán ứng xử khi tỉ lệ bị đẩy
lên cao. Thứ nhất, thuật toán hạ mẫu lớp goodware chứ không sinh thêm malware.
Nghĩa là nâng tỉ lệ malware đồng nghĩa với làm nhỏ tập huấn luyện đi. Một tham
số duy nhất điều khiển hai thứ cùng lúc. Thứ hai, theo đặc tả thì lưới *grid
search* chạy tới tận 1,0.

Bài báo nói rõ thuật toán lấy cảm hứng từ công trình của Weiss và
Provost [33], và nêu rõ khác biệt. Công trình đó lấy mẫu tăng dần để cải thiện
AUROC nhưng không tính tới ràng buộc thời gian, còn [1] áp đủ ba ràng buộc và
dựa trên AUT.

Thuật toán này lấp vào đúng chỗ mà hai Knowledge Area cùng chỉ tới. Với Data
Quality, nó là bước khắc phục trong vòng lặp cải thiện: đo đối chiếu với
chuẩn, rồi tác động vào một bước của quá trình sinh dữ liệu — ở đây là bước
chọn mẫu huấn luyện — dưới một ngưỡng sai số chấp nhận được. Với Metadata
Management, hiệu quả của nó không chỉ nằm ở giá trị *φ* tìm được mà ở chỗ *φ*
từ một lựa chọn ngầm trở thành một tham số có tên, có thủ tục xác định và có
giá trị ghi lại được, tức trở thành operational metadata.

## 3.5 Three Strategies for Delaying Time Decay

Mục *Delaying Time Decay* của [1] dùng chính framework để so sánh đánh đổi
giữa chi phí và hiệu năng của ba nhóm biện pháp. Phần này chỉ chạy trên
Android. Hai domain Windows PE và PDF bị loại khỏi phân tích vì chúng chịu
*concept drift* nhẹ hơn, nên mức hiệu năng mua được bằng mỗi đồng chi phí ở đó
không nói lên nhiều về trường hợp khó.

**Huấn luyện lại tăng dần.** Định kỳ huấn luyện lại với toàn bộ dữ liệu đã có
nhãn tính tới thời điểm đó. Bài báo coi đây là cận trên lý tưởng. Nó cho hiệu
năng tốt nhất, nhưng đòi hỏi gán nhãn mọi mẫu, nên chi phí gán nhãn cao nhất
trong ba nhóm.

**Active learning.** Chỉ chọn một phần nhỏ mẫu kiểm thử để xin nhãn, ưu tiên
những mẫu mà mô hình ít chắc chắn nhất. [1] khảo sát bốn mức chọn mẫu: 1, 5,
10 và 25 %. Đây là nhóm đánh đổi trực tiếp giữa chi phí gán nhãn và hiệu năng.

**Phân loại có từ chối.** Classifier được phép từ chối ra quyết định với những
mẫu mà nó không đủ tự tin, và chuyển chúng sang xử lý thủ công. [1] cài đặt
TRANSCENDENT [21, 10] cho mục đích này, và cài đặt thêm một *non-conformity
measure* (NCM) dựa trên đầu ra tầng SoftMax để dùng được với mạng nơ-ron sâu.
Chi phí ở đây không phải nhãn mà là số mẫu bị đẩy sang hàng đợi thủ công.

Phép chọn mẫu để gán nhãn trong nhóm thứ hai là *uncertainty sampling*: mỗi kỳ
lấy ra những mẫu mà classifier kém chắc chắn nhất. Phép từ chối ở nhóm thứ ba
dựa trên một *non-conformity measure*, viết tắt NCM, tức một hàm đo mức một
mẫu lệch khỏi những gì mô hình đã thấy; với mạng nơ-ron, [1] lấy NCM từ đầu ra
tầng SoftMax nhưng không đưa công thức.

Ba nhóm không cùng đơn vị chi phí, nên bảng tổng hợp của bài báo đặt hai loại
chi phí mà phần 4.1 định nghĩa cạnh hai cột AUT tính trên 48 tháng và 24
tháng, ở cả hai cấu hình tỉ lệ huấn luyện. Nhờ cách bày ấy, hai nhóm trả giá
bằng công gán nhãn và nhóm trả giá bằng công kiểm tra thủ công vẫn đọc được
trên cùng một trang, dù không quy đổi được về một đơn vị chung.

Cả ba nhóm đều là biện pháp vận hành chứ không phải sửa chữa một lần, và đó
cũng là cách Data Quality hình dung công việc: khắc phục xong thì phải tiếp
tục theo dõi để bảo đảm dữ liệu vẫn còn đáp ứng yêu cầu [4, Ch13 §1.3.6]. Việc
bài báo đặt chi phí cạnh hiệu năng trong cùng một bảng là thứ biến lựa chọn
giữa ba nhóm từ một sở thích thành một quyết định có cơ sở.

## 3.6 Data

Dữ liệu là chỗ ba ràng buộc ở phần 3.2 được hiện thực hoá: C1 và C2 nói về
trục thời gian của tập dữ liệu, C3 nói về tỉ lệ lớp của nó. Ba ràng buộc ấy
chỉ kiểm được khi mỗi mẫu mang một mốc thời gian đáng tin và một nhãn ổn định,
nên cách một tập dữ liệu được thu thập, gán nhãn và lọc quyết định luôn việc
nó có dùng được cho một đánh giá theo thời gian hay không.

### Datasets

Bài báo [1] làm việc trên ba domain. Android là domain chính, chiếm toàn bộ
phần thân bài. Windows PE và PDF xuất hiện dưới dạng hai case study ở mục
*Windows and PDF Malware* của bài báo, nhằm kiểm tra xem các kết luận có vượt
ra ngoài Android hay không. Ba domain không được mô tả ở cùng mức chi tiết, và
chênh lệch ấy về sau quyết định phần nào của chương 4 tái lập được.

**Android.** Nguồn là AndroZoo [9], kho ứng dụng thu thập liên tục từ Google
Play Store và nhiều chợ ứng dụng bên thứ ba; mỗi mẫu mang một mốc thời gian và
phần lớn kèm kết quả quét VirusTotal. Tại thời điểm [1] được viết, kho chứa
hơn 22,6 triệu ứng dụng; tại thời điểm báo cáo này kiểm tra, con số là
27.919.175.

| | Conference [2] | Extended [1] |
|---|---|---|
| số ứng dụng | 129.728 | 259.230 |
| goodware / malware | — | 232.843 / 26.387 |
| khoảng thời gian | 01/2014 – 12/2016 | 01/2014 – 12/2018 |
| tỉ lệ malware | khoảng 10 % | khoảng 10,2 % |
| chia huấn luyện / kiểm thử | — | 2014, tức 12 tháng / 2015–2018, tức 48 khoảng tháng |

**Windows PE.** Case study thứ nhất dùng EMBER [7], tập dữ liệu công khai gồm
các đặc trưng tĩnh trích từ tệp thực thi Windows. [1] mô tả tập dữ liệu mình
dùng là 255.499 goodware và 148.231 malware, giới hạn trong hai năm 2017 và
2018, ngưỡng nhãn từ 40 lượt phát hiện VirusTotal trở lên. Mô hình là
*gradient boosted decision tree*, bài dẫn Friedman [34] cho phương pháp mà
không nêu thư viện cài đặt.

**PDF.** Case study thứ hai dùng tập dữ liệu của Hidost [8, 16], trải 14 tuần
từ 16 tháng 7 tới 21 tháng 10 năm 2012, gồm 1.465.737 goodware và 102.234
malware, ngưỡng nhãn từ 5 lượt phát hiện VirusTotal trở lên. Mô hình là Random
Forest, huấn luyện trên 4 tuần đầu và kiểm thử trên 10 tuần còn lại.

### Labelling Criteria, Time Axis, and Filtering Rules

Tập dữ liệu Android cuối cùng là kết quả của ba quyết định: lấy gì làm ranh
giới giữa hai lớp, lấy mốc nào làm thời gian của một mẫu, và loại bỏ những mẫu
nào. Ba quyết định ấy rơi vào ba chỗ khác nhau trong quản lý dữ liệu: quyết
định thứ nhất là việc chọn và áp một nguồn reference data [4, Ch10 §1.3.2],
quyết định thứ hai là việc chọn mốc thời gian gắn cho mỗi mẫu, và quyết định
thứ ba là việc định nghĩa tổng thể mà tập dữ liệu đại diện — thứ mà Data
Handling Ethics yêu cầu phải được ghi lại [4, Ch02 §3.4.4].

**Định nghĩa goodware và malware.** Các *antivirus engine* khác nhau có tiêu
chí khác nhau về thế nào là độc hại, nên cần một quy tắc dứt khoát. [1] đếm số
engine trên VirusTotal kết luận mẫu là độc hại: goodware là ứng dụng không
engine nào báo dương, malware là ứng dụng có từ bốn engine trở lên. Ngưỡng bốn
lấy theo khuyến nghị của Miller và cộng sự [12]. Khoảng giữa, một tới ba
engine, gọi là grayware và bị loại khỏi tập dữ liệu; khoảng này chiếm khoảng
9 % số ứng dụng trong AndroZoo. Lý do loại bỏ được nêu rõ: giữ grayware sẽ làm
thiệt cho những classifier mà đặc trưng của chúng được thiết kế theo một
ngưỡng gán nhãn khác.

**Trục thời gian.** Mốc thời gian của mỗi ứng dụng lấy từ thuộc tính
*dex_date* của AndroZoo, theo khuyến nghị của chính nhóm duy trì tập dữ
liệu [9]. [1] không dừng ở việc nhận khuyến nghị đó mà kiểm lại: tải lại báo
cáo VirusTotal cho 25 nghìn ứng dụng — khoảng 10 % tập dữ liệu, số lượng bị
giới hạn bởi số lần gọi API cho phép — và xác nhận thuộc tính *first_seen*
luôn khớp với *dex_date* trong khung thời gian đang xét.

Từ đó bài rút ra khuyến nghị chung cho mọi tập dữ liệu có gắn mốc thời gian:
làm sạch trước khi phân tích; khi một đối tượng có nhiều mốc thì chọn mốc đáng
tin nhất, chẳng hạn mốc do người tạo tập dữ liệu khuyến nghị hoặc thuộc tính
*first_seen* của VirusTotal; và loại bỏ những đối tượng mang mốc thời gian bất
hợp lý, tức quá cũ hoặc nằm ở tương lai, vì chúng thường là hệ quả của lỗi
phân tích cú pháp hay giá trị không hợp lệ.

**Quy tắc lọc.** Tiêu chí lấy mẫu được ghi rõ: giai đoạn 2014–2018, mỗi tháng
trên 1.000 ứng dụng trừ quý cuối năm 2016 là giai đoạn tốc độ thu thập thấp
hơn, tỉ lệ malware dao động trong khoảng 8 tới 12 % quanh mức trung bình 10 %.
Mức 10 % là trung bình xấp xỉ của nhiều nguồn ước lượng mà bài dẫn lại, từ 6 %
theo telemetry của một hãng bảo mật lớn, qua 8 % theo khảo sát AndRadar [19]
và 6 % tới 10 % theo báo cáo *Android Security 2017* của Google [20], tới
16,3 % theo thống kê AndroZoo năm 2023. Bài báo nói rõ con số này *không phải
một tỉ lệ chuẩn dùng chung cho mọi nghiên cứu*. Lý do không dùng toàn bộ
AndroZoo cũng được nêu: tổng dung lượng tệp DEX vượt 127 TB, và việc trích đặc
trưng Drebin cho cả kho được ước tính mất gần ba năm trên ba máy chủ với 168
luồng xử lý và 1,2 TB bộ nhớ.
