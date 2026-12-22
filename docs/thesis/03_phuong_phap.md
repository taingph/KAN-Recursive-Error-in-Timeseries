# Chương 3. Cơ sở lý thuyết và phương pháp

## 3.1 Bài toán và ký hiệu

Gọi $x_t\in\mathbb{R}^{m}$ là vectơ $m=13$ chỉ tiêu nước thô của ngày $t$ sau khi chuẩn hóa. Tại *gốc dự báo* $t$, tức ngày cuối cùng có số đo, mô hình được dùng hai loại thông tin:

- cửa sổ trạng thái $s_t=(x_{t-L+1},\dots,x_t)$ gồm $L=15$ ngày gần nhất;
- vectơ lịch $c_{t+1}$ gồm 6 đặc trưng biết trước của ngày cần dự báo: bốn đặc trưng mùa (sin và cos của hai hài năm) và hai đặc trưng pha triều (sin và cos với chu kỳ 14,765 ngày).

Mô hình một bước không dự báo thẳng giá trị ngày mai mà dự báo *mức thay đổi* so với hôm nay:

$$F(s_t,c_{t+1})=x_t+g_\theta(s_t,c_{t+1})$$

::: {custom-style="SoCT"}
(3.1)
:::

trong đó $g_\theta$ là phần học được với tham số $\theta$. Nếu $g_\theta=0$, mô hình trở thành Persistence, tức giả định ngày mai giống hôm nay. Cách đặt này được chọn ở bước thử nghiệm nhỏ: khi dự báo thẳng giá trị, sai số một bước của các mạng nơ-ron cao hơn rõ rệt. Đổi lại, sai số ở $h=30$ trong thử nghiệm đó (ba fold, 2 seed) lớn hơn: MLP 1,247 so với 1,102, KAN 1,344 so với 1,138. Cách đặt này vì vậy có thể góp một phần vào sai số tích lũy của các mạng chưa điều chuẩn.

Dự báo đệ quy lặp lại ánh xạ $F$ với $h=1,\dots,H$ và $H=30$:

$$\hat{x}_{t+h}=F(\hat{s}_h,c_{t+h})$$

::: {custom-style="SoCT"}
(3.2)
:::

Ở đây $\hat{s}_h$ là cửa sổ 15 ngày đứng ngay trước ngày $t+h$, trong đó những ngày sau $t$ đã được thay bằng dự báo. Cửa sổ thật tương ứng là $s_h=(x_{t+h-L},\dots,x_{t+h-1})$. Ở bước đầu, hai cửa sổ trùng nhau. Từ $h=16$ trở đi, $\hat{s}_h$ chỉ còn chứa dự báo, không còn số đo nào. Các công thức dưới đây viết gọn $F(s_h)$ thay cho $F(s_h,c_{t+h})$ vì đặc trưng lịch luôn biết chính xác.

## 3.2 Mạng KAN và các hàm cơ sở

Một lớp KAN nhận vectơ $u$ và tính mỗi đầu ra bằng tổng của các hàm một biến, mỗi hàm nằm trên một cạnh:

$$y_o=\sum\limits_{i}\varphi_{oi}(u_i),\qquad \varphi_{oi}(u)=w_{oi}\,\mathrm{SiLU}(u)+\sum\limits_{n=1}^{8}c_{oin}B_n(u)$$

::: {custom-style="SoCT"}
(3.3)
:::

Nhánh thứ nhất là một hàm trơn cố định, $\mathrm{SiLU}(u)=u/(1+e^{-u})$, nhân với trọng số $w_{oi}$. Nhánh thứ hai là tổng của 8 *hàm cơ sở* $B_n$ với hệ số học được $c_{oin}$. Có thể hình dung các hàm cơ sở như những viên gạch có hình dạng cho trước; huấn luyện là chọn chiều cao của từng viên để ghép thành hàm mong muốn. Ở MLP, phi tuyến là một hàm cố định dùng chung cho mọi nút. Ở KAN, mỗi cạnh có một đường cong riêng.

Luận văn dùng KAN hai lớp. Đầu vào có $15\times 13+6=201$ phần tử, lớp ẩn có 8 nút, đầu ra có 13 nút. Bốn loại hàm cơ sở được so sánh, đều có 8 hàm trên mỗi cạnh nên có cùng số tham số:

- **B-spline** bậc 3 trên lưới đều $G=5$ ô của đoạn $[-1;\,1]$, như KAN gốc [@liu]. Hàm có tính cục bộ và có đạo hàm bậc hai liên tục.
- **RBF**: 8 hàm Gauss có tâm cách đều trên $[-1;\,1]$, độ rộng bằng khoảng cách giữa hai tâm, theo ý tưởng của FastKAN [@fastkan]. Hàm có tính cục bộ và trơn vô hạn.
- **Chebyshev**: các đa thức $T_0,\dots,T_7$ của $\tanh(u)$, theo ChebyKAN [@chebykan]. Hàm có tính toàn cục. Phép $\tanh$ là bắt buộc vì đa thức tăng rất nhanh ngoài đoạn $[-1;\,1]$.
- **B-spline trên** $\tanh(u)$: nhánh kiểm soát, dùng để tách ảnh hưởng của phép $\tanh$ khỏi ảnh hưởng của tính toàn cục.

KAN đệ quy có 15 408 tham số, so với 13 773 của MLP và 12 747 của GRU. Lớp KAN được tự cài đặt để cả bốn loại hàm cơ sở dùng chung một khung. Lớp B-spline được kiểm tra chéo với hai thư viện công khai là efficient-kan và pykan (sai khác dưới $10^{-5}$) và với SciPy (khớp tới sai số làm tròn của máy).

Từ đây, *KAN gốc* chỉ KAN B-spline với mức weight decay mặc định $10^{-4}$ và không có điều chuẩn nào khác.

## 3.3 Phân rã sai số đệ quy thành năm kênh

### 3.3.1 Ba kênh đầu: tách sai số ở từng bước

Gọi $e_h=\hat{x}_{t+h}-x_{t+h}$ là sai số đệ quy ở bước $h$ và $\delta_h=\hat{s}_h-s_h$ là độ lệch của cửa sổ đầu vào. Độ lệch này chính là các sai số cũ đang nằm trong đầu vào. Có hai lý do để dự báo ngày $t+h$ bị sai: bản thân mô hình không hoàn hảo dù đầu vào đúng, và đầu vào đã lệch. Phân rã dưới đây tách hai lý do đó, rồi tách tiếp lý do thứ hai thành phần tỷ lệ với độ lệch và phần do hàm bị cong:

$$e_h=\varepsilon_h+o_h+q_h$$

$$\varepsilon_h=F(s_h)-x_{t+h}$$

$$o_h=\frac{1}{2}\left[F(s_h+\delta_h)-F(s_h-\delta_h)\right]$$

$$q_h=\frac{1}{2}\left[F(s_h+\delta_h)+F(s_h-\delta_h)-2F(s_h)\right]$$

::: {custom-style="SoCT"}
(3.4)
:::

Cộng ba vế phải, các số hạng $F(s_h)$ và $F(s_h-\delta_h)$ triệt tiêu và còn lại $F(\hat{s}_h)-x_{t+h}$, đúng bằng $e_h$. Vì vậy (3.4) là đẳng thức chính xác với mọi $\delta_h$, không phải xấp xỉ Taylor. Ý nghĩa của ba phần như sau:

- **Kênh 1, sai số một bước** $\varepsilon_h$: mô hình sai bao nhiêu khi đầu vào là số đo thật.
- **Kênh 2, lan truyền** $o_h$: phần lẻ theo $\delta_h$. Khi $\delta_h$ nhỏ, $o_h\approx J(s_h)\,\delta_h$ với $J=\partial F/\partial s$ là Jacobian. Kênh này cho biết sai số cũ được chuyển tiếp mạnh hay yếu.
- **Kênh 3, độ cong** $q_h$: phần chẵn theo $\delta_h$. Khi $\delta_h$ nhỏ, $q_h\approx\frac{1}{2}\delta_h^{\top}\nabla^2F\,\delta_h$. Đây là dạng tổng quát của số hạng đạo hàm bậc hai trong phân tích của Ben Taieb và Atiya [@bentaieb16]. Với mô hình tuyến tính, $q_h=0$.

Ví dụ một biến với $F(s)=0{,}9s+0{,}1s^2$, $s_h=1$ và $\delta_h=0{,}5$: khi đó $F(1)=1$, $F(1{,}5)=1{,}575$ và $F(0{,}5)=0{,}475$. Phần lẻ là $o_h=(1{,}575-0{,}475)/2=0{,}55$; phần chẵn là $q_h=(1{,}575+0{,}475-2)/2=0{,}025$. Đầu vào lệch 0,5 gây ra sai số 0,575, trong đó gần như toàn bộ đi qua kênh 2.

Bình phương của một tổng có các tích chéo, nên MSE của ba kênh không cộng lại thành MSE của $e_h$. Đại lượng chính dùng để báo cáo vì vậy là *lan truyền ròng*:

$$P_h=\mathrm{MSE}(e_h)-\mathrm{MSE}(\varepsilon_h)$$

::: {custom-style="SoCT"}
(3.5)
:::

$P_h$ trả lời câu hỏi: do phải dùng dự báo cũ thay cho số đo, sai số tăng thêm bao nhiêu? Nó gồm đóng góp của kênh 2, kênh 3 và mọi tích chéo, nên không phải MSE của riêng $o_h$. Kênh 3 được báo cáo riêng bằng $\mathrm{MSE}(q_h)$ để biết nó lớn hay nhỏ so với tổng.

Có hai lưu ý. *Thứ nhất*, (3.5) là một phép trừ, không phải bằng chứng nhân quả. Độ lệch $\delta_h$ sinh ra từ các sai số một bước trước đó, nên mô hình sai nhiều hơn ở từng bước cũng có $P_h$ lớn hơn, dù cách lan truyền như nhau. *Thứ hai*, $q_h$ chỉ đo độ cong tại bước $h$, không đo ảnh hưởng của phi tuyến cộng dồn qua nhiều bước. Để xem ảnh hưởng cộng dồn, luận văn tính thêm $e^{\mathrm{lin}}_h=\varepsilon_h+J(s_h)\,\delta^{\mathrm{lin}}_h$, tức sai số sẽ có nếu mọi bước đều lan truyền tuyến tính, rồi so $\mathrm{MSE}(e_h)$ với $\mathrm{MSE}(e^{\mathrm{lin}}_h)$.

### 3.3.2 Độ nhạy của cả chuỗi dự báo

Lan truyền ròng cho biết *kết quả* của việc truyền sai số nhưng không cho biết mô hình khuếch đại mạnh tới đâu, vì nó còn phụ thuộc vào độ lớn của sai số ban đầu. Mức khuếch đại được đo riêng bằng độ nhạy của dự báo ngày $t+h$ theo cửa sổ ban đầu:

$$S_h=\left\|\frac{\partial\hat{x}_{t+h}}{\partial s_t}\,v\right\|,\qquad \|v\|=1$$

::: {custom-style="SoCT"}
(3.6)
:::

trong đó $v$ là một hướng nhiễu có độ dài 1. $S_h=0{,}2$ nghĩa là nếu cửa sổ đầu vào lệch một lượng nhỏ $\eta$ theo hướng $v$, dự báo ngày thứ $h$ lệch khoảng $0{,}2\eta$. Đạo hàm được tính chính xác bằng vi phân tự động qua toàn bộ chuỗi dự báo của chính mô hình. Giá trị báo cáo là trung vị theo các gốc dự báo, lấy trung bình trên bốn hướng ngẫu nhiên. Với mô hình một biến $x_{t+1}=ax_t$, ta có $S_h=|a|^h$: $S_h$ giảm dần nếu $|a|<1$ và tăng theo hàm mũ nếu $|a|>1$.

Mốc để so là Persistence. Mô hình này chép nguyên 13 trong 195 giá trị của cửa sổ, nên $S_h\approx\sqrt{13/195}\approx 0{,}26$ ở mọi $h$. Dưới mốc này, sai lệch ở đầu vào nhạt đi; trên mốc, sai lệch bị khuếch đại.

### 3.3.3 Kênh 4: phương sai giữa các lần huấn luyện

Huấn luyện lại cùng một mạng với số khởi tạo (seed) khác cho ra một mô hình hơi khác. Với $K$ lần huấn luyện cho các dự báo $\hat{x}^{(1)},\dots,\hat{x}^{(K)}$ và trung bình $\bar{x}$, ta có đẳng thức:

$$\frac{1}{K}\sum\limits_{k=1}^{K}\mathrm{MSE}\left(\hat{x}^{(k)}\right)=\mathrm{MSE}(\bar{x})+\mathrm{EV}$$

::: {custom-style="SoCT"}
(3.7)
:::

trong đó $\mathrm{EV}$ là phương sai của dự báo giữa các seed, lấy trung bình trên các gốc và các biến. $\mathrm{EV}$ là phần sai số sẽ mất đi nếu lấy trung bình dự báo của $K$ mô hình. Đại lượng này gần với phương sai ước lượng của Green và cộng sự [@green25], nhưng chỉ phản ánh sự ngẫu nhiên do khởi tạo và tối ưu, không phản ánh sự ngẫu nhiên do mẫu dữ liệu.

### 3.3.4 Kênh 5: rời miền dữ liệu huấn luyện

Theo Green và cộng sự [@green26], mô hình một bước không có cơ sở để đúng ở những trạng thái mà dữ liệu huấn luyện không có. Mức rời miền được đo bằng hai chỉ số, đều tính trên cửa sổ tự sinh $\hat{s}_h$:

- **Tỷ số láng giềng gần nhất.** Với mỗi cửa sổ, tính khoảng cách tới cửa sổ huấn luyện gần nhất. Chỉ số là trung vị khoảng cách của cửa sổ tự sinh chia cho trung vị của cửa sổ thật. Giá trị lớn hơn 1 nghĩa là cửa sổ tự sinh ở xa dữ liệu huấn luyện hơn cửa sổ thật.
- **Tỷ lệ ô thưa.** Đoạn $[-1;\,1]$ được chia thành 5 ô như lưới B-spline, cộng thêm hai ô ở hai phía ngoài. Một ô được coi là thưa nếu chứa dưới 2% dữ liệu huấn luyện của tọa độ đó. Chỉ số là tỷ lệ tọa độ đầu vào rơi vào ô thưa, nơi hệ số spline được ước lượng từ ít mẫu.

### 3.3.5 Phản thực tế chéo và cách đọc năm kênh

Để hỏi "phần sai thêm của KAN do sai số một bước hay do cách lan truyền", luận văn dùng một phép ghép giả định. Sai số một bước $\varepsilon_h$ của mô hình B được cho lan truyền tuyến tính qua Jacobian của mô hình A. Nếu thay Jacobian của MLP bằng Jacobian của KAN làm sai số tăng mạnh, còn thay $\varepsilon_h$ thì không, đó là dấu hiệu cho thấy lan truyền quan trọng hơn. Phép ghép dựa trên xấp xỉ tuyến tính nên chỉ được dùng làm bằng chứng phụ.

Bảng 3.1 tóm tắt năm kênh. Cần lưu ý rằng năm kênh *không* cộng thành 100%. Kênh 1 đến 3 là một cách cắt sai số; kênh 4 cắt cùng sai số đó theo hướng khác; kênh 5 không phải một phần của sai số mà là biến giúp giải thích các kênh còn lại.

::: {custom-style="Bang"}
Bảng 3.1. Năm kênh của sai số đệ quy
:::

| Kênh | Đại lượng | Câu hỏi được trả lời |
|:-----|:-----|:---------|
| 1. Sai số một bước | $\mathrm{MSE}(\varepsilon_h)$ | Mô hình sai bao nhiêu khi đầu vào là số đo thật? |
| 2. Lan truyền | $P_h$ và $S_h$ | Dùng dự báo cũ làm sai số tăng bao nhiêu? Mô hình khuếch đại mạnh tới đâu? |
| 3. Độ cong | $\mathrm{MSE}(q_h)$ | Tại từng bước, hàm bị cong có làm sai số tăng thêm đáng kể không? |
| 4. Phương sai giữa các lần huấn luyện | $\mathrm{EV}$ | Bao nhiêu sai số do mô hình không ổn định giữa các lần huấn luyện? |
| 5. Rời miền dữ liệu | Tỷ số láng giềng gần nhất, tỷ lệ ô thưa | Dự báo có đi vào vùng ít dữ liệu huấn luyện không? |

## 3.4 Phạt độ cong và các đối chứng

### 3.4.1 Hàm mất mát

KAN được huấn luyện trên sai số một bước cộng với số hạng phạt độ cong $R$:

$$\mathcal{L}=\mathrm{MSE}_{\text{1 bước}}+\lambda R,\qquad R=\sum\limits_{\ell=1}^{2}\ \underset{o,\,i,\,u}{\mathrm{mean}}\left(\varphi_{\ell,oi}''(u)\right)^2$$

::: {custom-style="SoCT"}
(3.8)
:::

Chỉ số $\ell$ chạy trên hai lớp; trung bình lấy trên mọi cạnh và trên 101 điểm $u$ cách đều trong $[-1;\,1]$; đạo hàm bậc hai được tính bằng sai phân. $R=0$ khi mọi hàm trên cạnh là đường thẳng trong đoạn này. Số hạng này không phạt độ dốc và không xét vùng ngoài $[-1;\,1]$. Hệ số $\lambda$ quyết định mức phạt.

Theo Bagrow [@bagrow], số hạng này phạt *toàn bộ* hàm $\varphi$, gồm cả nhánh SiLU, thay vì chỉ phần spline. Ý tưởng nền là P-spline [@eilers]. Hình 3.1 minh họa trên một nhóm cạnh của một mô hình: các đường cong trở thành gần như đường thẳng, nhưng dốc hơn, vì phạt chỉ hạn chế độ uốn.

![](figures/h3_1.png){width=12cm}

::: {custom-style="Hinh"}
Hình 3.1. Tám hàm trên cạnh nối độ đục của ngày gần nhất với 8 nút ẩn, trước và sau khi phạt độ cong (fold 2022H2, seed 0, $\lambda=30$). Mỗi hàm được dời để đi qua 0 tại $u=0$.
:::

Phạt độ cong ban đầu được chọn vì nghi ngờ kênh 3: nếu độ cong biến nhiễu thành thiên lệch, giảm độ cong sẽ giảm sai số tích lũy. Mục 4.4 cho thấy kênh 3 rất nhỏ, nên lý do này không đứng vững; mục 5.2 bàn về cách giải thích khác.

### 3.4.2 Các đối chứng

Để biết lợi ích đến từ riêng phạt độ cong hay từ điều chuẩn nói chung, năm cách khác được chạy trên cùng kiến trúc (Bảng 3.2), với hệ số được chọn trên tập validation theo cùng quy tắc.

::: {custom-style="Bang"}
Bảng 3.2. Phạt độ cong và các đối chứng trên KAN B-spline
:::

| Tên gọi | Cách làm | Giá trị được thử |
|:----|:---------|:----|
| KAN + phạt | Phạt độ cong theo (3.8) | $\lambda\in\{3;\,10;\,30\}$ |
| KAN + L2 | Weight decay lớn hơn mặc định; cài theo kiểu L2 cộng vào gradient, khác với AdamW [@adamw] | $\{0{,}003;\,0{,}01;\,0{,}03\}$ |
| KAN + L1.5 | Phạt chuẩn trọng số theo từng nút ra; chỉ lấy phần phạt của LipKAN [@lipkan], không lấy lớp Lipschitz | $\{0{,}001;\,0{,}003\}$ |
| KAN + dropout | Tắt ngẫu nhiên từng hàm trên cạnh khi huấn luyện, dựa trên DropKAN [@dropkan] | Xác suất $\{0{,}3;\,0{,}5\}$ |
| Ensemble 5 KAN gốc | Trung bình dự báo của 5 mô hình khác seed | Không có |
| KAN + rollout loss | Huấn luyện trên sai số của 14 bước đệ quy liên tiếp | Không có |

## 3.5 Các mô hình so sánh

Các mô hình so sánh đi từ rất đơn giản đến mạng nơ-ron, để biết độ phức tạp thêm vào có đem lại lợi ích thật không.

- **Persistence**: mọi ngày tương lai bằng ngày cuối cùng có số đo.
- **Persistence + lịch**: Persistence cộng phần thay đổi theo mùa và pha triều, ước lượng bằng hồi quy tuyến tính.
- **Lặp 15 ngày**: lặp lại 15 ngày gần nhất, gần với một chu kỳ triều.
- **VAR**: tự hồi quy vectơ, tức hồi quy tuyến tính của 13 biến theo các ngày trước, có thêm 6 đặc trưng lịch làm biến ngoại sinh, ước lượng bằng bình phương tối thiểu. Số ngày trễ được chọn trong $\{1;\,2;\,3;\,5;\,7;\,10;\,15\}$.
- **Ridge**: hồi quy tuyến tính trên đúng đầu vào của các mạng nơ-ron, có phạt L2 [@hoerl]. Hệ số phạt được chọn trong khoảng từ 0,01 đến 100.
- **MLP**: một lớp ẩn 64 nút, hàm kích hoạt SiLU. *MLP gốc* dùng weight decay mặc định $10^{-4}$. *MLP + wd* có weight decay được chọn trong $\{10^{-4};\,10^{-3};\,10^{-2};\,3\cdot 10^{-2}\}$.
- **GRU**: mạng hồi quy có cổng [@cho], 56 nút ẩn, dùng weight decay mặc định $10^{-4}$, không dò siêu tham số.

Ridge, MLP, KAN B-spline, KAN RBF và KAN + phạt có thêm bản MIMO, cho ra cả 30 ngày cùng lúc. Lớp ẩn giữ nguyên kích thước nên bản MIMO có nhiều tham số hơn (KAN 42 552, MLP 38 278). Hiệu giữa bản đệ quy và bản MIMO của cùng kiến trúc cho biết phần sai thêm do cách dự báo đệ quy.

## 3.6 Thước đo và kiểm định thống kê

### 3.6.1 RMSE chuẩn hóa

Sai số được tính trên thang đo gốc rồi chia cho độ lệch chuẩn của từng biến trên tập huấn luyện, để 13 biến khác đơn vị có thể gộp lại. Gọi $\sigma_j$ là độ lệch chuẩn đó, RMSE ở chân trời $h$ là:

$$\mathrm{RMSE}_h=\frac{1}{m}\sum\limits_{j=1}^{m}\sqrt{\frac{1}{N_j}\sum\limits_{t}\left(\frac{\hat{x}_{t+h,j}-x_{t+h,j}}{\sigma_j}\right)^2}$$

::: {custom-style="SoCT"}
(3.9)
:::

trong đó tổng theo $t$ chỉ lấy trên $N_j$ ô có số đo thật; ô thiếu đã được điền không tính vào sai số. RMSE bằng 1 nghĩa là sai số cỡ một độ lệch chuẩn. Giá trị trong bảng là trung bình trên các seed và sáu giai đoạn kiểm tra. Hai mốc được chọn trước làm kết quả chính: $h=14$ và trung bình của $h$ từ 1 đến 30 (viết tắt TB 1–30).

### 3.6.2 Chênh lệch dùng trong kiểm định

Kiểm định cần một giá trị mất mát cho mỗi gốc dự báo. Với gốc $t$, mất mát $\ell_t(h)$ là trung bình trên các biến có quan sát của bình phương sai số chuẩn hóa, rồi lấy trung bình trên các seed. Với TB 1–30, $\ell_t$ được lấy trung bình trên 30 chân trời trước khi lấy căn. Gốc thiếu hẳn số đo ở một chân trời cần dùng bị bỏ, nên còn 1 065 gốc ở $h=14$ và 1 007 gốc ở TB 1–30. Chênh lệch giữa mô hình A và B là:

$$\Delta\mathrm{RMSE}=\frac{1}{6}\sum\limits_{f=1}^{6}\left(\sqrt{\bar{\ell}^{A}_{f}}-\sqrt{\bar{\ell}^{B}_{f}}\right)$$

::: {custom-style="SoCT"}
(3.10)
:::

với $\bar{\ell}_f$ là trung bình của $\ell_t$ trong giai đoạn kiểm tra $f$. Giá trị âm nghĩa là A tốt hơn.

Công thức (3.9) lấy căn cho từng biến rồi mới trung bình; (3.10) trung bình bình phương sai số của các biến rồi mới lấy căn. Ở TB 1–30, thứ tự gộp theo chân trời và seed cũng khác. Vì vậy (3.10) cho các biến khó, các chân trời xa và các seed kém trọng số lớn hơn, và *hai con số không bằng nhau*. Ví dụ, giữa KAN + phạt và KAN + L2 ở TB 1–30, hiệu hai RMSE trong bảng là $0{,}914-0{,}939=-0{,}025$, còn $\Delta\mathrm{RMSE}$ theo (3.10) là $-0{,}061$. Hai thước đo khác nhau nên hai số khác nhau.

Vì kết luận có thể phụ thuộc cách gộp, mỗi kiểm định được lặp lại với *loss tương đối*: bình phương sai số của từng biến được chia cho MSE của Persistence trên chính biến đó, trong cùng giai đoạn kiểm tra. Khi đó, mỗi biến có trọng số gần như nhau. Đây là phép kiểm tra độ nhạy, không thay thế thước đo chính.

### 3.6.3 Kiểm định và khoảng tin cậy

**Kiểm định Diebold–Mariano** [@dm] xét chuỗi chênh lệch $d_t=\ell^A_t-\ell^B_t$ và hỏi trung bình của nó có khác 0 không. Các gốc dự báo liền nhau dùng chung nhiều ngày tương lai nên $d_t$ tự tương quan mạnh; phương sai của trung bình được ước lượng bằng công thức Newey–West [@nw] với độ trễ bằng chân trời dự báo (14 hoặc 30 ngày). Sáu giai đoạn kiểm tra được coi gần đúng là độc lập và gộp theo số gốc:

$$z=\frac{\sum\limits_{f}n_f\,\bar{d}_f}{\sqrt{\sum\limits_{f}n_f^2\,\widehat{\mathrm{Var}}(\bar{d}_f)}}$$

::: {custom-style="SoCT"}
(3.11)
:::

Hiệu chỉnh cho mẫu nhỏ của Harvey, Leybourne và Newbold [@hln] chỉ được áp cho kiểm định trên từng giai đoạn; phép gộp (3.11) dùng phân phối chuẩn và không có hiệu chỉnh này. Diebold [@diebold] lưu ý rằng kiểm định DM so sánh *dự báo*, không so sánh *mô hình*. Các kết luận vì vậy chỉ nói về dự báo trong giai đoạn 2020–2022.

**Khoảng tin cậy 95%** của $\Delta\mathrm{RMSE}$ được tính bằng bootstrap hai tầng với 2 000 lần lặp. Tầng thứ nhất lấy lại mẫu các seed, phản ánh sự ngẫu nhiên của huấn luyện. Tầng thứ hai lấy lại mẫu các khối 30 ngày liên tiếp trong từng giai đoạn, giữ được tự tương quan [@kunsch]. Giá trị $p$ tính trên chênh lệch bình phương sai số, còn khoảng tin cậy tính trên chênh lệch RMSE, nên hai kết quả có thể không trùng nhau.

**Nhiều so sánh cùng lúc.** Năm so sánh được chốt trước, mỗi so sánh ở hai mốc, tạo thành 10 phép thử. Bốn so sánh với KAN gốc, L2, L1.5 và dropout là kiểm định *một phía*, với giả thuyết phạt tốt hơn; so sánh với ensemble là hai phía. Mọi khoảng tin cậy đều hai phía. Giá trị $p$ được hiệu chỉnh theo Holm [@holm], với mức ý nghĩa 0,05. Các so sánh khác là thăm dò, chỉ kèm khoảng tin cậy.

**Tập mô hình tin cậy** (Model Confidence Set, MCS) [@mcs] trả lời câu hỏi khác: trong toàn bộ danh sách, những mô hình nào chưa thể loại khỏi vị trí tốt nhất? Thủ tục loại dần mô hình kém nhất cho đến khi không còn phân biệt được, ở mức $\alpha=0{,}10$. Nằm trong tập này không có nghĩa là tốt nhất, chỉ có nghĩa là dữ liệu chưa đủ để loại.
