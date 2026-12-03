"""DEMO trình chiếu — Wilcoxon Signed-Rank & McNemar (Nhóm 2, IT5208).

Mỗi mục ứng với một slide, chạy trực tiếp code tự cài đặt (core.py, wilcoxon.py, mcnemar.py)
và in ra đúng các con số trên slide.

Cách chạy (mở cmd / PowerShell trong thư mục final-project):
    python demo.py            menu chọn mục
    python demo.py k          chạy cả kịch bản theo thứ tự slide (dừng chờ Enter giữa các bước)
    python demo.py 2          chạy thẳng mục 2 (W1)
    python demo.py k --nhanh  không dừng chờ Enter (để chạy thử)
    python demo.py --khongmau tắt màu nếu terminal hiện ký tự lạ
"""
import math
import os
import subprocess
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from core import fmt, pfmt, norm_ppf, binom_pmf                       # noqa: E402
from wilcoxon import wilcoxon_signed_rank, exact_distribution, exact_critical_region  # noqa: E402
from mcnemar import mcnemar, table_from_pairs                         # noqa: E402

FAST = "--nhanh" in sys.argv
COLOR = "--khongmau" not in sys.argv and sys.stdout.isatty()
if COLOR and os.name == "nt":
    os.system("")          # bật mã màu ANSI trên cmd của Windows 10/11


def _c(code):
    return (lambda s: f"\033[{code}m{s}\033[0m") if COLOR else (lambda s: str(s))


BOLD, DIM, ORANGE, BLUE, GREEN, RED, YELLOW = (_c("1"), _c("2"), _c("38;5;166"), _c("38;5;33"),
                                               _c("32"), _c("31"), _c("33"))
W = 84


def title(slide, text, color=ORANGE):
    print("\n" + color("═" * W))
    print(color(BOLD(f" [{slide}]  {text}")))
    print(color("═" * W))


def step(text):
    print("\n" + BOLD("▸ " + text))


def pause(msg="Enter để tiếp tục"):
    if FAST:
        return
    try:
        input(DIM(f"\n   ⏎ {msg} ..."))
    except EOFError:
        pass


def verdict(reject, yes, no):
    if reject:
        print("   " + GREEN(BOLD("✔ k ∈ W_α → BÁC BỎ H0. ")) + yes)
    else:
        print("   " + YELLOW(BOLD("✘ k ∉ W_α → CHẤP NHẬN H0. ")) + no)


def bars(dist, region_test, mark=None, height=6, label=""):
    """Vẽ phân phối rời rạc bằng ký tự khối; miền bác bỏ tô màu cam, giá trị quan sát đánh dấu ▲."""
    keys = sorted(dist)
    pmax = max(dist.values())
    blocks = " ▁▂▃▄▅▆▇█"
    levels = [dist[k] / pmax * height * 8 for k in keys]
    for row in range(height):
        line = ""
        for k, lv in zip(keys, levels):
            fill = int(round(max(0, min(8, lv - (height - 1 - row) * 8))))
            ch = blocks[fill]
            line += ORANGE(ch) if region_test(k) else BLUE(ch)
        print("     " + line)
    nk = len(keys)
    print("     " + DIM("─" * nk))
    if mark is not None:
        print("     " + " " * keys.index(mark) + RED(BOLD("▲ " + label)))
    left, right = fmt(keys[0], 1), fmt(keys[-1], 1)
    print("     " + DIM(left + " " * max(1, nk - len(left) - len(right)) + right))
    print("     " + BLUE("█") + DIM(" vùng chấp nhận   ") + ORANGE("█") + DIM(" miền bác bỏ W_α"))


# ---------------------------------------------------------------------------
# 1. Kiểm tra tự động
# ---------------------------------------------------------------------------
def demo_tests():
    title("Slide 18", "Kiểm tra tự động: 11 phép so với kết quả giải tay")
    t0 = time.time()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    out = subprocess.run([sys.executable, os.path.join(HERE, "test_basic.py")], cwd=HERE, env=env,
                         capture_output=True, text=True, encoding="utf-8")
    for line in out.stdout.strip().splitlines():
        if line.startswith("OK"):
            print("   " + GREEN("✔") + line[2:])
        elif line.startswith("SAI"):
            print("   " + RED("✘ " + line))
        elif line.strip():
            print("   " + BOLD(line))
    if out.returncode != 0:
        print(RED(out.stderr))
    print(DIM(f"   ({fmt(time.time() - t0, 2)} giây; không dùng scipy / statsmodels)"))


# ---------------------------------------------------------------------------
# 2. W1 — giải từng bước
# ---------------------------------------------------------------------------
W1_X = [125, 140, 98, 210, 160, 175, 132, 188, 149, 201]
W1_Y = [118, 131, 101, 190, 148, 170, 121, 175, 150, 182]


def demo_w1():
    title("Slide 9", "W1 · Code tối ưu có chạy nhanh hơn code cũ?  (n = 10, α = 0,05)")
    r = wilcoxon_signed_rank(W1_X, W1_Y, alternative="greater", alpha=0.05, method="exact")
    step("Bước 1–3: tính d = x − y, bỏ d = 0, xếp hạng |d|")
    cell = lambda v, neg=False: (RED if neg else str)(f"{v:>6}")
    print("   " + "Bộ input       " + "".join(f"{i:>6}" for i in range(1, 11)))
    print("   " + "Code cũ X (ms) " + "".join(f"{v:>6}" for v in W1_X))
    print("   " + "Code mới Y (ms)" + "".join(f"{v:>6}" for v in W1_Y))
    print("   " + "d = x − y      " + "".join(cell(fmt(d, 1), d < 0) for d in r.d))
    print("   " + "Hạng |d|       " + "".join(cell(fmt(k, 1), d < 0) for k, d in zip(r.ranks, r.d)))
    print(DIM("   (màu đỏ: 2 bộ input code mới chậm hơn)"))
    pause()

    n = r.n
    step("Bước 4: cộng hạng dương")
    print(f"   W+ = n(n+1)/2 − W− = 55 − ({' + '.join(fmt(k, 1) for k, d in zip(r.ranks, r.d) if d < 0)})"
          f" = {BOLD(fmt(r.w_plus, 1))}       E[W+] = n(n+1)/4 = {fmt(r.mean, 2)}")
    pause()

    step("Bước 5: W+ = 52 có “lạ” không nếu H0 đúng?")
    dist = exact_distribution(r.ranks)
    lo, hi = exact_critical_region(dist, "greater", 0.05)
    total = 2 ** n
    count = round(r.p_value * total)
    print(f"   Dưới H0 mỗi hạng mang dấu + hay − với xác suất 1/2 → 2^{n} = {total} khả năng như nhau.")
    print("   Đếm bằng quy hoạch động (0/1 knapsack), được phân phối chính xác của W+:\n")
    bars(dist, lambda w: w >= hi, mark=r.w_plus, label=f"W+ = {fmt(r.w_plus, 1)}")
    print(f"\n   Miền bác bỏ (mức thực tế ≤ α): W_α = {{W+ ≥ {fmt(hi, 1)}}}")
    print(f"   Chỉ {BOLD(f'{count}/{total}')} khả năng cho W+ ≥ 52  →  p-value = {count}/{total} = {fmt(r.p_value, 4)}")
    verdict(r.reject, "Phiên bản tối ưu chạy nhanh hơn có ý nghĩa thống kê.", "")


# ---------------------------------------------------------------------------
# 3. W2 & W3
# ---------------------------------------------------------------------------
def demo_w2_w3():
    import examples
    title("Slide 10", "W2 · Hạng trùng, n lớn → xấp xỉ chuẩn")
    before = [5.0, 6.5, 3.5, 8.0, 7.0, 5.5, 5.5, 6.5, 5.5, 5.5, 7.0, 6.5, 6.0, 6.0, 6.0,
              5.0, 5.5, 6.5, 6.0, 4.0, 5.5, 7.0, 5.5, 6.0, 7.0, 8.5, 5.0, 8.0, 4.5, 6.0]
    after = [4.5, 8.0, 4.5, 9.5, 6.5, 6.5, 5.5, 6.5, 6.5, 6.5, 7.5, 6.5, 5.5, 7.5, 7.0,
             6.0, 7.5, 6.0, 8.5, 7.0, 7.0, 8.0, 5.5, 7.0, 7.0, 9.0, 5.0, 8.5, 6.0, 6.0]
    r = wilcoxon_signed_rank(after, before, alternative="greater", alpha=0.05, method="normal")
    print(f"   30 SV → bỏ {r.n_original - r.n} cặp d = 0 → n = {r.n};  nhóm hạng trùng t = {tuple(r.tie_sizes)};"
          f"  W+ = {fmt(r.w_plus, 1)}")
    print(f"   E[W+] = {fmt(r.mean, 2)};   V[W+] = 23·24·47/24 − Σ(t³ − t)/48 = 1081 − 960/48 = {fmt(r.var, 2)}")
    print(f"   k = (260 − 138)/√1061 = {BOLD(fmt(r.k, 3))}  >  u₀,₉₅ = {fmt(norm_ppf(0.95), 3)}   (p {pfmt(r.p_value)})")
    verdict(r.reject, "Buổi ôn tập giúp điểm tăng rõ rệt.", "")
    pause()

    title("Slide 10", "W3 · Một giá trị ngoại lai: Wilcoxon vẫn phát hiện, t-test thì bỏ sót")
    times = [213, 207, 225, 218, 231, 204, 222, 216, 209, 236, 228, 211, 40, 198, 219]
    print("   15 lần đo (ms): " + " ".join(RED(BOLD(str(t))) if t == 40 else str(t) for t in times))
    print(f"   {sum(t > 200 for t in times)}/15 lần > 200 ms, nhưng 1 lần trúng cache chỉ 40 ms.   H1: Md > 200 ms")

    def both(data):
        rw = wilcoxon_signed_rank(data, m0=200, alternative="greater", alpha=0.05, method="exact")
        n = len(data)
        xbar = sum(data) / n
        s = math.sqrt(sum((x - xbar) ** 2 for x in data) / (n - 1))
        kt = (xbar - 200) / s * math.sqrt(n)
        return rw, xbar, s, kt

    rw, xbar, s, kt = both(times)
    tcrit = examples.T_TABLE[14][0.95]
    print()
    print(f"   {BOLD('Wilcoxon (chính xác)')}:  k = W+ = {fmt(rw.w_plus, 1)} ≥ 90  (p = {fmt(rw.p_value, 4)})  → "
          + (GREEN("bác bỏ H0") if rw.reject else YELLOW("chấp nhận H0")))
    print(f"   {BOLD('t-test [tr. 29]')}     :  x̄ = {fmt(xbar, 2)}, s = {fmt(s, 2)}, k = {fmt(kt, 3)} < t = {fmt(tcrit, 3)}  → "
          + (GREEN("bác bỏ H0") if kt > tcrit else YELLOW("chấp nhận H0 (bỏ sót!)")))
    print(DIM("   Ngoại lai 40 ms kéo x̄ xuống và làm s phình to; trong Wilcoxon nó chỉ là hạng 15 mang dấu −."))
    pause("Enter để thử: nếu lần đo 40 ms bị bỏ đi thì sao?")
    rw2, xbar2, s2, kt2 = both([t for t in times if t != 40])
    print(f"   Bỏ giá trị 40 ms (n = 14):  t-test k = {fmt(kt2, 2)}  → "
          + (GREEN("bác bỏ H0") if kt2 > examples.T_TABLE[13][0.95] else YELLOW("chấp nhận H0"))
          + f";   Wilcoxon p = {fmt(rw2.p_value, 4)}  → " + (GREEN("bác bỏ H0") if rw2.reject else YELLOW("chấp nhận H0")))
    print(DIM("   → t-test chỉ đúng khi không có ngoại lai; Wilcoxon cho cùng kết luận trong cả hai trường hợp."))


# ---------------------------------------------------------------------------
# 4. M1 — hai mô hình ML trên cùng tập test
# ---------------------------------------------------------------------------
def table2x2(a, b, c, d, row, col, yes="đúng", no="sai"):
    h1, h2 = f"{col} {yes} (1)", f"{col} {no} (0)"
    print(f"   {'':24}{h1:>20}{h2:>20}")
    print(f"   {row + ' ' + yes + ' (1)':24}{('a = ' + str(a)):>20}{BOLD(ORANGE(('b = ' + str(b)).rjust(20)))}")
    print(f"   {row + ' ' + no + ' (0)':24}{BOLD(ORANGE(('c = ' + str(c)).rjust(20)))}{('d = ' + str(d)):>20}")


def neg(text):
    return text.replace("-", "−")


def demo_m1():
    import examples
    title("Slide 14", "M1 · Logistic Regression và k-NN trên cùng 150 mẫu test", BLUE)
    step("Huấn luyện hai mô hình (tự cài bằng numpy, seed = 2026)")
    t0 = time.time()
    lr, knn = examples.train_m1(2026)
    print(f"   Logistic Regression (gradient descent) và k-NN (k = 7) — xong trong {fmt(time.time() - t0, 2)} giây")
    print(f"   Độ chính xác: LR = {fmt(lr.mean() * 100, 1, True)}% ({lr.sum()}/150)   "
          f"k-NN = {fmt(knn.mean() * 100, 1, True)}% ({knn.sum()}/150)")
    pause()

    step("Dữ liệu ghép cặp: cùng một mẫu test, hai kết quả đúng/sai (40 mẫu đầu)")
    sym = lambda v: GREEN("●") if v else RED("○")
    print("   LR   " + "".join(sym(v) for v in lr[:40]))
    print("   k-NN " + "".join(sym(v) for v in knn[:40]))
    marks = "".join(ORANGE("b") if u and not v else ORANGE("c") if v and not u else " " for u, v in zip(lr[:40], knn[:40]))
    print("        " + marks + DIM("   ← chỉ các cặp lệch mang thông tin"))
    print(DIM("   ● đúng   ○ sai"))
    pause()

    a, b, c, d = table_from_pairs(lr, knn)
    step("Bảng 2×2 và thống kê McNemar (b + c = %d ≥ 25 → xấp xỉ chuẩn, hiệu chỉnh liên tục)" % (b + c))
    table2x2(a, b, c, d, "Logistic Reg.", "k-NN")
    r = mcnemar(a, b, c, d, alternative="two-sided", alpha=0.05, method="z", correction=True)
    print(f"\n   H0: p1 = p2;  H1: p1 ≠ p2")
    print(f"   k = −(|{b} − {c}| − 1)/√{b + c} = {BOLD(neg(fmt(r.k, 3)))}     W_α = (−∞; −1,96) ∪ (1,96; +∞)   (p {pfmt(r.p_value)})")
    verdict(r.reject, f"Hai mô hình khác nhau rõ rệt, k-NN tốt hơn (c = {c} ≫ b = {b}).", "")


# ---------------------------------------------------------------------------
# 5. M2 & M3
# ---------------------------------------------------------------------------
def demo_m2_m3():
    title("Slide 15", "M2 · Thuốc giảm đau, cùng 400 bệnh nhân: McNemar và công thức dùng nhầm", BLUE)
    a, b, c, d = 40, 23, 7, 330
    table2x2(a, b, c, d, "Trước:", "Sau:", "đau", "không đau")
    r = mcnemar(a, b, c, d, alternative="greater", alpha=0.025, method="z", correction=True)
    n = a + b + c + d
    f1, f2 = (a + b) / n, (a + c) / n
    fb = (f1 + f2) / 2
    k2 = (f1 - f2) / math.sqrt(fb * (1 - fb) * (2 / n))
    print(f"\n   H1: p1 > p2,  α = 0,025  →  W_α = (u₀,₉₇₅; +∞) = (1,96; +∞)")
    print(f"   {BOLD('McNemar (đúng)')}            : k = (|23 − 7| − 1)/√30 = {BOLD(fmt(r.k, 3))}  (p = {fmt(r.p_value, 4)}) → "
          + GREEN("bác bỏ H0"))
    print(f"   {BOLD('Hai tỷ lệ độc lập (nhầm)')}  : k = {fmt(k2, 3)} < 1,96 → " + YELLOW("chấp nhận H0, bỏ sót tác dụng thuốc!"))
    pause()

    title("Slide 16", "M3 · Mẫu nhỏ b + c = 8: bản chính xác và xấp xỉ chuẩn cho kết luận ngược nhau", BLUE)
    a, b, c, d = 9, 1, 7, 3
    m = b + c
    table2x2(a, b, c, d, "Trước:", "Sau:", "đạt", "trượt")
    re_ = mcnemar(a, b, c, d, alternative="two-sided", alpha=0.05, method="exact")
    rz = mcnemar(a, b, c, d, alternative="two-sided", alpha=0.05, method="z", correction=False)
    print(f"\n   Dưới H0: b ~ B({m}; 0,5).  Xác suất từng giá trị của b (công thức Bernoulli):")
    zreg = [k for k in range(m + 1) if abs((k - (m - k)) / math.sqrt(m)) > 1.96]
    for k in range(m + 1):
        p = binom_pmf(k, m)
        bar = "█" * max(1, round(p * 256 / 2))
        tag = []
        if k in (0, m):
            tag.append(ORANGE("W_α chính xác"))
        if k in zreg:
            tag.append(RED("W_α của Z"))
        obs = BOLD(RED("  ◀ quan sát b = 1")) if k == b else ""
        print(f"     b = {k}  {math.comb(m, k):>2}/256  {BLUE(bar)}{' ' * (37 - len(bar))}{' · '.join(tag)}{obs}")
    p_z = sum(binom_pmf(k, m) for k in zreg)
    print()
    print(f"   {BOLD('Nhị thức chính xác')}: p = 2·(C₈⁰ + C₈¹)/256 = 18/256 = {fmt(re_.p_value, 4)} > 0,05 → "
          + YELLOW("chấp nhận H0") + "  (đúng)")
    print(f"   {BOLD('Z không hiệu chỉnh')}: k = (1 − 7)/√8 = {neg(fmt(rz.k, 3))} < −1,96 → " + RED("bác bỏ H0 (sai!)"))
    print(f"   Miền |k| > 1,96 ứng với b ∈ {{{', '.join(map(str, zreg))}}}, xác suất thật = "
          f"{BOLD(fmt(p_z, 4))} > α = 0,05 → Z phóng đại sai lầm loại I.")


# ---------------------------------------------------------------------------
# 6. Mô phỏng Monte Carlo
# ---------------------------------------------------------------------------
def demo_simulation():
    import simulate as S
    title("Slide 19–20", "Kiểm chứng bằng mô phỏng Monte Carlo (seed = 2026)", GREEN)
    print(f"   4 × 4.000 lần lặp khi H0 đúng + 12 × 2.000 lần lặp đo lực kiểm định = "
          f"{S.TOTAL_STEPS:,} lần chạy kiểm định".replace(",", "."))
    t0 = time.time()
    r = S.run_all(S.Progress(S.TOTAL_STEPS))
    print(DIM(f"   xong trong {fmt(time.time() - t0, 1)} giây"))

    step("Slide 19 · Sai lầm loại I (tỷ lệ bác bỏ nhầm khi H0 đúng, α = 0,05)")
    rows = [("Wilcoxon chính xác", "n = 10", r["w_exact"]),
            ("Wilcoxon xấp xỉ chuẩn", "n = 30", r["w_normal"]),
            ("McNemar nhị thức chính xác", "n = 40, E[b+c] = 12", r["m_exact"]),
            ("McNemar Z không hiệu chỉnh", "n = 40, E[b+c] = 12", r["m_zraw"])]
    for name, cfg, v in rows:
        ok = GREEN("✔ ≤ 0,05") if v <= 0.05 else RED("✘ > 0,05")
        print(f"   {name:<28}{cfg:<22}{BOLD(fmt(v, 4, True)):>8}  ({round(v * 4000)}/4000)  {ok}")
    pause()

    step("Slide 20 · Lực kiểm định 1 − β  (n = 20, H1: Md > 0, 2.000 mẫu mỗi điểm)")
    print(f"   {'Độ dịch Δ':<11}{'Chuẩn: Wilc.':>14}{'Chuẩn: t-test':>15}{'t(2): Wilc.':>14}{'t(2): t-test':>14}")
    for i, s in enumerate(S.SHIFTS):
        (wn, tn), (wt, tt) = r["power"]["chuẩn"][i], r["power"]["t(2)"][i]
        hl = (lambda x: ORANGE(BOLD(x))) if s == 0.8 else str
        print(f"   {fmt(float(s), 1, True):<11}{fmt(wn, 3, True):>14}{fmt(tn, 3, True):>15}"
              f"{hl(fmt(wt, 3, True).rjust(14))}{hl(fmt(tt, 3, True).rjust(14))}")
    wt, tt = r["power"]["t(2)"][S.SHIFTS.index(0.8)]
    print(f"\n   Dữ liệu chuẩn: hai đường gần trùng nhau.  Có ngoại lai t(2), Δ = 0,8: Wilcoxon "
          f"{fmt(wt, 3, True)} so với t-test {fmt(tt, 3, True)} (+{fmt((wt - tt) * 100, 1)}%).")
    path = S.plot_power(r, os.path.join(HERE, "power.png"))
    if path:
        print(f"   Đã vẽ lại đồ thị Slide 20: {path}")
        if os.name == "nt" and not FAST:
            try:
                os.startfile(path)
            except OSError:
                pass


# ---------------------------------------------------------------------------
# 7. Tự nhập số liệu (cho thầy cô / các bạn đưa số liệu bất kỳ)
# ---------------------------------------------------------------------------
def _ask(prompt, default=None):
    try:
        s = input(f"   {prompt}" + (DIM(f" [{default}]") if default is not None else "") + ": ").strip()
    except EOFError:
        s = ""
    return s if s else (default if default is not None else "")


def _numbers(s):
    toks = s.replace(";", " ").split()
    if len(toks) == 1 and toks[0].count(",") > 1:       # gõ kiểu 1,2,3 không có dấu cách
        toks = toks[0].split(",")
    return [float(t.replace(",", ".")) for t in toks]


def _alt(prompt_map):
    ch = _ask("H1: [1] hai phía ≠   [2] phía phải >   [3] phía trái <", "1")
    return {"1": "two-sided", "2": "greater", "3": "less"}.get(ch, "two-sided")


def demo_custom():
    title("Tự nhập", "Chạy kiểm định với số liệu bất kỳ", YELLOW)
    print(DIM("   Số cách nhau bằng dấu cách; số thập phân dùng dấu phẩy hoặc dấu chấm (6,5 hay 6.5)."))
    while True:
        kind = _ask("Chọn [1] Wilcoxon (số đo)   [2] McNemar (có/không)   [0] quay lại", "1")
        try:
            if kind == "0":
                return
            alpha = None
            if kind == "1":
                x = _numbers(_ask("Dãy X (lần 1, hoặc mẫu cần so với m0)"))
                ys = _ask("Dãy Y (lần 2) — Enter nếu so một mẫu với m0", "")
                if ys:
                    y, m0 = _numbers(ys), 0.0
                else:
                    y, m0 = None, float(_ask("m0", "0").replace(",", "."))
                alt = _alt(None)
                alpha = float(_ask("α", "0,05").replace(",", "."))
                r = wilcoxon_signed_rank(x, y, m0=m0, alternative=alt, alpha=alpha, method="auto")
                print()
                print("   " + r.report().replace("\n", "\n   "))
                if r.method == "exact" and r.n <= 40:
                    dist = exact_distribution(r.ranks)
                    lo, hi = exact_critical_region(dist, alt, alpha)
                    print()
                    bars(dist, lambda w: (lo is not None and w <= lo) or (hi is not None and w >= hi),
                         mark=r.w_plus if r.w_plus in dist else None, label=f"W+ = {fmt(r.w_plus, 1)}")
            elif kind == "2":
                a, b, c, d = [int(v) for v in _numbers(_ask("Nhập a b c d (bảng 2×2)"))]
                alt = _alt(None)
                alpha = float(_ask("α", "0,05").replace(",", "."))
                r = mcnemar(a, b, c, d, alternative=alt, alpha=alpha, method="auto")
                print()
                print("   " + r.report().replace("\n", "\n   "))
            else:
                continue
        except (ValueError, ZeroDivisionError) as e:
            print(RED(f"   Số liệu chưa hợp lệ: {e}"))
        print()


# ---------------------------------------------------------------------------
MENU = [
    ("1", "Kiểm tra tự động 11 phép (Slide 18)", demo_tests),
    ("2", "W1 · Giải từng bước, phân phối chính xác của W+ (Slide 9)", demo_w1),
    ("3", "W2 & W3 · Hạng trùng; ngoại lai làm t-test bỏ sót (Slide 10)", demo_w2_w3),
    ("4", "M1 · Hai mô hình ML trên cùng 150 mẫu test (Slide 14)", demo_m1),
    ("5", "M2 & M3 · Dùng nhầm công thức; mẫu nhỏ phải dùng bản chính xác (Slide 15–16)", demo_m2_m3),
    ("6", "Mô phỏng sai lầm loại I và lực kiểm định, vẽ đồ thị (Slide 19–20)", demo_simulation),
    ("7", "Tự nhập số liệu bất kỳ", demo_custom),
]
SCRIPT = ["1", "2", "3", "4", "5", "6"]


def run_script():
    for i, key in enumerate(SCRIPT):
        dict((k, f) for k, _, f in MENU)[key]()
        if i < len(SCRIPT) - 1:
            pause("Enter để sang phần tiếp theo")
    print("\n" + GREEN(BOLD("   Hết kịch bản demo. Cảm ơn thầy cô và các bạn!")))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    funcs = {k: f for k, _, f in MENU}
    if args:
        key = args[0].lower()
        if key in ("k", "kichban", "all"):
            run_script()
        elif key in funcs:
            funcs[key]()
        else:
            print(__doc__)
        return
    while True:
        print("\n" + BOLD("  DEMO · Wilcoxon Signed-Rank & McNemar · Nhóm 2"))
        print("  " + "─" * 60)
        for k, label, _ in MENU:
            print(f"   {BOLD(k)}  {label}")
        print(f"   {BOLD('k')}  Chạy cả kịch bản 1 → 6 theo thứ tự slide (khoảng 4–5 phút)")
        print(f"   {BOLD('0')}  Thoát")
        ch = _ask("Chọn").lower()
        if ch in ("0", "q", ""):
            break
        if ch == "k":
            run_script()
        elif ch in funcs:
            funcs[ch]()
            pause("Enter để về menu")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
