"""교안에 들어가는 설명 그림(테이블 관계도, 분석 흐름)을 matplotlib 으로 그린다."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.family"] = ["Malgun Gothic", "DejaVu Sans"]
NAVY, BLUE, PINK, ORANGE, GREY = "#1f3a5f", "#03588C", "#b5245e", "#e8890c", "#6b7280"


def table_box(ax, x, top, w, name, cols, note=None, head=NAVY):
    """표 하나를 '이름 띠 + 열 목록' 상자로 그린다. cols 의 'PK '/'FK ' 접두어는 색으로 구분."""
    rh = 0.36
    h = rh * (len(cols) + 1)
    ax.add_patch(FancyBboxPatch((x, top - h), w, h, boxstyle="round,pad=0.02", fc="white", ec=head, lw=1.4, zorder=2))
    ax.add_patch(FancyBboxPatch((x, top - rh), w, rh, boxstyle="round,pad=0.02", fc=head, ec=head, zorder=3))
    ax.text(x + w / 2, top - rh / 2, name, ha="center", va="center", color="white", fontsize=11.5,
            fontweight="bold", zorder=4)
    for k, col in enumerate(cols):
        color = PINK if col.startswith("PK") else (BLUE if col.startswith("FK") else "#222")
        ax.text(x + 0.12, top - rh * (k + 1.5), col, va="center", fontsize=9.6, color=color, zorder=4)
    if note:
        ax.text(x + w / 2, top - h - 0.2, note, ha="center", va="top", fontsize=8.8, color=GREY)
    return top - h


def link(ax, a, b, text, dx=0.0, dy=0.12):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=ORANGE, lw=1.8, zorder=1))
    ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, text, ha="center", va="bottom", fontsize=9,
            color="#8a5a00")


def fig_relation(out):
    fig, ax = plt.subplots(figsize=(13.2, 8.7))
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 8.7)
    ax.axis("off")
    W, RH = 3.0, 0.36
    T1, T2 = 8.4, 4.7                      # 윗줄 · 아랫줄 표의 위쪽 y 좌표
    # 윗줄: customers - orders - payments, 오른쪽 가운데: reviews
    table_box(ax, 0.3, T1, W, "customers  (고객)",
              ["PK customer_id", "customer_unique_id", "customer_city", "customer_state"],
              "한 행 = 주문할 때의 고객 정보")
    table_box(ax, 5.0, T1, W + 0.3, "orders  (주문)",
              ["PK order_id", "FK customer_id", "order_status", "order_purchase_timestamp",
               "order_delivered_customer_date", "order_estimated_delivery_date"],
              "한 행 = 주문 1건")
    table_box(ax, 9.9, T1, W, "payments  (결제)",
              ["FK order_id", "payment_type", "payment_installments", "payment_value"],
              "한 행 = 결제 1번")
    table_box(ax, 9.9, 5.5, W, "reviews  (리뷰)",
              ["FK order_id", "review_score", "review_comment_message"],
              "한 행 = 리뷰 1개")
    # 아랫줄: products - items, 그 아래 category · sellers
    table_box(ax, 5.0, T2, W + 0.3, "items  (주문 상품)",
              ["FK order_id", "FK product_id", "FK seller_id", "price", "freight_value"],
              "한 행 = 주문에 담긴 상품 1개")
    table_box(ax, 0.3, T2, W, "products  (상품)",
              ["PK product_id", "product_category_name"], "한 행 = 상품 1종", head=BLUE)
    table_box(ax, 0.3, 2.55, W, "category  (카테고리 번역)",
              ["product_category_name", "product_category_name_english"], head=BLUE)
    table_box(ax, 9.9, 3.1, W, "sellers  (판매자)",
              ["PK seller_id", "seller_city", "seller_state"], "한 행 = 판매자 1명", head=BLUE)

    link(ax, (5.0, T1 - RH * 2.5), (3.3, T1 - RH * 1.5), "customer_id\nN : 1", dy=0.1)
    link(ax, (9.9, T1 - RH * 1.5), (8.3, T1 - RH * 1.5), "order_id   N : 1", dy=0.06)
    link(ax, (9.9, 5.5 - RH * 1.5), (8.3, T1 - RH * 5.5), "order_id   N : 1", dx=0.75, dy=-0.05)
    link(ax, (7.85, T2), (7.85, T1 - RH * 7), "order_id\nN : 1", dx=0.55, dy=-0.25)
    link(ax, (5.0, T2 - RH * 2.5), (3.3, T2 - RH * 1.5), "product_id\nN : 1", dy=0.08)
    link(ax, (2.95, T2 - RH * 3), (2.95, 2.55), "category_name", dx=0.9, dy=-0.12)
    link(ax, (8.3, T2 - RH * 3.5), (9.9, 3.1 - RH * 1.5), "seller_id   N : 1", dx=0.2, dy=0.22)
    ax.text(0.3, 0.2, "PK = 그 표에서 한 번씩만 나오는 번호(기본 키)   FK = 다른 표를 가리키는 번호(외래 키)\n"
                      "화살표는 '여러 행(N)' 쪽에서 '한 행(1)' 쪽으로 향합니다. 예) 주문 1건에 결제가 여러 번, 상품이 여러 개.",
            fontsize=9.6, color="#444", linespacing=1.6)
    fig.savefig(out / "guide_relation.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def fig_flow(out):
    steps = [("① 질문 만들기", "무엇을 알고 싶은가"), ("② 불러오기 · 살펴보기", "행 · 열 · 자료형 · 결측"),
             ("③ 전처리", "분석 대상 · 날짜 변환"), ("④ 합치기", "키 확인 · merge"),
             ("⑤ 집계 · 시각화", "groupby · 그래프"), ("⑥ 해석 · 정리", "인사이트 · 제안")]
    fig, ax = plt.subplots(figsize=(13.2, 1.9))
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 1.9)
    ax.axis("off")
    w, gap = 1.9, 0.32
    for k, (a, b) in enumerate(steps):
        x = 0.15 + k * (w + gap)
        ax.add_patch(FancyBboxPatch((x, 0.35), w, 1.2, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc="#eef3f8" if k % 2 == 0 else "#fff4e5", ec=NAVY, lw=1.3))
        ax.text(x + w / 2, 1.15, a, ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)
        ax.text(x + w / 2, 0.7, b, ha="center", va="center", fontsize=9, color="#374151")
        if k < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.04, 0.95), (x + w + gap - 0.04, 0.95), arrowstyle="-|>",
                                         mutation_scale=13, color=ORANGE, lw=1.8))
    fig.savefig(out / "guide_flow.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def make_all(out):
    out.mkdir(parents=True, exist_ok=True)
    fig_relation(out)
    fig_flow(out)
