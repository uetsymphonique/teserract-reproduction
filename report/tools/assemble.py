import os
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.environ.get('TESSERACT_REPORT', os.path.dirname(_HERE))
# -*- coding: utf-8 -*-
"""md2tex -> insert figures -> splice the body into the LaTeX template."""
import io, re, subprocess, sys
D = '/tmp/claude-1004/s/848306393947/scratchpad/conv/'
TEX = os.path.join(_ROOT, 'latex', 'report.tex')
subprocess.check_call([sys.executable, '-I', D + 'md2tex.py', D + 'body.tex'])
s = io.open(D + 'body.tex', encoding='utf-8').read()

ALGO = r"""\begin{algorithm}[H]
\caption{Thuật toán tinh chỉnh $\varphi$ theo đặc tả của \cite{ref1}.}
\label{alg:phi}
\small
\begin{algorithmic}[1]
\Require Tập huấn luyện $\mathit{Tr}$
\Statex \textbf{Tham số:} bước lưới $\mu$, metric mục tiêu
        $\mathbb{P} \in \{F_1, Pr, Rec\}$, ngưỡng sai số $E_{max}$
\Ensure $\varphi^{*}_{\mathbb{P}}$, tỉ lệ malware trong tập huấn luyện cho
        hiệu năng $\mathbb{P}$ tốt nhất với ràng buộc $E < E_{max}$
\State Chia $\mathit{Tr}$ thành phần huấn luyện thật $\mathit{ProperTr}$ và
       phần kiểm định $\mathit{Val}$, vẫn áp đủ C1, C2, C3, kéo theo
       $\delta = \hat{\sigma}$
\State Chia $\mathit{Val}$ thành $N$ phần không chồng nhau, mỗi phần một ô
       thời gian $\Delta$: $\mathit{Val}_{array} = [V_0, V_1, \dots, V_N]$
\State Huấn luyện bộ phân loại $\Theta$ trên $\mathit{ProperTr}$
\State $P^{*} \gets \mathrm{AUT}(\mathbb{P}, N)$ trên $\mathit{Val}_{array}$ với $\Theta$
\State $\varphi^{*}_{\mathbb{P}} \gets \hat{\sigma}$
\For{$\varphi = \mu$; $\varphi < 1{,}0$; $\varphi = \varphi + \mu$}
    \State Hạ mẫu goodware trong $\mathit{ProperTr}$ để tỉ lệ malware bằng $\varphi$
    \State Huấn luyện $\Theta_{\varphi}$ trên $\mathit{ProperTr}$ ở tỉ lệ $\varphi$
    \State $P_{\varphi} \gets \mathrm{AUT}(\mathbb{P}, N)$ trên $\mathit{Val}_{array}$ với $\Theta_{\varphi}$
    \State $E_{\varphi} \gets$ sai số trên $\mathit{Val}_{array}$ với $\Theta_{\varphi}$
    \If{$P_{\varphi} > P^{*}$ \textbf{và} $E_{\varphi} \leq E_{max}$}
        \State $P^{*} \gets P_{\varphi}$
        \State $\varphi^{*}_{\mathbb{P}} \gets \varphi$
    \EndIf
\EndFor
\State \Return $\varphi^{*}_{\mathbb{P}}$
\end{algorithmic}
\end{algorithm}"""


CAPTIONS = [
 'Ba Knowledge Area của DAMA-DMBOK và khái niệm lấy từ mỗi mảng.',
 'Ba nghĩa của từ \\emph{bias} trong ba văn cảnh khác nhau.',
 'Ba đại lượng của ràng buộc C3 và ký hiệu dùng xuyên suốt báo cáo.',
 'Ngưỡng sai số tối đa mà Algorithm 1 chấp nhận, theo từng metric mục tiêu.',
 'Tập dữ liệu Android của bản hội nghị và của bản mở rộng.',
 'Hiệu năng sau khi rút không gian đặc trưng xuống 10.000 chiều.',
 'Thiên lệch thời gian ở Drebin: bốn cách bố trí thời gian nhân bốn tổ hợp tỉ lệ lớp.',
 'Thiên lệch thời gian ở DeepDrebin, trên cùng mười sáu ô.',
 'AUT(F1, 48m) khi cả ba ràng buộc cùng được tôn trọng.',
 'AUT(F1) ở cửa sổ quan sát ba tháng, theo từng tháng kết thúc.',
 'AUT(F1) ở bốn độ dài cửa sổ quan sát còn lại.',
 'AUT sau khi Algorithm 1 tinh chỉnh tỉ lệ malware của tập huấn luyện.',
 'Điểm dừng $\\varphi^*$ của lưới dò trong Algorithm 1.',
 'Algorithm 1 trên ba bố trí huấn luyện và kiểm thử khác.',
 'Số mẫu EMBER mà bản tái lập chọn được, đặt cạnh số của bài báo.',
 'AUT(F1, 21m) trên EMBER theo bốn cấu hình thực nghiệm.',
 'Case study Windows PE, bản tái lập đặt cạnh bài báo.',
 'Mức khớp của từng nhóm số liệu thuộc ba chiến lược trì hoãn.',
 'Hiệu năng ba chiến lược trì hoãn ở cấu hình $\\varphi=\\hat{\\sigma}$.',
 'Hiệu năng ba chiến lược trì hoãn ở cấu hình $\\varphi=\\varphi^*_{F_1}$.',
 'Chi phí gán nhãn $L_c$ của từng chiến lược trì hoãn.',
 'Phép từ chối phân loại tại cùng mức chi phí cách ly $Q_c$.',
 'Biên độ dao động của AUT(F1, 48m) theo từng nguồn nhiễu số học.',
 'AUT(F1, 48m) theo lựa chọn trục thời gian.',
]

def wrap_tables(s):
    """center+tabular -> a numbered table float, so it reaches the LoT."""
    out, k = [], 0
    for part in s.split('\\begin{center}\n\\small\n'):
        if not out:
            out.append(part); continue
        body, rest = part.split('\n\\end{center}', 1)
        assert k < len(CAPTIONS), 'thieu caption cho bang %d' % (k + 1)
        out.append('\\begin{table}[H]\n\\centering\n\\caption{%s}\n\\label{tab:%d}\n'
                   '\\small\n%s\n\\end{table}%s' % (CAPTIONS[k], k + 1, body, rest))
        k += 1
    assert k == len(CAPTIONS), 'co %d bang, %d caption' % (k, len(CAPTIONS))
    return ''.join(out)

TZ_WHEEL = r"""\begin{figure}[H]
  \centering
  \begin{tikzpicture}[
      ka/.style={draw, rounded corners=2pt, text width=2.5cm, align=center,
                 font=\scriptsize, inner sep=3pt, minimum height=10mm, fill=white},
      used/.style={ka, fill=black!12, line width=0.8pt},
      core/.style={draw, circle, align=center, font=\scriptsize,
                   minimum size=24mm, fill=black!12, line width=0.8pt}]
    \node[core] (dg) at (0,0) {\textbf{Data}\\\textbf{Governance}\\Ch03};
    \foreach \i/\sty/\txt in {%
        0/ka/{Data Architecture\\Ch04},
        1/ka/{Data Modeling\\and Design\\Ch05},
        2/ka/{Data Storage\\and Operations\\Ch06},
        3/ka/{Data Security\\Ch07},
        4/ka/{Data Integration and\\Interoperability\\Ch08},
        5/ka/{Document and\\Content Management\\Ch09},
        6/ka/{Reference and\\Master Data\\Ch10},
        7/ka/{Data Warehousing\\and BI\\Ch11},
        8/used/{Metadata\\Management\\Ch12},
        9/used/{Data Quality\\Ch13}}
      {\node[\sty] (n\i) at ({90-36*\i}:5.2) {\txt};
       \draw[gray!60] (dg) -- (n\i);}
  \end{tikzpicture}
  \caption[DAMA Wheel: mười một Knowledge Area quanh Data Governance.]{DAMA
  Wheel, vẽ lại theo \cite[Ch01 §3.3]{ref4}. Data Governance nằm ở tâm vì nó
  là điều kiện để mười mảng còn lại nhất quán với nhau. Nền xám đánh dấu ba
  Knowledge Area mà báo cáo tập trung vào.}
  \label{fig:dama-wheel}
\end{figure}"""

TZ_BIAS = r"""\begin{figure}[H]
  \centering
  \begin{tikzpicture}[
      stagebox/.style={draw, rounded corners=2pt, text width=3.0cm, align=center,
                   font=\scriptsize, inner sep=3pt, minimum height=11mm},
      moment/.style={align=center, font=\scriptsize\itshape, text width=3.3cm,
                 inner sep=2pt}]
    \foreach \i/\txt in {%
        0/{Thu thập dữ liệu},
        1/{Gán nhãn, lọc và chọn mẫu},
        2/{Chia tập huấn luyện và tập kiểm thử},
        3/{Đánh giá và báo cáo kết quả}}
      {\node[stagebox] (s\i) at (\i*4.0, 0) {\txt};}
    \foreach \i/\txt in {%
        0/{khi dữ liệu được thu thập hoặc tạo ra},
        1/{khi dữ liệu được chọn để đưa vào phân tích},
        2/{qua phương pháp phân tích},
        3/{qua cách trình bày kết quả}}
      {\node[moment] (p\i) at (\i*4.0, 2.2) {\txt};
       \draw[dashed, gray] (p\i) -- (s\i);}
    \foreach \a/\b in {0/1, 1/2, 2/3} {\draw[->, thick] (s\a) -- (s\b);}
  \end{tikzpicture}
  \caption[Bốn thời điểm thiên lệch phát sinh trong vòng đời một thực
  nghiệm.]{Bốn thời điểm mà \cite[Ch02 §3.4.4]{ref4} nêu là nơi thiên lệch
  phát sinh, đặt lên các bước của một thực nghiệm phân loại malware. Chia tập
  huấn luyện và tập kiểm thử là bước mà ba ràng buộc ở
  phần~\ref{sec:the-three-experimental-design-constraints} can thiệp vào.}
  \label{fig:bias-lifecycle}
\end{figure}"""

def F(rows, cap, lab, short=None):
    """rows: list of rows, each a list of (file, width in textwidths).

    Images inside a row are separated by \\hfill, rows by a line break, so a
    row never runs past the 16.5 cm text block the way a tie (~) would.
    """
    body = ' \\\\[2mm]\n'.join(
        ' \\hfill '.join('\\includegraphics[width=%.2f\\textwidth]{%s}' % (w, f)
                        for f, w in row) for row in rows)
    cap = ('[%s]{%s}' % (short, cap)) if short else ('{%s}' % cap)
    return ('\\begin{figure}[H]\n  \\centering\n  %s\n  \\caption%s\n'
            '  \\label{fig:%s}\n\\end{figure}' % (body, cap, lab))


# 1. replace the markdown placeholders
for key, rep in [
  ('thiên lệch không gian', F([[('fig3-drebin.pdf', 0.42), ('fig3-deepdrebin.pdf', 0.42)],
      [('fig5-drebin.pdf', 0.47), ('fig5-deepdrebin.pdf', 0.47)]],
     'Thiên lệch không gian do bản tái lập dựng lại. Hai hình con trên đổi tỉ '
     'lệ malware ở tập kiểm thử, hai hình con dưới đổi tỉ lệ ở tập huấn '
     'luyện; cột trái là Drebin, cột phải là DeepDrebin.', 'spatial')),
  ('đường suy giảm F1, Precision', ''),
  ('đường suy giảm trên EMBER', F([[('fig08-ember.pdf', 0.98)], [('fig09-ember.pdf', 0.42)]],
     'Case study Windows PE trên tập EMBER của bản tái lập: hình con trên là '
     'bốn cách bố trí thực nghiệm, hình con dưới là lưới dò của Algorithm 1.',
     'ember')),
  ('ba chiến lược trì hoãn', F([[('fig10-drebin.pdf', 0.55)], [('fig11-drebin.pdf', 0.98)],
      [('fig12-drebin.pdf', 0.62)]],
     'Ba chiến lược trì hoãn suy giảm, đo trên Drebin: huấn luyện lại tăng '
     'dần, active learning theo bốn mức ngân sách nhãn, và từ chối phân loại.',
     'delay'))]:
    m = [l for l in s.split('\n') if l.startswith('%%FIGURE%%') and key in l]
    assert len(m) == 1, (key, len(m))
    s = s.replace(m[0] + '\n\n' if (m[0] + '\n\n') in s else m[0], rep)
assert '%%FIGURE%%' not in s

def after(anchor, block, s):
    i = s.index(anchor); j = s.index('\n\n', i)
    return s[:j] + '\n\n' + block + s[j:]

# 2. figures the markdown had no placeholder for
s = after('DAMA Wheel', TZ_WHEEL, s)
s = after('\\textbf{Bias.}', TZ_BIAS, s)
s = after('\\subsection{Dataset and Feature Selection}',
   F([[('fig1-distribution.pdf', 0.85)]], 'Phân bố tập Android theo tháng do bản tái lập '
     'dựng lại: 259.230 mẫu trong 60 tháng, tỉ lệ malware trung bình 10,02 '
     'phần trăm.', 'dataset'), s)
s = after('\\textbf{Hai cách đọc một chuỗi điểm đo.}',
   F([[('fig13-cumulative.pdf', 0.95)]], 'Cùng một chuỗi điểm đo, đọc theo point '
     'estimate và theo cách tích luỹ. Đường tích luỹ làm mượt xu hướng và nâng '
     'AUT lên khoảng 0,10.', 'cml'), s)
s = after('\\subsection{E4 — Tuning the Training Ratio}',
   F([[('fig7-drebin.pdf', 0.98)], [('fig7-deepdrebin.pdf', 0.98)]], 'Algorithm 1 trên ba bố trí '
     'huấn luyện và kiểm thử khác nhau, trước và sau khi tinh chỉnh; hình '
     'con trên là Drebin, hình con dưới là DeepDrebin.', 'alg1'), s)
s = after('\\subsection{E8 — Extension: The Choice of Time Axis}',
   F([[('fig14-timestamp-axis-drebin.pdf', 0.85)]], 'Hai trục thời gian cùng thoả C1 '
     'nhưng cho hai đường suy giảm khác nhau, cùng cấu hình đối chứng tách '
     'phần do cỡ và tỉ lệ lớp của tập huấn luyện.', 'axis'), s)
s = after('\\subsection{E3 — Performance Under Time Decay}',
   F([[('paper/cv-decay/cv-vs-decay.pdf', 0.90)]], 'Suy giảm hiệu năng theo thời gian '
     'của Drebin và DeepDrebin khi cả ba ràng buộc được tôn trọng. Hình lấy từ '
     '\\cite{ref1}; bản tái lập không vẽ lại hình này mà đối chiếu bằng các '
     'giá trị AUT trong hai bảng dưới đây.', 'decay',
     short='Suy giảm hiệu năng theo thời gian, hình của bài báo'), s)
s = after('\\textbf{Pha khởi tạo}', ALGO, s)
i = s.index('Hai bảng con còn lại, ứng với toàn bộ không gian')
j = s.rindex('\n\n', 0, i)
s = s[:j] + '\n\n' + F([[('paper/feature_selection/fea-reduce-vs-full.pdf', 0.98)]],
   'Hiệu năng trước và sau khi rút không gian đặc trưng xuống 10.000 chiều, '
   'theo \\cite{ref1}. Chú thích gốc của hình không in giá trị nào.',
   'featsel', short='Hiệu năng trước và sau khi rút đặc trưng, hình của bài báo') + s[j:]
# 3. literal unicode dashes -> LaTeX's own, outside math
import re as _re
def _dash(txt):
    parts = _re.split(r'(\$[^$]*\$)', txt)
    return ''.join(q if q.startswith('$') else q.replace('\u2014', '--').replace('\u2013', '--')
                   for q in parts)
s = _dash(s)
s = wrap_tables(s)
io.open(D + 'body.tex', 'w', encoding='utf-8').write(s)

# 3. splice into the template, between the first chapter and the bibliography
t = io.open(TEX, encoding='utf-8').read()
# the body starts at the Introduction heading, numbered or not
m = re.search(r'\\chap(?:ter\*?)?\{Introduction\}', t)
if m is None:
    raise SystemExit('khong tim thay moc Introduction trong report.tex')
a = m.start()
b = t.index('\\newpage\n\\bibliographystyle{ieeetr}')
io.open(TEX, 'w', encoding='utf-8').write(t[:a] + s + '\n\n' + t[b:])
print('hinh %d | bang %d' % (s.count('\\begin{figure}'), s.count('\\begin{tabular}')))
