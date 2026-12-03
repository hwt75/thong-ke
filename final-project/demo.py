"""DEMO trình chiếu — Wilcoxon Signed-Rank & McNemar (Nhóm 2, IT5208).

Mỗi mục ứng với một slide, chạy trực tiếp code tự cài đặt (core.py, wilcoxon.py, mcnemar.py)
và in ra đúng các con số trên slide.

Cách chạy (mở cmd / PowerShell trong thư mục final-project):
    python demo.py            menu chọn mục
    python demo.py k          chạy cả kịch bản 1 → 7 theo thứ tự slide (dừng chờ Enter giữa các bước)
    python demo.py 1          chạy thẳng mục 1 (W1)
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
    title("Slide 21", "Kiểm tra tự động: 11 phép so với kết quả giải tay")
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
    title("Slide 10", "W1 · Code tối ưu có chạy nhanh hơn code cũ?  (n = 10 ≤ 20, một phía, α = 0,05)")
    r = wilcoxon_signed_rank(W1_X, W1_Y, alternative="greater", alpha=0.05, method="exact")
    step("Bước 1–3: tính d = x − y, bỏ d = 0, xếp hạng |d|")
    rank_table("Bộ input", [("Code cũ X (ms)", W1_X), ("Code mới Y (ms)", W1_Y)],
               [x - y for x, y in zip(W1_X, W1_Y)], r.ranks, "d = x − y", 6)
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
    print(f"\n   Miền bác bỏ (mức thực tế ≤ α): W_α = {{W+ ≥ {fmt(hi, 1)}}}"
          f"  ⇔  {{W⁻ ≤ {fmt(r.n * (r.n + 1) / 2 - hi, 1)}}}  (đúng bằng bảng Wilcoxon trên slide)")
    print(f"   Quan sát: W⁻ = 2 + 1 = {fmt(r.w_minus, 1)} ≤ 10")
    print(f"   Chỉ {BOLD(f'{count}/{total}')} khả năng cho W+ ≥ 52  →  p-value = {count}/{total} = {fmt(r.p_value, 4)}")
    verdict(r.reject, "Phiên bản tối ưu chạy nhanh hơn có ý nghĩa thống kê.", "")


# ---------------------------------------------------------------------------
# 3. W2 — có d = 0 và hạng trùng, n nhỏ
# ---------------------------------------------------------------------------
def rank_table(head, rows, d, ranks, label_d, width=6):
    """In bảng dữ liệu cặp: các dòng số liệu, dòng d (âm tô đỏ, 0 ghi 'loại') và dòng hạng."""
    print("   " + f"{head:<16}" + "".join(f"{i:>{width}}" for i in range(1, len(d) + 1)))
    for name, vals in rows:
        print("   " + f"{name:<16}" + "".join(f"{fmt(v, 1):>{width}}" for v in vals))
    it = iter(ranks)
    dline = rline = ""
    for di in d:
        if di == 0:
            dline += DIM("loại".rjust(width))
            rline += DIM("—".rjust(width))
        else:
            rk = fmt(next(it), 1)
            col = RED if di < 0 else str
            dline += col((("+" if di > 0 else "") + fmt(di, 1)).rjust(width))
            rline += col(rk.rjust(width))
    print("   " + f"{label_d:<16}" + dline)
    print("   " + f"{'Hạng |d|':<16}" + rline)


def demo_w2():
    import examples
    title("Slide 11", "W2 · Điểm hài lòng 12 người dùng: có d = 0 và hạng trùng  (hai phía, α = 0,05)")
    X, Y = examples.W2_BEFORE, examples.W2_AFTER
    r = wilcoxon_signed_rank(Y, X, alternative="two-sided", alpha=0.05, method="exact")
    d_all = [y - x for x, y in zip(X, Y)]
    rank_table("Người dùng", [("Trước (X)", X), ("Sau (Y)", Y)], d_all, r.ranks, "d = y − x", 5)
    pause()
    step("Loại d = 0, lấy hạng trung bình cho các giá trị bằng nhau")
    print(f"   Loại {r.n_original - r.n} cặp d = 0 (người 3 và 9) → n = {r.n} ≤ 20 → phân phối chính xác")
    print("   |d| = 1 (3 cặp) → hạng (1 + 2 + 3)/3 = 2;   |d| = 2 (5 cặp) → hạng 6;   |d| = 3 (2 cặp) → hạng 9,5")
    print(f"   W⁻ = {fmt(r.w_minus, 1)};  W⁺ = 55 − 2 = {fmt(r.w_plus, 1)};  "
          f"W = min(W⁺, W⁻) = {BOLD(fmt(min(r.w_plus, r.w_minus), 1))}")
    pause()
    step("So với miền bác bỏ")
    print("   Tra bảng Wilcoxon (n = 10, hai phía, α = 0,05): W_α = {W ≤ 8}  →  2 ≤ 8")
    lo, _ = exact_critical_region(exact_distribution(r.ranks), "two-sided", 0.05)
    print(f"   Code tính chính xác theo đúng các hạng trùng: W_α = {{W ≤ {fmt(lo, 1)}}},"
          f"  p-value = {fmt(r.p_value, 4)}  → cùng kết luận")
    verdict(r.reject, "Điểm hài lòng thay đổi (tăng lên) có ý nghĩa thống kê.", "")


# ---------------------------------------------------------------------------
# 3b. W3 — n = 25 > 20, xấp xỉ chuẩn có hiệu chỉnh hạng trùng
# ---------------------------------------------------------------------------
def demo_w3():
    import examples
    title("Slide 12", "W3 · Độ trễ 25 yêu cầu API trước/sau khi bật Redis Cache  (n > 20 → xấp xỉ chuẩn)")
    X, Y = examples.W3_BEFORE, examples.W3_AFTER
    r = wilcoxon_signed_rank(X, Y, alternative="two-sided", alpha=0.05, method="auto")
    d_all = [x - y for x, y in zip(X, Y)]
    rank_table("Yêu cầu", [("Trước X (ms)", X[:13]), ("Sau Y (ms)", Y[:13])], d_all[:13], r.ranks[:13],
               "d = x − y", 5)
    rank_table("Yêu cầu (tiếp)", [("Trước X (ms)", X[13:]), ("Sau Y (ms)", Y[13:])], d_all[13:], r.ranks[13:],
               "d = x − y", 5)
    print(DIM("   (màu đỏ: 8 yêu cầu chậm hơn sau khi bật cache)"))
    pause()
    step("Tính Z theo công thức xấp xỉ chuẩn")
    corr = sum(t ** 3 - t for t in r.tie_sizes) / 48
    print(f"   n = {r.n} (không có d = 0);  nhóm hạng trùng t = {tuple(sorted(r.tie_sizes))};  "
          f"W⁺ = {fmt(r.w_plus, 1)},  W⁻ = {fmt(r.w_minus, 1)}")
    print(f"   E[W⁺] = 25·26/4 = {fmt(r.mean, 2)}")
    print(f"   Σ(t³ − t)/48 = (6 + 6 + 24)/48 = {fmt(corr, 2)}")
    print(f"   V[W⁺] = 25·26·51/24 − {fmt(corr, 2)} = {fmt(r.var + corr, 2)} − {fmt(corr, 2)} = {fmt(r.var, 2)}")
    print(f"   Z = (248 − 162,5)/√{fmt(r.var, 2)} = {BOLD(fmt(r.k, 3))}")
    pause()
    print(f"   W_α = (−∞; −1,96) ∪ (1,96; +∞);   |Z| = {fmt(r.k, 3)} > 1,96;   p = 2·(1 − Φ(2,301)) = {fmt(r.p_value, 4)}")
    verdict(r.reject, "Độ trễ API giảm có ý nghĩa thống kê sau khi bật Redis Cache (W⁺ > E[W⁺]).", "")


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
    title("Slide 16", "M1 · Logistic Regression và k-NN trên cùng 150 mẫu test  (b + c ≥ 25)", BLUE)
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
    print(f"   Dạng χ²: χ² = (|{b} − {c}| − 1)²/{b + c} = 484/29 = {BOLD(fmt(r.k ** 2, 3, True))} > χ²(0,05; 1) = 3,841")
    verdict(r.reject, f"Hai mô hình khác nhau rõ rệt, k-NN tốt hơn (c = {c} ≫ b = {b}).", "")


# ---------------------------------------------------------------------------
# 5. M2 & M3
# ---------------------------------------------------------------------------
def demo_m2_m3():
    title("Slide 17", "M2 · Thuốc giảm đau, cùng 400 bệnh nhân: McNemar và công thức dùng nhầm", BLUE)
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

    title("Slide 18", "M3 · Mẫu nhỏ b + c = 8: bản chính xác và xấp xỉ chuẩn cho kết luận ngược nhau", BLUE)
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
    title("Slide 20", "Kiểm chứng bằng mô phỏng Monte Carlo (seed = 2026)", GREEN)
    print(f"   3 kiểm định × 4.000 lần lặp khi H0 đúng + 12 × 2.000 lần lặp đo lực kiểm định")
    t0 = time.time()
    r = S.run_all(S.Progress(S.TOTAL_STEPS))
    print(DIM(f"   xong trong {fmt(time.time() - t0, 1)} giây"))

    step("Type I Error: tỷ lệ bác bỏ nhầm khi H0 đúng (α = 0,05, 4.000 lần)")
    rows = [("Wilcoxon Signed-Rank (Exact)", "n = 10", r["w_exact"]),
            ("Wilcoxon Signed-Rank (Normal Approx.)", "n = 30", r["w_normal"]),
            ("McNemar's Test (Exact Binomial)", "n = 40", r["m_exact"])]
    for name, cfg, v in rows:
        ok = GREEN("✔ ≤ 0,05") if v <= 0.05 else RED("✘ > 0,05")
        print(f"   {name:<40}{cfg:<9}{BOLD(fmt(v, 3, True))}  ({round(v * 4000)}/4000)  {ok}")
    pause()

    step("Statistical Power 1 − β: Wilcoxon và Paired t-test  (n = 20, H1: Md > 0, 2.000 lần mỗi điểm)")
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
        print(f"   Đã vẽ đồ thị: {path}")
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
    ("1", "W1 · Code cũ/mới, giải từng bước, phân phối chính xác của W+ (Slide 10)", demo_w1),
    ("2", "W2 · Điểm hài lòng: loại d = 0, hạng trùng, W = min(W⁺, W⁻) (Slide 11)", demo_w2),
    ("3", "W3 · Độ trễ API 25 yêu cầu, xấp xỉ chuẩn Z (Slide 12)", demo_w3),
    ("4", "M1 · Hai mô hình ML trên cùng 150 mẫu test (Slide 16)", demo_m1),
    ("5", "M2 & M3 · Thuốc giảm đau; mẫu nhỏ phải dùng bản chính xác (Slide 17–18)", demo_m2_m3),
    ("6", "Mô phỏng Type I Error và Statistical Power, vẽ đồ thị (Slide 20)", demo_simulation),
    ("7", "Kiểm tra tự động 11 phép, code tự cài (Slide 21)", demo_tests),
    ("8", "Tự nhập số liệu bất kỳ", demo_custom),
]
SCRIPT = ["1", "2", "3", "4", "5", "6", "7"]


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
        print(f"   {BOLD('k')}  Chạy cả kịch bản 1 → 7 theo thứ tự slide (khoảng 5 phút)")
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
