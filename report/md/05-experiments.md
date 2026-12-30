# 4. Experiments and Evaluation

Phần này chạy lại các thực nghiệm của [1] theo đúng trình tự mà bài báo triển
khai, và tại mỗi bước đặt con số của bản tái lập cạnh con số đã công bố. Hai
thực nghiệm cuối không có con số nào để đối chiếu, vì chúng hỏi những câu mà
quá trình tái lập làm nảy ra và [1] không trả lời.

## 4.1 Experimental Setup and Reference Data

### Design and Metrics

Phần chính của [1] chạy trên tập Android 259.230 ứng dụng trải 2014–2018. Dữ
liệu chia theo thời gian: mười hai tháng của 2014 làm tập huấn luyện, 48 tháng
2015–2018 chia thành 48 ô kiểm thử theo tháng. Hai classifier được so sánh
xuyên suốt là Drebin, một *linear SVM* trên đặc trưng nhị phân, và DeepDrebin,
một *multi-layer perceptron* trên cùng không gian đặc trưng ấy. Bài báo còn có
hai case study ở miền khác. Case study Windows PE dùng *gradient boosted
decision tree* trên tập EMBER và được tái lập đầy đủ. Case study PDF dùng tập
dữ liệu của Hidost, nhưng tập này không còn bản tải công khai nào, nên báo cáo
không đưa nó vào phân tích.

Công thức của AUT và ba ràng buộc C1, C2, C3 đã trình bày ở phần 3.2 và phần
3.3. Trừ chỗ nói rõ khác, mọi metric dưới đây tính trên lớp malware, vì đó là
lớp thiểu số và là lớp mà hệ thống phát hiện được xây ra để tìm. Trên mỗi ô
kiểm thử, ba đại lượng cơ sở là

$$Pr = \frac{TP}{TP+FP}, \qquad Rec = \frac{TP}{TP+FN}, \qquad
F_1 = \frac{2 \cdot Pr \cdot Rec}{Pr + Rec}$$

**Hai cách đọc một chuỗi điểm đo.** Tập kiểm thử chia thành các ô kích thước
$\Delta$, ở đây là một tháng. Giá trị vẽ tại ô thứ $k$ có thể tính chỉ trên
các dự đoán thuộc riêng ô ấy, gọi là *point estimate*, hoặc trên toàn bộ dự
đoán từ ô đầu tới ô thứ $k$, gọi là *cumulative estimate*. [1] quy định point
estimate luôn được ưu tiên vì nó bám sát hiệu năng thật tại từng thời điểm;
cách tích luỹ làm mượt xu hướng nhưng có thể gây hiểu nhầm nếu báo cáo một
mình, và nếu AUT tính trên cách ấy thì phải ghi rõ bằng ký hiệu
$\mathrm{AUT_{cml}}$. Khoảng cách giữa hai cách đọc đo được trực tiếp: trên
cùng cấu hình của phép đo suy giảm chuẩn, bản tái lập cho $\mathrm{AUT}(F_1,
48m)$ bằng 0,4962 ở Drebin và 0,4922 ở DeepDrebin theo point estimate, nhưng
0,5960 và 0,5878 theo cách tích luỹ, tức cao hơn khoảng 0,10. Bài báo vẽ cặp
đường tích luỹ ấy ở phụ lục mà không in giá trị, nên hai con số này không có
đối chứng; chúng cho thấy mức làm mượt mà [1] cảnh báo là có thật và đáng kể.
Mọi con số còn lại trong chương 4 đều là point estimate.

**Cửa sổ quan sát.** AUT mặc định tính trên trọn kỳ kiểm thử, nhưng $\tau$ cho
phép thu nhỏ cửa sổ để nhìn hiệu năng theo từng chặng. Bài báo dùng $\tau$
bằng 3, 6, 12, 24 và 48 tháng; ký hiệu $\mathrm{AUT}(F_1, 48m)$ nghĩa là AUT
của $F_1$ trên cửa sổ 48 tháng với bước một tháng.

**Hai loại chi phí.** Ba chiến lược trì hoãn suy giảm không cùng đơn vị chi
phí, nên [1] định nghĩa hai đại lượng riêng. $L_c$, *labeling cost*, là số mẫu
kiểm thử phải được gán nhãn; việc gán phải lặp lại định kỳ, và trong miền
malware nó đặc biệt đắt vì cần chuyên gia phân tích thủ công từng mẫu — [1]
dẫn ước lượng của Miller và cộng sự rằng một công ty trung bình chỉ gán nhãn
được khoảng 80 mẫu mỗi ngày [12]. $Q_c$, *quarantine cost*, là số mẫu bị
classifier từ chối và đẩy sang hàng đợi kiểm tra thủ công. Chiến lược chỉ so
sánh được với nhau khi đọc hiệu năng cạnh đúng loại chi phí mà nó phát sinh.

### Tools and Environment

Mã thực nghiệm của bản mở rộng không tồn tại tại hai địa chỉ mà [1] nêu, còn
thư viện *tesseract-ml* mà nhóm tác giả phát hành kèm bài báo thì vẫn lấy
được. Bản tái lập gọi vào thư viện ấy cho phần đo, gồm hàm tính AUT, phép chia
train/test theo thời gian kèm phép kiểm C1, và phép hạ mẫu goodware để đạt tỉ
lệ φ; phần còn lại viết từ mô tả trong bài. Ở những chỗ kết quả khớp, một phần
lý do vì vậy là hai bên chạy chung đúng đoạn mã đo.

Môi trường được cố định bằng một tệp khoá phiên bản nên dựng lại được trên máy
khác: Python 3.12, numpy 2.0.2, scipy 1.15.1, pandas 2.2.3, scikit-learn 1.6.1
cho Drebin, lightgbm 4.5.0 [17] cho EMBER và tensorflow 2.18.0 cho DeepDrebin.
Phần lớn kết quả ở phần 4.2 chạy trên CPU 16 luồng. Trường ghi thiết bị chỉ
được thêm vào tệp kết quả ở giai đoạn sau nên 43 trong 54 tệp không khai nó,
trong đó có tệp chứa con số DeepDrebin 0,4922 dùng xuyên suốt chương này: con
số ấy đến từ GPU Tesla T4, còn cùng seed trên CPU 16 luồng cho 0,4708. Drebin
không chịu ảnh hưởng vì mô hình này gần như tất định. Mỗi kết quả được ghi kèm
dòng lệnh đã sinh ra nó, nên mọi con số trong phần này truy ngược được.

Đơn vị đối chiếu ở các mục sau là một ô, tức một đại lượng đơn mà bản tái lập
sinh ra và đem so với bài báo. Ngưỡng mặc định để gọi một ô là khớp đặt ở 0,05
theo thang AUT; vài đại lượng đặt riêng chặt hơn, chẳng hạn 0,02 cho bảng cửa
sổ quan sát và 0,01 cho mức tăng ở case study EMBER. Các bảng đối chiếu của
phần 4.2 dùng một trong hai cách trình bày: hoặc hai cột riêng cho bản tái lập
và cho [1], hoặc một ô ghi cả hai giá trị ngăn nhau bằng dấu gạch chéo, giá
trị của bản tái lập đứng trước. Ô in đậm là ô vượt ngưỡng 0,05 ở mọi bảng; hai
ngưỡng chặt hơn chỉ dùng trong phần bình luận chứ không dùng để đánh dấu ô.

### Dataset and Feature Selection

Bài báo mô tả phân phối của tập Android theo từng tháng, và năm đại lượng đọc
được từ hình ấy đều khớp với bản tái lập: tổng 259.230 mẫu, 26.387 malware,
232.843 goodware, tỉ lệ malware trung bình theo tháng 10,02 % so với 10 % bài
nêu, và 60 tháng được phủ. Đây là điểm xuất phát chung cho mọi thực nghiệm
trên miền Android, nên việc nó khớp hoàn toàn xác nhận rằng bản tái lập đang
làm việc trên đúng tập dữ liệu mà bài báo dùng.

Bài báo so sánh hiệu năng trước và sau khi rút không gian đặc trưng xuống
10.000 chiều, chọn theo trọng số lớn nhất của classifier. Chú thích của hình
không in giá trị nào; hai bảng con đã rút gọn dùng đúng cấu hình của phép đo
suy giảm chuẩn nên đối chiếu được qua giá trị công bố ở đó.

| | Reproduction | [1] |
|---|--:|--:|
| Drebin, 10.000 đặc trưng, AUT(F1, 48m) | 0,4962 | 0,50 |
| DeepDrebin, 10.000 đặc trưng, AUT(F1, 48m) | 0,4922 | 0,49 |

Hai bảng con còn lại, ứng với toàn bộ không gian đặc trưng, không có cấu hình
nào khác trong bài để mượn số. Bản tái lập đo được 0,4721 cho Drebin và 0,4194
cho DeepDrebin, tức việc rút gọn đặc trưng *nâng* AUT lên 0,0241 ở Drebin. Ở
DeepDrebin hiệu thô là 0,0728 nhưng hai số không cùng thiết bị; đo lại trên
cùng CPU thì còn 0,0515, nhỏ hơn biên độ 0,0539 mà riêng việc đổi seed gây ra,
nên mức nâng ở mô hình này không kết luận được. Vì bài báo chỉ in giá trị cho
hai hình con đã rút gọn, mức chênh này không có đối chứng, dù nó chính là đại
lượng mà hình được vẽ ra để thể hiện.

## 4.2 Evaluations

Tám thực nghiệm dưới đây mang nhãn E1 tới E8 theo đúng trình tự mà [1] triển
khai. Sáu nhãn đầu bám các bước của bài báo và đặt con số tái lập cạnh con số
đã công bố; hai nhãn cuối là phần báo cáo tự mở rộng. Nhãn E không tương ứng
một–một với các mục của bài báo, vì một vài bước của bài gộp nhiều bảng và
hình vào cùng một lập luận, còn một vài bước khác lại tách ra.

### E1 — Temporal Bias

Thực nghiệm trung tâm của phần chẩn đoán là phép so bốn cách bố trí thời gian:
cùng một bộ dữ liệu và cùng hai mô hình, chỉ đổi cách bố trí thời gian giữa
tập huấn luyện và tập kiểm thử, rồi đọc F1 thu được. Bốn cách bố trí là
10-fold CV, hai biến thể vi phạm C1 và C2, và cách bố trí thoả cả hai. Mỗi
cách lại nhân với bốn tổ hợp tỉ lệ malware, cho 16 ô mỗi mô hình.

**Drebin.** Mười sáu ô dưới đây là bốn cách bố trí thời gian nhân bốn tổ hợp
tỉ lệ lớp, đo trên classifier tuyến tính. Dòng đầu và dòng cuối là hai cực
đáng so nhất, vì dòng đầu là cách đánh giá phổ biến trong các công bố trước
còn dòng cuối là cách đánh giá mà [1] yêu cầu.

| Setting | δ=10 %, φ=10 % | δ=10 %, φ=90 % | δ=90 %, φ=10 % | δ=90 %, φ=90 % |
|---|--:|--:|--:|--:|
| 10-fold CV | 0,864 / 0,85 | 0,584 / 0,55 | 0,908 / 0,91 | 0,985 / 0,98 |
| Temporally inconsistent | 0,671 / 0,64 | 0,453 / 0,48 | **0,775 / 0,71** | **0,936 / 0,49** |
| Inconsistent gw/mw windows | 0,323 / 0,30 | **0,536 / 0,42** | 0,358 / 0,31 | 0,801 / 0,77 |
| Temporally consistent | 0,467 / 0,47 | **0,333 / 0,39** | 0,521 / 0,53 | 0,829 / 0,80 |

**DeepDrebin.** Cùng mười sáu cấu hình ấy, đo lại trên *multi-layer
perceptron* dựng trên đúng không gian đặc trưng mà Drebin dùng. Vì hai bảng
chỉ khác nhau ở classifier, chênh lệch giữa chúng đọc được trực tiếp theo từng
ô, và trong cả phần 4.2 thì đây là chỗ duy nhất tách được ảnh hưởng của mô
hình khỏi ảnh hưởng của cách bố trí dữ liệu.

| Setting | δ=10 %, φ=10 % | δ=10 %, φ=90 % | δ=90 %, φ=10 % | δ=90 %, φ=90 % |
|---|--:|--:|--:|--:|
| 10-fold CV | 0,880 / 0,84 | **0,601 / 0,51** | 0,918 / 0,88 | 0,985 / 0,98 |
| Temporally inconsistent | **0,693 / 0,62** | **0,484 / 0,38** | **0,791 / 0,66** | 0,907 / 0,92 |
| Inconsistent gw/mw windows | 0,324 / 0,37 | **0,586 / 0,42** | **0,328 / 0,39** | 0,822 / 0,78 |
| Temporally consistent | **0,524 / 0,36** | 0,361 / 0,39 | **0,582 / 0,39** | 0,835 / 0,84 |

Ô in đậm là ô vượt ngưỡng 0,05: Drebin khớp 12 trên 16 ô, DeepDrebin 8 trên
16. Tính chung là hai mươi trên 32 ô, nhưng điều đáng đọc ở bảng này không
phải tỉ lệ ấy mà là kết luận định tính mà nó chống đỡ. Ở Drebin, cả bốn ô của
10-fold CV đều khớp và ba trong bốn ô của cách bố trí thoả cả hai ràng buộc
cũng khớp, nên khoảng cách giữa hai cách bố trí ấy, từ 0,85 xuống 0,47 theo số
của bài, tái lập được; ở DeepDrebin khoảng cách tương ứng là từ 0,84 xuống
0,36. Kết luận định tính của bài báo do đó đứng vững: cách bố trí thời gian
một mình đã đủ làm F1 chênh gần hai lần, và chênh về phía lạc quan. Kết quả
này là minh hoạ trực tiếp cho tính phụ thuộc mục đích mà Data Quality gán cho
chất lượng dữ liệu: cùng một tập dữ liệu và cùng một mô hình, con số 0,85 đạt
yêu cầu nếu mục đích là so hai thuật toán trong phòng thí nghiệm, và không đạt
nếu mục đích là ước lượng hiệu năng khi triển khai [4, Ch13 §1.3.1].

Các ô lệch tập trung ở DeepDrebin và ở các cấu hình tỉ lệ cực đoan. Tại ô
$\delta$ bằng 90 % kết hợp $\varphi$ bằng 90 % của cách bố trí *temporally
inconsistent*, bài báo ghi 0,49 cho Drebin và 0,92 cho DeepDrebin. Khoảng cách
0,43 giữa hai mô hình trong cùng một ô lớn gấp tám lần biên độ seed đo ở E7,
và bản tái lập không dựng lại được nó. Báo cáo không phân định được giữa hai
cách giải thích, rằng đó là một lỗi in, hay đó là kết quả của đúng một lần rút
ngẫu nhiên rơi vào vùng cá biệt. Phép hạ mẫu trong thư viện của tác giả lấy
mẫu bằng *random.sample* không cố định seed, nên mỗi ô của bài là kết quả của
đúng một lần rút.

### E2 — Spatial Bias

> *[HÌNH — thiên lệch không gian: Precision, Recall và F1 theo δ và theo φ,
> ba bảng con cho mỗi mô hình; bản tái lập đặt cạnh [1]. Chèn ở bản LaTeX.]*

Ba hình về thiên lệch không gian không công bố giá trị tuyệt đối mà phát biểu
các quan hệ đơn điệu: khi tăng tỉ lệ malware trong tập kiểm thử thì Precision
của lớp malware tăng, F1 tăng theo một cách giả tạo, Precision của lớp
goodware giảm, còn Recall của lớp malware không đổi; khi tăng tỉ lệ malware
trong tập huấn luyện thì Recall tăng và Precision giảm.

Mười tám ô kiểm các quan hệ ấy đều tái lập đúng chiều, trên cả Drebin và
DeepDrebin. Hình thứ hai là trường hợp riêng: nó minh hoạ bằng dữ liệu tổng
hợp hai chiều, nên bản tái lập sinh lại dữ liệu ấy theo mô tả chứ không dùng
dữ liệu của bài. Lý do nằm ở chính dạng phát biểu. Các quan hệ này nói về
chiều biến thiên chứ không về giá trị, nên chúng không nhạy với những khác
biệt cài đặt làm lệch các con số ở những mục khác. Nói theo Data Quality,
chúng là *quy tắc* chứ không phải số đo, mà quy tắc chất lượng là một dạng
metadata có thể kiểm lại độc lập với lần chạy sinh ra nó [4, Ch13 §2.7.1]. Đây
là thực nghiệm duy nhất trong phần 4.2 mà cả hai mô hình cùng khớp ở mọi ô, và
dạng phát biểu là thứ phân biệt nó với những thực nghiệm còn lại.

### E3 — Performance Under Time Decay

> *[HÌNH — đường suy giảm F1, Precision và Recall theo 48 ô kiểm thử tháng,
> Drebin và DeepDrebin; bản tái lập đặt cạnh [1]. Chèn ở bản LaTeX.]*

Kết quả chính xuất hiện khi cả ba ràng buộc được tôn trọng: huấn luyện trên
2014, kiểm thử theo từng tháng của 2015–2018, tỉ lệ malware giữ ở σ̂. Đây là
cấu hình gốc mà các mục sau lấy làm *baseline*.

| | Reproduction | [1] |
|---|--:|--:|
| Drebin, AUT(F1, 48m) | 0,4962 | 0,50 |
| DeepDrebin, AUT(F1, 48m) | 0,4922 | 0,49 |

Đây cũng là phép so sánh giữa hai thuật toán mà bài báo đặt ra, và là chỗ bản
mở rộng sửa lại kết luận của bản hội nghị. Mục *TESSERACT: Revealing Hidden
Performance* của bài báo ghi rằng ở bản 2019, mô hình *deep learning* tỏ ra
vượt trội về *robustness* sau khi áp C1, C2 và C3; nhìn trên khung thời gian
dài hơn thì nhận định ấy không còn đứng vững, và hiệu năng tổng thể của nó
ngang với các mô hình truyền thống khi không thể huấn luyện lại, dù hai năm
đầu nó vẫn nhỉnh hơn.

Bản tái lập xác nhận vế thứ nhất. Trên cửa sổ 48 tháng, hai mô hình cách nhau
0,0040 trong bản tái lập và 0,01 theo số công bố, tức dưới ngưỡng 0,02 mà
chính bài báo dùng để gọi một mô hình là vượt trội so với mô hình kia. Vế thứ
hai thì không kết luận được, vì nó đổi theo seed. Trên cửa sổ 24 tháng, nơi
bài báo đặt lợi thế của mô hình *deep learning*, bài báo ghi 0,609 cho Drebin
và 0,636 cho DeepDrebin, cách nhau 0,027; ở seed mặc định bản tái lập đo được
0,6087 và 0,6101, khoảng cách còn 0,0014. Nhưng chạy lại riêng DeepDrebin với
ba seed khác, chỉ đổi seed của phép hạ mẫu và giữ nguyên giá trị Drebin vì mô
hình này gần như tất định, cho 0,6359, 0,6345 và 0,6155, tức khoảng cách
0,0272, 0,0258 và 0,0068. Hai trong bốn seed dựng lại gần đúng con số 0,027
của bài báo, nên lợi thế hai năm đầu nằm trong khoảng dao động do seed gây ra
chứ không bị bác bỏ: một lần chạy đơn lẻ không đủ để khẳng định hay phủ định
nó.

Bài báo trải cùng kết quả ấy ra năm độ dài cửa sổ quan sát từ 3 đến 48 tháng,
tổng cộng 31 ô mỗi mô hình, và đánh dấu từng cửa sổ mà một trong hai mô hình
vượt lên. Bản tái lập tính lại toàn bộ 62 ô từ chính chuỗi 48 điểm đo hàng
tháng, không phải huấn luyện thêm lần nào.

**Cửa sổ 3 tháng.** Mười sáu cửa sổ liên tiếp phủ kín 48 tháng kiểm thử, cột
đầu ghi tháng kết thúc của mỗi cửa sổ. Cửa sổ càng ngắn thì giá trị càng nhạy
với biến động của riêng một quý, nên đây là bảng có biên độ dao động lớn nhất
trong hai bảng.

| End month | Drebin | DeepDrebin |
|--:|--:|--:|
| 3 | 0,7511 / 0,75 | 0,7474 / 0,72 |
| 6 | 0,7444 / 0,74 | 0,7011 / 0,70 |
| 9 | 0,7384 / 0,74 | 0,7276 / 0,69 |
| 12 | 0,6188 / 0,62 | 0,6318 / 0,67 |
| 15 | 0,5009 / 0,50 | **0,5129 / 0,59** |
| 18 | 0,5333 / 0,53 | 0,5307 / 0,56 |
| 21 | 0,5644 / 0,57 | 0,6222 / 0,60 |
| 24 | 0,4096 / 0,41 | 0,4185 / 0,41 |
| 27 | 0,3138 / 0,31 | 0,2382 / 0,23 |
| 30 | 0,3322 / 0,33 | 0,2819 / 0,26 |
| 33 | 0,4587 / 0,46 | 0,4808 / 0,44 |
| 36 | 0,4385 / 0,44 | 0,4678 / 0,44 |
| 39 | 0,3981 / 0,40 | 0,3901 / 0,37 |
| 42 | 0,4320 / 0,43 | 0,4425 / 0,41 |
| 45 | 0,5463 / 0,55 | 0,5539 / 0,52 |
| 48 | 0,1361 / 0,14 | 0,1125 / 0,13 |

**Các cửa sổ còn lại.** Bốn độ dài cửa sổ từ 6 tới 48 tháng gộp chung một
bảng; cột đầu là $\tau$, cột thứ hai là tháng kết thúc. Mỗi độ dài cho số ô ít
hơn độ dài trước đó vì cửa sổ dài hơn thì phủ hết kỳ kiểm thử bằng ít lần hơn,
nên dòng cuối cùng chỉ còn một ô và trùng với giá trị trọn kỳ.

| τ | End month | Drebin | DeepDrebin |
|--:|--:|--:|--:|
| 6 | 6 | 0,7505 / 0,75 | 0,7180 / 0,71 |
|  | 12 | 0,6902 / 0,69 | 0,6871 / 0,69 |
|  | 18 | 0,5073 / 0,51 | **0,5174 / 0,57** |
|  | 24 | 0,5029 / 0,50 | 0,5336 / 0,52 |
|  | 30 | 0,3208 / 0,32 | 0,2560 / 0,24 |
|  | 36 | 0,4524 / 0,46 | 0,4798 / 0,44 |
|  | 42 | 0,4044 / 0,40 | 0,4032 / 0,38 |
|  | 48 | 0,3502 / 0,35 | 0,3426 / 0,33 |
| 12 | 12 | 0,7165 / 0,72 | 0,6981 / 0,69 |
|  | 24 | 0,5098 / 0,51 | 0,5303 / 0,55 |
|  | 36 | 0,3934 / 0,39 | 0,3752 / 0,35 |
|  | 48 | 0,3920 / 0,39 | 0,3894 / 0,37 |
| 24 | 24 | 0,6087 / 0,61 | 0,6101 / 0,62 |
|  | 48 | 0,3940 / 0,39 | 0,3859 / 0,36 |
| 48 | 48 | 0,4962 / 0,50 | 0,4922 / 0,49 |

Ở ngưỡng 0,05 dùng chung cho chương 4, 60 trên 62 ô khớp. Siết xuống 0,02,
ngưỡng mà chính bài báo dùng, thì Drebin giữ nguyên cả 31 ô còn DeepDrebin chỉ
còn 14. Độ lệch lớn nhất của Drebin trên mọi cửa sổ là 0,008. Vì các dấu vượt
trội ấy được suy ra từ hiệu giữa hai dòng, một dòng DeepDrebin chỉ khớp ở chưa
tới một nửa số ô thì không đủ để dựng lại cách phân phối chúng. Khác biệt giữa
hai mô hình nằm ở mức độ tái lập được chứ không ở hiệu năng, và hiện tượng ấy
còn lặp lại ở những mục sau; nguyên nhân của nó được đo riêng ở E7.

### E4 — Tuning the Training Ratio

Algorithm 1 được đánh giá ở bước kế tiếp: thay vì đặt φ bằng σ̂, thuật toán dò
trên lưới để tìm φ tối ưu cho từng mục tiêu, rồi báo AUT thu được. Một chi
tiết của thuật toán không được tái lập: mục *Tuning Training Ratio* của bài
báo nói bước hạ mẫu goodware ưu tiên những điểm gần biên quyết định, nhưng
không nói khoảng cách lấy từ classifier nào hay ở vòng huấn luyện nào, nên cả
bản tái lập lẫn mã mà nhóm tác giả phát hành đều hạ mẫu đồng đều trên toàn lớp
goodware.

| Model | Target | Reproduction | [1] |
|---|---|--:|--:|
| Drebin | σ̂ | 0,4962 | 0,50 |
| Drebin | φ* cho F1 | 0,5230 | 0,51 |
| Drebin | φ* cho Precision | **0,4819** | **0,39** |
| Drebin | φ* cho Recall | **0,4212** | **0,37** |
| DeepDrebin | σ̂ | 0,4922 | 0,49 |
| DeepDrebin | φ* cho F1 | **0,4275** | **0,53** |
| DeepDrebin | φ* cho Precision | **0,4738** | **0,32** |
| DeepDrebin | φ* cho Recall | **0,5547** | **0,30** |

Ba trong tám ô khớp, và hình dạng của khoảng lệch đáng chú ý hơn độ lớn. Cấu
hình σ̂ khớp ở cả hai mô hình, nên mô hình và dữ liệu không phải nơi hai bên
tách nhau. Trong sáu cấu hình đã tinh chỉnh, chỉ φ* cho F1 của Drebin khớp;
năm cấu hình còn lại lệch, và bốn trong năm lệch về phía bản tái lập *cao hơn*
bài báo.

Bài báo in kèm giá trị φ* mà thuật toán chọn, nên điểm dừng của lưới so trực
tiếp được. Ô in đậm dưới đây là ô chênh quá một bước lưới, tức quá 0,05. Khác
với các bảng trước, hai cột số ở đây không phải hiệu năng mà là tham số đầu
vào mà thuật toán tự chọn, nên chúng kiểm được bước dò chứ không kiểm mô hình.

| Model | Target | φ* reproduction | φ* [1] |
|---|---|--:|--:|
| Drebin | F1 | **0,30** | **0,55** |
| Drebin | Precision | 0,10 | 0,05 |
| Drebin | Recall | **0,80** | **0,95** |
| DeepDrebin | F1 | 0,20 | 0,20 |
| DeepDrebin | Precision | 0,10 | 0,05 |
| DeepDrebin | Recall | **0,55** | **0,95** |

Phép so này tách được hai nguyên nhân vốn bị trộn vào nhau. Ở DeepDrebin tại
mục tiêu F1, lưới dừng đúng cùng một điểm φ* bằng 0,20, vậy mà AUT vẫn lệch
0,10; khoảng lệch ấy do đó thuộc về cài đặt mô hình chứ không thuộc về bước
dò. Ngược lại ở Drebin tại cùng mục tiêu, lưới dừng ở hai điểm khác hẳn nhau,
0,30 so với 0,55, mà AUT lại khớp; mặt AUT quanh cực trị phẳng tới mức một
khoảng φ rộng cho gần cùng một giá trị, nên φ* khớp hay không khớp tự nó không
nói lên nhiều. Với mục tiêu Precision, cả hai mô hình của bản tái lập dừng
ngay tại giá trị khởi tạo mà Algorithm 1 đặt bằng σ̂, tức không điểm nào trên
lưới vượt được điểm xuất phát. Điểm xuất phát ấy không trùng với cấu hình σ̂
của bảng trên, và đó là lý do AUT của nó bằng 0,4819 chứ không bằng 0,4962.
Thuật toán khởi tạo φ bằng tỉ lệ malware của khối ProperTr, tức phần tập huấn
luyện còn lại sau khi cắt bốn tháng làm validation, bằng 0,1022; còn cấu hình
σ̂ lấy tỉ lệ của trọn tập huấn luyện mười hai tháng, bằng 0,0987. Áp 0,1022
lên tập mười hai tháng vì vậy vẫn là một phép hạ mẫu: tập huấn luyện tụt từ
57.740 xuống 55.728 mẫu, mất 2.012 goodware.

Bài báo không công bố số mẫu huấn luyện. Vì Algorithm 1 hạ mẫu goodware để đạt
φ, mỗi giá trị φ ứng với một kích thước tập huấn luyện khác nhau: tại mục tiêu
F1, bản tái lập giữ 18.990 mẫu cho Drebin và 28.485 mẫu cho DeepDrebin, so với
57.740 mẫu của cấu hình σ̂.

Hai giới hạn của chính bước *grid search* giải thích phần còn lại, và cả hai
đọc được từ dữ liệu lưới mà bản tái lập ghi lại trong quá trình chạy. Điểm
chung của chúng là không nằm ở mô hình hay ở dữ liệu, mà ở khoảng cách giữa
đặc tả của thuật toán và điều kiện thực tế của tập huấn luyện.

**Lưới không xuống được dưới tỉ lệ sẵn có của tập.** Dòng 7 của Algorithm 1 hạ
mẫu goodware để đạt φ. Phần tập huấn luyện còn lại sau khi cắt bốn tháng làm
validation có 4.415 malware và khoảng 38.800 goodware, nên tỉ lệ thấp nhất đạt
được bằng cách chỉ bỏ goodware chính là tỉ lệ sẵn có, 0,1022. Muốn xuống φ
bằng 0,05 thì buộc phải cắt cả malware: tại điểm ấy bản tái lập ghi nhận lớp
malware tụt từ 4.415 xuống 2.040, và ghi một cảnh báo vì thao tác đó không
phải thứ dòng 7 mô tả. Bài báo công bố φ* cho Precision bằng 5 % ở cả hai mô
hình, tức một điểm nằm dưới sàn ấy, mà không nói đã đạt tới nó bằng cách nào.

**φ* đổi theo seed.** Chạy lại toàn bộ lưới với ba seed, chỉ đổi seed của phép
hạ mẫu, cho φ* cho F1 lần lượt 0,30, 0,20 và 0,25 ở Drebin, và 0,20, 0,25,
0,20 ở DeepDrebin: biên độ một tới hai bước lưới, trong khi bước lưới là 0,05.
AUT trên tập validation tại ba điểm ấy chỉ chênh 0,0126 ở Drebin, nên không
phải hiệu năng dao động mạnh mà là mặt AUT phẳng tới mức seed đủ sức quyết
định điểm cực trị. Vì phép hạ mẫu của thư viện không cố định seed, φ* mà bài
báo công bố là kết quả của một lần rút duy nhất, không kèm thông tin nào về độ
ổn định của nó.

Bài báo kiểm cùng thuật toán trên ba bố trí huấn luyện/kiểm thử khác, với cả
hai mô hình. Chú thích của hình phát biểu rằng kết quả sau tinh chỉnh tốt hơn
kết quả gốc ở mọi hình con, *hoặc hiệu năng cao hơn, hoặc ổn định hơn*. Bản
tái lập đo mức thay đổi AUT như sau.

| Panel | Training set | Drebin | DeepDrebin |
|---|---|--:|--:|
| a, d | 2014, kiểm 2015–2018 | +0,0268 | −0,0647 |
| b, e | 2015, kiểm 2016–2017 | +0,0011 | −0,0408 |
| c, f | 2016, kiểm 2017–2018 | −0,0847 | −0,0033 |

Lấy 0,02 làm ngưỡng, đúng ngưỡng mà bài báo dùng, thì một bảng con cải thiện,
hai bảng con thay đổi không đáng kể và ba bảng con giảm. Vế thứ nhất của phát
biểu trong chú thích do đó không tái lập được. Vế thứ hai, về độ ổn định,
không bị bác bỏ ở đây: AUT là trung bình nên nó không đo độ dao động, và bài
báo không nêu đại lượng nào để kiểm vế ấy.

### E5 — Case Study: Windows PE

> *[HÌNH — đường suy giảm trên EMBER qua 21 ô kiểm thử tháng, trước và sau
> Algorithm 1. Chèn ở bản LaTeX.]*

Mục *Case Study: EMBER* của bài báo áp cùng phương pháp lên EMBER để kiểm xem
kết luận có vượt ra khỏi Android không. Trước khi so được hiệu năng thì phải
dựng lại được tập dữ liệu, và bước chuẩn bị dữ liệu ấy là nơi bản tái lập
không bám được theo bài báo.

| | Reproduction | [1] |
|---|--:|--:|
| goodware, 2017–2018 | 700.000 | 255.499 |
| malware, 2017–2018 | 800.000 | 148.231 |
| tổng | 1.500.000 | 403.730 |
| tỉ lệ malware | 53,3 % | 36,7 % |
| số tháng | 24 | 24 |

Bài báo không kèm quy tắc nào để đi từ dữ liệu công khai tới cặp số của nó.
Bản tái lập liệt kê vét cạn các khả năng: mọi tổ hợp của các phần chia train
và test do chính EMBER định nghĩa, có và không lọc theo năm, có và không khử
bản trùng chéo giữa hai bản phát hành. Tổ hợp gần nhất vẫn còn lệch 107.268
mẫu. Tỉ lệ malware mà bài công bố thấp hơn tỉ lệ của mọi tháng trong dữ liệu
công khai, trừ một tháng, nên lớp malware đã bị hạ mẫu theo một quy tắc không
xuất hiện trong bài. Bước khử bản trùng cho thêm một kết quả phụ: 25.652 giá
trị *hash* xuất hiện ở cả hai bản phát hành, toàn bộ thuộc lớp goodware, với
nhãn và ngày tháng trùng khớp.

Khoảng lệch ấy kéo theo một hệ quả đo được. Tỉ lệ malware trên tập huấn luyện
của bản tái lập là 0,4913, trong khi bài báo gọi 0,25 là tỉ lệ gốc của tập
huấn luyện mà nó dùng. Điểm xuất phát của Algorithm 1 do đó đã khác gần gấp
đôi trước khi thuật toán chạy dòng đầu tiên.

Dù tập dữ liệu không trùng với tập dữ liệu của bài báo, bốn cấu hình dưới đây
vẫn so được với nhau vì chúng dùng chung một tập dữ liệu và một mô hình, chỉ
khác nhau ở ràng buộc được áp. Chúng cho thấy từng ràng buộc lấy đi bao nhiêu
hiệu năng khi được bật thêm vào.

| Configuration | Value |
|---|--:|
| 10-fold CV, không có trục thời gian | 0,9887 |
| đánh giá tiến theo thời gian, tỉ lệ kiểm thử để tự nhiên | 0,9133 |
| thêm C3 trên tập kiểm thử, φ giữ nguyên | 0,8832 |
| ép φ bằng 0,25 theo đúng con số bài báo nêu | 0,8744 |

Dòng đầu không phải AUT mà là F1 trung bình trên mười *fold*, độ lệch chuẩn
giữa các *fold* là 0,0004; bài báo vẽ đường này nhưng không in giá trị cho nó.
Khoảng cách 0,1144 giữa dòng đầu và dòng cuối là luận điểm của [1] thu về một
con số: cùng mô hình và cùng tập dữ liệu, đã hạ mẫu về cùng tỉ lệ σ̂, phép
đánh giá trộn đều mọi tháng báo cao hơn 0,11 so với phép đánh giá huấn luyện
trên ba tháng đầu rồi kiểm thử tiến về sau. Riêng việc áp C3 lên tập kiểm thử
lấy đi 0,0301.

Bốn cấu hình trên cho một bức tranh nội bộ nhất quán, nhưng chỉ hai trong số
đó có con số tương ứng trong bài báo để đối chiếu. Bảng dưới đây đặt chúng
cạnh nhau, kèm cả giá trị φ* mà lưới dừng lại và mức thay đổi mà Algorithm 1
mang lại, vì phát biểu của bài báo là về mức thay đổi chứ không về mức tuyệt
đối:

| | Reproduction | [1] |
|---|--:|--:|
| AUT(F1, 21m), trước tinh chỉnh | **0,8744** | **0,80** |
| AUT(F1, 21m), sau Algorithm 1 | 0,8744 | 0,83 |
| φ* cho F1 | **0,25** | **0,50** |
| mức thay đổi nhờ Algorithm 1 | **−0,0088** | **+0,03** |
| số ô kiểm thử | 21 | 21 |

Bảng trên chỉ đọc đúng khi phân biệt được hai điểm xuất phát khác nhau. Cấu
hình chưa tinh chỉnh của bản tái lập là dòng thứ ba, nơi φ giữ nguyên tỉ lệ
0,4913 của tập huấn luyện; dòng thứ tư ép φ xuống 0,25 chỉ để bắt chước điểm
xuất phát mà bài báo nêu, và đó là dòng đem so với 0,80. Algorithm 1 chạy trên
dòng thứ ba lại dừng đúng tại φ bằng 0,25, nên hai dòng trùng giá trị; mức
thay đổi −0,0088 đo từ dòng thứ ba, không phải từ dòng thứ tư. Mức hiệu năng
sau tinh chỉnh khớp, nhưng mức thay đổi thì ngược dấu, và phát biểu của mục
*Case Study: EMBER* trong bài là mức tăng chứ không phải mức tuyệt đối. Vì tập
dữ liệu đã khác ngay từ bước chuẩn bị dữ liệu, mâu thuẫn này không quy được về
một nguyên nhân duy nhất: nó có thể đến từ quy tắc lọc không công bố, từ điểm
xuất phát khác nhau của *grid search*, hoặc từ cả hai. Còn một yếu tố nữa tác
động lên mọi con số của mục này. Bộ trích đặc trưng mà EMBER phát hành không
chạy được trên *scikit-learn* hiện hành và phải vá; bản tái lập chọn cách vá
tái hiện đúng hành vi của phiên bản cũ, nhưng một cách vá hợp lý khác sẽ cho
vector đặc trưng khác.

### E6 — Delaying Time Decay

> *[HÌNH — ba chiến lược trì hoãn: huấn luyện lại tăng dần, active learning
> và từ chối phân loại, mỗi chiến lược một đường hiệu năng theo thời gian kèm
> đường chi phí. Chèn ở bản LaTeX.]*

Mục *Delaying Time Decay* của bài báo đo ba chiến lược giữ hiệu năng theo thời
gian, cùng chi phí của mỗi chiến lược. Với 79 ô, đây là nhóm thực nghiệm lớn
nhất của phần này, và cũng là nhóm mà bản tái lập bám sát bài báo nhất nếu
tính theo số ô khớp.

| Artifact | Match | Mismatch | Not published | Not produced |
|---|--:|--:|--:|--:|
| Huấn luyện lại tăng dần | 2 | 0 | 0 | 0 |
| Active learning | 10 | 0 | 0 | 0 |
| Từ chối phân loại | 0 | 0 | 4 | 1 |
| Bảng hiệu năng–chi phí | 43 | 17 | 0 | 2 |

**Hiệu năng ở cấu hình $\varphi=\hat{\sigma}$.** Sáu dòng là sáu mức can
thiệp, từ không cập nhật gì tới huấn luyện lại hàng tháng; bốn cột là hai mô
hình nhân hai độ dài cửa sổ quan sát. Dòng đầu trùng với kết quả của E3, nên
nó là *baseline* để đối chiếu năm cấu hình còn lại.

| Delay method | Drebin 48m | DeepDrebin 48m | Drebin 24m | DeepDrebin 24m |
|---|--:|--:|--:|--:|
| No update | 0,4962 / 0,496 | 0,4922 / 0,489 | 0,6087 / 0,609 | 0,6101 / 0,636 |
| AL: 1 % | 0,6217 / 0,632 | 0,6646 / 0,651 | 0,7138 / 0,723 | **0,7345 / 0,660** |
| AL: 5 % | 0,6903 / 0,698 | 0,7412 / 0,713 | 0,7769 / 0,778 | **0,8072 / 0,709** |
| AL: 10 % | 0,7043 / 0,705 | 0,7472 / 0,753 | 0,8080 / 0,808 | **0,8143 / 0,757** |
| AL: 25 % | 0,7662 / 0,763 | 0,8296 / 0,793 | 0,8081 / 0,809 | **0,8313 / 0,775** |
| Inc. retrain | 0,7939 / 0,794 | 0,8323 / 0,819 | 0,8081 / 0,808 | 0,8288 / 0,812 |

**Hiệu năng ở cấu hình $\varphi=\varphi^*_{F_1}$.** Cùng sáu mức can thiệp và
bốn cột ấy, đo lại sau khi Algorithm 1 đã chọn tỉ lệ huấn luyện. Bảng này kiểm
một câu hỏi riêng: hai biện pháp có cộng dồn hay không, tức tinh chỉnh tỉ lệ
có còn mua thêm được hiệu năng khi mô hình vốn đã được cập nhật. Giá trị φ
dùng ở đây là φ* mà [1] công bố, 0,55 cho Drebin, chứ không phải 0,30 mà bản
tái lập tự dò ở E4; chọn như vậy để bảng đặt cạnh được bảng tương ứng của bài
báo. Hệ quả là dòng No update của Drebin ở đây bằng 0,5033 chứ không bằng
0,5230 mà E4 báo cho cùng tên cấu hình, vì hai bảng hạ mẫu tới hai tỉ lệ khác
nhau. Ở DeepDrebin cả hai bên cùng dùng 0,20 nên không có khác biệt này.

| Delay method | Drebin 48m | DeepDrebin 48m | Drebin 24m | DeepDrebin 24m |
|---|--:|--:|--:|--:|
| No update | 0,5033 / 0,505 | **0,4364 / 0,534** | 0,6184 / 0,645 | **0,5519 / 0,667** |
| AL: 1 % | 0,6814 / 0,655 | 0,6656 / 0,657 | 0,7646 / 0,740 | **0,7400 / 0,686** |
| AL: 5 % | 0,7185 / 0,722 | 0,7397 / 0,735 | 0,8074 / 0,800 | **0,8059 / 0,735** |
| AL: 10 % | 0,7331 / 0,738 | 0,7499 / 0,764 | 0,8169 / 0,815 | **0,8302 / 0,761** |
| AL: 25 % | 0,7500 / 0,789 | 0,8380 / 0,801 | 0,8289 / 0,814 | 0,8338 / 0,791 |
| Inc. retrain | 0,8155 / 0,802 | 0,8380 / 0,838 | 0,8235 / 0,810 | 0,8392 / 0,834 |

**Chi phí.** $L_c$ đếm số nhãn phải gán trong 48 tháng; $Q_c$ đếm số mẫu bị
đẩy sang hàng đợi thủ công. Các giá trị dưới đây đều đo trên Drebin, và cột
cuối là hiệu giữa hai cột trước.

| Delay method | $L_c$ reproduction | $L_c$ [1] | Difference |
|---|--:|--:|--:|
| No update | 0 | 0 | 0 |
| AL: 1 % | 1.984 | 1.993 | −9 |
| AL: 5 % | 10.007 | 10.052 | −45 |
| AL: 10 % | 20.037 | 20.127 | −90 |
| AL: 25 % | 50.129 | 50.355 | −226 |
| Inc. retrain | 200.585 | 201.490 | −905 |

**Phép từ chối phân loại.** Bài báo chỉ công bố một điểm cho mỗi cấu hình chứ
không công bố cả đường, nên bản tái lập nội suy tuyến tính đường của mình tại
đúng mức $Q_c$ ấy rồi mới so. Cột $Q_c$ vì vậy là giá trị của bài báo, không
phải của bản tái lập.

| Configuration | $Q_c$ [1] | AUT(F1, 48m) | AUT(F1, 24m) |
|---|--:|--:|--:|
| $\varphi=\hat{\sigma}$ | 29.391 | 0,5750 / 0,537 | **0,7571 / 0,658** |
| $\varphi=\varphi^*_{F_1}$ | 10.891 | 0,5319 / 0,558 | **0,6537 / 0,717** |

Đọc chung bốn bảng trên, hai đường cong riêng của huấn luyện lại tăng dần và
của active learning khớp toàn bộ, và trong bảng trên thì cột Drebin khớp ở gần
như mọi mức gán nhãn, ở cả hai cấu hình φ. Kết luận định lượng của bài về quan
hệ giữa chi phí nhãn và hiệu năng do đó đứng vững: mỗi mức chi phí thêm vào
đều mua được đúng lượng hiệu năng mà bài báo hứa. Dãy số ấy cũng định lượng
được điều mà phần 3.5 mới chỉ nói bằng lời, rằng ba chiến lược là biện pháp
vận hành thường trực chứ không phải sửa chữa một lần: không mức chi phí nào
đưa AUT về gần 1, nên việc theo dõi liên tục là thứ phải trả tiền đều đặn chứ
không phải một hạng mục kết thúc được [4, Ch13 §1.3.6].

Mười bảy ô lệch của bảng hiệu năng–chi phí rơi vào bốn dạng, mỗi dạng một
nguyên nhân khác nhau. Bảy ô là AUT(F1, 24m) của DeepDrebin ở bốn mức active
learning, nơi bản tái lập cao hơn bài báo từ 0,054 đến 0,098. Cùng những cấu
hình ấy đo trên cửa sổ 48 tháng thì khớp toàn bộ, nên khoảng lệch nằm ở nửa
đầu chuỗi thời gian chứ không ở toàn chuỗi.

Năm ô là chi phí nhãn $L_c$, nơi bản tái lập luôn thấp hơn bài báo. Năm khoảng
chênh lần lượt là 9, 45, 90, 226 và 905, tức đúng 1, 5, 10, 25 và 100 % của
905, mà 905 là số mẫu của tháng kiểm thử cuối cùng. Nguyên nhân vì vậy là một
quy ước đếm chứ không phải khác biệt về hành vi: bài báo cộng cả số nhãn của
tháng ấy, dù không còn kỳ huấn luyện nào dùng tới chúng. Khoảng lệch dưới nửa
phần trăm này không đổi kết luận nào.

Ba ô thuộc phép từ chối phân loại và là mâu thuẫn chứ không phải sai lệch. Bài
báo công bố rằng chuyển từ σ̂ sang φ* vừa giảm số mẫu phải đưa sang hàng đợi
thủ công từ 29.391 xuống 10.891, vừa nâng AUT thêm 0,021. Bài không công bố
giá trị ngưỡng từ chối, còn mã được phát hành dò ngưỡng bằng *random search*
không cố định seed, nên bản tái lập thay bằng một phân vị trên p-value của tập
hiệu chuẩn. Nội suy tuyến tính đường cong từ chối thu được tại đúng hai giá
trị $Q_c$ của bài cho thấy AUT(F1, 48m) giảm 0,0431. Kết luận này chỉ đứng
được nhờ một bước sửa: phép hiệu chuẩn thông thường cắt bốn tháng khỏi tập
huấn luyện, khiến mô hình nền yếu đi và baseline tụt từ 0,4962 xuống 0,4054,
tức lệch 0,09, lớn hơn chính hiệu ứng đang đo. Bản tái lập dùng hiệu chuẩn
chéo 4-*fold* để baseline trở lại 0,4962 và hai cột mới so được với nhau.

Hai ô còn lại là cấu hình không cập nhật của DeepDrebin tại φ*, thấp hơn bài
báo 0,098 ở cửa sổ 48 tháng và 0,115 ở cửa sổ 24 tháng. Đây là cùng khoảng
lệch đã gặp ở E4 và có cùng nguyên nhân, vì hai nơi dùng chung một giá trị φ*
do bước *grid search* sinh ra.

Ba ô không sinh ra được của nhóm này đều cần một NCM dựa trên SoftMax mà bài
báo không đưa công thức: hai dòng Rejection của DeepDrebin trong bảng hiệu
năng–chi phí, và ô DeepDrebin của đường từ chối phân loại. Với classifier
tuyến tính thì khoảng cách tới siêu phẳng đóng vai trò ấy, nhưng mạng nơ-ron
không có đại lượng tương đương hiển nhiên, nên chỗ này không suy ra được từ mô
tả trong bài.

### E7 — Extension: Sources of Numerical Variance

Các mục trên nhiều lần gặp cùng một câu hỏi: một khoảng lệch 0,05 là phát hiện
hay là nhiễu. Bài báo không công bố đại lượng nào để trả lời, nên báo cáo đo
trực tiếp bằng ba thực nghiệm thăm dò, mỗi lần chỉ đổi một yếu tố.

| Factor varied | Model | Device | AUT(F1, 48m) spread |
|---|---|---|--:|
| số luồng CPU, từ 1 tới 64 | Drebin | CPU | 0,0012 |
| số luồng CPU, từ 1 tới 64 | DeepDrebin | CPU | 0,0120 |
| seed khởi tạo, bốn giá trị | DeepDrebin | CPU, ghim 16 luồng | 0,0539 |
| tính bất định của GPU | DeepDrebin | GPU | 0,0122 |

Hai lần chạy cùng một cấu hình trên CPU luôn cho kết quả trùng tới chữ số
cuối, nên biên độ ở hai dòng đầu hoàn toàn do số luồng gây ra. Dòng cuối thì
ngược lại: nó chính là khoảng chênh giữa hai lần chạy cùng cấu hình trên GPU
khi chế độ xác định tắt. Bật chế độ ấy lên thì hai lần chạy trùng nhau, đổi
lại thời gian chạy tăng 1,51 lần. Trên cùng mô hình DeepDrebin, seed là nguồn
dao động lớn nhất, gấp khoảng bốn lần rưỡi hai nguồn còn lại.

Thước đo này đổi cách đọc các mục trước. Biên độ seed 0,0539 bao trùm phần lớn
các ô lệch của bảng hiệu năng–chi phí ở DeepDrebin, nên những ô ấy không đủ cơ
sở gọi là mâu thuẫn. Ngược lại, khoảng lệch lên tới 0,25 ở E4 và khoảng lệch
về dấu ở case study EMBER sau tinh chỉnh và ở phép từ chối nằm ngoài mọi biên
độ đo được, nên chúng là khác biệt thực chất. Vì bài báo chạy DeepDrebin mà
không công bố seed, sai số này không loại trừ được từ phía người đọc. Có một
nguồn thứ tư mà probe không đo được: bài báo cài DeepDrebin bằng PyTorch còn
bản tái lập dùng Keras, với cùng kiến trúc và hyperparameter mà phụ lục
*Algorithm Hyperparameters* của bài báo nêu nhưng khác cách khởi tạo trọng số.
Một phần khoảng lệch của DeepDrebin ở các mục trên vì vậy thuộc về yếu tố này
chứ không thuộc về seed, và không có cách tách hai phần ấy ra. Biên độ seed
0,0539 xấp xỉ đúng bằng ngưỡng 0,05 mà phần 4.1 đặt để phân loại một ô là khớp
hay lệch. Ngưỡng ấy được chọn trước khi biên độ nhiễu được đo, và hoá ra nó
nằm đúng tại mức nhiễu của mô hình *deep learning*. Với DeepDrebin, nhãn khớp
vì vậy mang ít thông tin hơn hẳn so với Drebin, nơi biên độ nhỏ hơn bốn mươi
lần.

### E8 — Extension: The Choice of Time Axis

Bài báo dùng *dex_date* làm trục thời gian và có kiểm chứng lựa chọn ấy trên
25.000 ứng dụng. Thực nghiệm mở rộng ở đây hỏi một câu khác: nếu dùng trục
thời gian còn lại, là *vt_scan_date*, thì AUT đổi bao nhiêu, và phần đổi ấy do
trục hay do hệ quả kéo theo của trục. Cả hai trục đều thoả C1.

| Configuration | AUT(F1, 48m) |
|---|--:|
| *dex_date*, lựa chọn của bài báo | 0,4962 |
| *vt_scan_date* | 0,3429 |
| *dex_date*, tập huấn luyện hạ còn bằng cỡ và tỉ lệ lớp của *vt_scan_date* | 0,4050 |

Chuyển trục làm AUT giảm 0,1533, gần một phần ba giá trị gốc. Cấu hình đối
chứng ở dòng thứ ba tách khoảng giảm ấy làm hai: 0,0912, tức 59,5 %, đến từ
việc đổi trục làm tập huấn luyện 2014 vừa nhỏ đi vừa đổi tỉ lệ lớp, còn
0,0621, tức 40,5 %, là của riêng trục thời gian sau khi đã khử hai yếu tố ấy.
Nói cách khác, một quyết định về metadata mà cả hai phương án đều hợp lệ theo
C1 vẫn dịch chuyển kết quả cuối cùng gần ba lần biên độ seed đo ở E7. C1 ràng
buộc thứ tự thời gian nhưng không chỉ định lấy mốc thời gian nào, nên nó không
xác định duy nhất một phép chia dữ liệu. Việc chọn mốc nào là mốc có thẩm
quyền không phải lựa chọn kỹ thuật mà là một chuẩn cần được ban hành và bảo
trợ như một hoạt động thường trực [4, Ch03 §2.13]. Bản thân [1] cũng đi tới
kết luận ấy từ hướng khác, như chương Conclusion ghi lại.

## 4.3 Limitations of This Reproduction

Sáu giới hạn dưới đây khoanh phạm vi mà các con số ở phần 4.2 có hiệu lực, và
cần được đọc kèm với chúng. Ba giới hạn đầu nói về những gì bản tái lập không
đo được, ba giới hạn sau nói về những gì nó đo được nhưng không quy được về
một nguyên nhân duy nhất.

**Phạm vi so sánh.** Bản tái lập sinh ra 195 trong 198 ô, nhưng chỉ 130 ô có
con số tương ứng trong bài để đối chiếu. Sáu mươi lăm ô còn lại không có đối
chứng vì bài báo không công bố giá trị, nên chúng không nói gì về mức độ đúng
của [1]; mọi phép đếm khớp trong chương 4 đều tính trên 130 ô ấy, không phải
trên toàn bộ nội dung bài báo.

**Độ chắc của thước đo nhiễu.** Biên độ seed ở E7 đo trên bốn giá trị, chưa đủ
để lập khoảng tin cậy. Nó đủ để nói seed là nguồn dao động lớn nhất trong ba
nguồn đã đo, nhưng chưa đủ để khẳng định một ô lệch cụ thể nằm trong hay ngoài
phân phối.

**Phần không chạy được.** Ba ô DeepDrebin không có kết quả, nên kết luận về
phép từ chối phân loại của mô hình *deep learning* dựa hoàn toàn vào bài báo.
Case study PDF nằm ngoài phạm vi báo cáo vì không lấy được dữ liệu, nên mọi
phát biểu của bài báo về miền ấy đi qua báo cáo này mà không được kiểm lại lần
nào.

**Nguồn sai khác không tách được.** Với EMBER, tập dữ liệu đã khác ngay từ
bước chuẩn bị dữ liệu, nên mọi khoảng lệch phía sau đều mang chung một nguyên
nhân không khử được. Các con số ở E5 vì vậy nói được rằng kết quả không tái
lập được, nhưng không nói được vì sao ở mức chi tiết hơn.

**Tính độc lập của phép đo.** Phần đo của bản tái lập gọi vào chính thư viện
mà nhóm tác giả phát hành, như phần 4.1 liệt kê. Một ô khớp vì vậy chứng minh
rằng cấu hình và dữ liệu được dựng lại đúng, chứ không chứng minh rằng công
thức AUT hay phép chia theo thời gian là đúng: hai bên chạy cùng một đoạn mã
cho những bước ấy. Muốn kiểm cả phần đo thì phải cài lại nó từ định nghĩa
trong bài, việc mà báo cáo này không làm.

**Thước đo φ* chưa đủ dày.** Kết luận ở E4 rằng φ* đổi theo seed dựa trên ba
seed cho mỗi mô hình. Ba điểm đủ để cho thấy φ* không cố định, nhưng chưa đủ
để nói phân phối của nó rộng bao nhiêu, cũng như biên độ bốn seed ở E7 chưa đủ
lập khoảng tin cậy.
