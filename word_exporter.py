import re
import base64
import io
import markdown
import matplotlib.pyplot as plt
import matplotlib
import matplotlib.patheffects as pe
import numpy as np

# 引入平滑曲线算法
try:
    from scipy.interpolate import make_interp_spline
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

# 使用非交互式后端，防止在没有GUI的服务器上报错
matplotlib.use('Agg')


def create_chart_base64(chart_type: str, labels: list, values: list) -> str:
    """解析数据生成多元化图表，返回 Base64 编码"""
    fig, ax = plt.subplots(figsize=(11, 5.5))
    bg_color = '#ffffff'
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    # 顶级数据可视化调色盘 (AntV/Echarts 现代主题)
    colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc']
    colors = [colors[i % len(colors)] for i in range(len(labels))]

    # 🚀 增加 Docker Linux 中文字体兼容支持：加入 WenQuanYi Micro Hei
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'WenQuanYi Micro Hei', 'PingFang SC', 'sans-serif']
    plt.rcParams['axes.unicode_minus'] = False

    # ==========================================
    # 形态 1：教学结构图 (水平进度条排版)
    # ==========================================
    if chart_type == 'HBAR':
        y_pos = np.arange(len(labels))
        ax.barh(y_pos, [max(values) * 1.15] * len(values), color='#f1f5f9', height=0.45, edgecolor='none', zorder=1)
        bars = ax.barh(y_pos, values, color=colors, height=0.45, edgecolor='none', zorder=3)
        ax.invert_yaxis()

        for idx, bar in enumerate(bars):
            w = bar.get_width()
            display_val = int(w) if w == int(w) else f"{w:.1f}"
            ax.text(w + (max(values) * 0.02), bar.get_y() + bar.get_height() / 2,
                    display_val, va='center', ha='left', fontsize=12, fontweight='bold', color=colors[idx], zorder=4)

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.set_xticks([])
        plt.yticks(y_pos, labels, fontsize=12, color='#334155', fontweight='bold')
        ax.tick_params(axis='y', length=0, pad=10)

    # ==========================================
    # 形态 2：语速趋势曲线图 (平滑面积图)
    # ==========================================
    elif chart_type == 'CURVE':
        x = np.arange(len(labels))
        y = np.array(values)

        if HAS_SCIPY and len(x) > 3:
            spl = make_interp_spline(x, y, k=3)
            x_smooth = np.linspace(x.min(), x.max(), 300)
            y_smooth = spl(x_smooth)
        else:
            x_smooth, y_smooth = x, y

        ax.plot(x_smooth, y_smooth, color='#3b82f6', linewidth=4, zorder=4)
        y_bottom = min(y) * 0.8
        ax.fill_between(x_smooth, y_smooth, y_bottom, color='#3b82f6', alpha=0.15, zorder=3)
        ax.set_ylim(y_bottom, max(y) * 1.15)

        ax.scatter(x, y, color='white', edgecolor='#3b82f6', linewidth=2.5, s=80, zorder=5)
        for i, v in enumerate(y):
            display_val = int(v) if v == int(v) else f"{v:.1f}"
            ax.text(x[i], v + (max(y) - min(y)) * 0.06, display_val, ha='center', va='bottom',
                    fontsize=11, fontweight='bold', color='#1e40af',
                    bbox=dict(facecolor='white', edgecolor='#bfdbfe', boxstyle='round,pad=0.4', alpha=0.9), zorder=6)

        ax.grid(axis='y', linestyle='--', alpha=0.5, color='#cbd5e1', zorder=1)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.spines['bottom'].set_color('#94a3b8')
        plt.xticks(x, labels, rotation=20 if len(labels) > 5 else 0, fontsize=11, color='#64748b')
        plt.yticks(fontsize=10, color='#94a3b8')
        ax.tick_params(axis='both', length=0)

    # ==========================================
    # 形态 3：经典垂直柱状图
    # ==========================================
    elif chart_type == 'BAR':
        x = np.arange(len(labels))
        ax.bar(x, [max(values) * 1.15] * len(values), color='#f8fafc', width=0.4, edgecolor='none', zorder=1)
        bars = ax.bar(x, values, color=colors, alpha=0.95, width=0.4, edgecolor='none', zorder=3)

        for idx, bar in enumerate(bars):
            yval = bar.get_height()
            display_val = int(yval) if yval == int(yval) else f"{yval:.1f}"
            ax.text(bar.get_x() + bar.get_width() / 2.0, yval + (max(values) * 0.02),
                    display_val, ha='center', va='bottom', fontsize=12, fontweight='bold', color='white',
                    bbox=dict(facecolor=colors[idx], edgecolor='none', boxstyle='round,pad=0.35', alpha=0.9), zorder=4)

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.spines['bottom'].set_color('#cbd5e1')
        plt.xticks(x, labels, rotation=15 if len(labels) > 6 else 0, fontsize=11, color='#475569')
        plt.yticks([])
        ax.tick_params(axis='both', length=0)

    # ==========================================
    # 形态 4：立体剥离式甜甜圈图
    # ==========================================
    elif chart_type == 'PIE':
        max_val = max(values)
        explode = [0.05 if v == max_val else 0.01 for v in values]
        wedges, texts, autotexts = ax.pie(
            values, autopct='%1.1f%%', startangle=90, explode=explode,
            colors=colors, pctdistance=0.78,
            wedgeprops=dict(width=0.4, edgecolor='white', linewidth=1.5),
            textprops=dict(fontsize=12, fontweight='bold', color='white')
        )
        total = sum(values)
        ax.text(0, 0.05, "样本总计", ha='center', va='center', fontsize=12, color='#64748b')
        ax.text(0, -0.15, f"{int(total) if total == int(total) else f'{total:.1f}'}", ha='center', va='center',
                fontsize=22, fontweight='bold', color='#0f172a')
        legend_labels = [f"{l} ({v})" for l, v in zip(labels, values)]
        ax.legend(wedges, legend_labels, title="📊 数据占比", loc="center left",
                  bbox_to_anchor=(1.05, 0.5), frameon=False, fontsize=11, title_fontsize=13)

    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=200, transparent=False, facecolor=bg_color, bbox_inches='tight')
    plt.close()
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')


def process_markdown_to_word_html(topic: str, teacher: str, md_text: str) -> bytes:
    """将 Markdown 转换为 Word 级 HTML 代码"""
    pattern = r'\[CHART:(BAR|LINE|PIE|CURVE|HBAR):([^:]+):([^\]]+)\]'

    def replacer(match):
        try:
            original_type = match.group(1)
            labels = match.group(2).split(',')
            values = [float(v) if '.' in v else int(v) for v in match.group(3).split(',')]

            c_type = original_type
            title = "📊 可视化数据分析视图"

            lbl_str = "".join(labels)
            if "分钟" in lbl_str and original_type == 'BAR':
                c_type = 'CURVE'
                title = "📈 课堂语速趋势曲线图 (平滑面积分析)"
            elif ("组织" in lbl_str or "讲授" in lbl_str or "互动" in lbl_str) and original_type == 'BAR':
                c_type = 'HBAR'
                title = "🧩 教学结构时长分布全景图 (横向排名分析)"

            img_b64 = create_chart_base64(c_type, labels, values)

            card_html = f"""
            <div style="background-color: #ffffff; border: 1px solid #e2e8f0; padding: 15pt; margin: 20pt 0; text-align: center;">
                <div style="text-align: left; margin-bottom: 10pt; font-family: 'Microsoft YaHei'; border-left: 4px solid #3b82f6; padding-left: 6pt; font-weight: bold; color: #1e293b; font-size: 11.5pt;">
                    {title}
                </div>
                <img src="data:image/png;base64,{img_b64}" style="max-width: 550pt; width: 100%; height: auto;" alt="{title}" />
            </div>
            """
            return card_html
        except Exception as e:
            return f'<blockquote style="color:red;">[图表渲染引擎报错: {str(e)}]</blockquote>'

    processed_md = re.sub(pattern, replacer, md_text)
    html_body = markdown.markdown(processed_md, extensions=['tables'])

    html_body = html_body.replace('<h1>', '<h1 style="text-align: center; font-size: 22pt; color: #0f172a; font-weight: bold; font-family: \'Microsoft YaHei\'; margin-bottom: 10pt;">')
    html_body = html_body.replace('<h2>', '<h2 style="font-size: 15pt; color: #1d4ed8; border-bottom: 2px solid #bfdbfe; padding-bottom: 6pt; margin-top: 24pt; margin-bottom: 12pt; font-family: \'Microsoft YaHei\';">')
    html_body = html_body.replace('<h3>', '<h3 style="font-size: 12.5pt; color: #1e3a8a; margin-top: 16pt; margin-bottom: 8pt; font-family: \'Microsoft YaHei\'; font-weight: bold;">')
    html_body = html_body.replace('<p>', '<p style="margin-top:0; margin-bottom: 10pt; text-indent: 22pt; line-height: 1.8; text-align: justify; font-family: \'Microsoft YaHei\'; font-size: 11pt; color: #334155;">')
    html_body = html_body.replace('<ul>', '<ul style="margin-top: 0; margin-bottom: 10pt; padding-left: 20pt; font-family: \'Microsoft YaHei\'; color: #334155; line-height: 1.8;">')
    html_body = html_body.replace('<ol>', '<ol style="margin-top: 0; margin-bottom: 10pt; padding-left: 20pt; font-family: \'Microsoft YaHei\'; color: #334155; line-height: 1.8;">')
    html_body = html_body.replace('<li>', '<li style="margin-bottom: 4pt;">')
    html_body = html_body.replace('<strong>', '<strong style="color: #0369a1; background-color: #e0f2fe; font-weight: bold; padding: 1px 5px; border-radius: 4px; border: 1px solid #bae6fd; text-indent: 0;">')
    html_body = html_body.replace('<blockquote>', '<blockquote style="border-left: 5px solid #6366f1; padding: 10pt 12pt; margin: 15pt 0; color: #475569; background-color: #eef2ff; font-family: \'Microsoft YaHei\'; font-size: 10.5pt;">')
    html_body = html_body.replace('<table>', '<table style="border-collapse: collapse; width: 100%; border: 1px solid #cbd5e1; margin: 15pt 0; font-family: \'Microsoft YaHei\'; font-size: 10.5pt;">')
    html_body = html_body.replace('<th>', '<th style="border: 1px solid #cbd5e1; padding: 10pt; background-color: #f1f5f9; color: #334155; font-weight: bold; text-align: left;">')
    html_body = html_body.replace('<td>', '<td style="border: 1px solid #cbd5e1; padding: 10pt; text-align: left; vertical-align: top; color: #475569;">')
    html_body = re.sub(r'[(（\[](\d{1,2})[分:](\d{2})[秒\]）)]', r'<span style="background-color: #fff7ed; color: #c2410c; padding: 2px 6px; border: 1px solid #fdba74; border-radius: 4px; font-family: monospace; font-weight: bold; text-indent: 0;">⏱️ \1:\2</span>', html_body)

    word_html_template = f"""
    <html xmlns:o='urn:schemas-microsoft-com:office:office'
          xmlns:w='urn:schemas-microsoft-com:office:word'
          xmlns='http://www.w3.org/TR/REC-html40'>
    <head>
      <meta charset='utf-8'>
      <title>{topic}教学诊断报告</title>
      <!--[if gte mso 9]>
      <xml>
        <w:WordDocument>
          <w:View>Print</w:View>
          <w:Zoom>100</w:Zoom>
          <w:DoNotOptimizeForBrowser/>
        </w:WordDocument>
      </xml>
      <![endif]-->
      <style>
        @page WordSection1 {{ 
            size: 595.3pt 841.9pt; 
            margin: 72.0pt 90.0pt 72.0pt 90.0pt; 
            mso-header-margin: 35.4pt;
            mso-footer-margin: 35.4pt;
        }}
        div.WordSection1 {{ page: WordSection1; }}
      </style>
    </head>
    <body style="font-family: 'Microsoft YaHei', sans-serif; color: #334155; background-color: #ffffff;">
      <div class="WordSection1">
        <h1 style="text-align: center; font-size: 26pt; color: #0f172a; font-weight: 900; margin-bottom: 5pt; font-family: 'Microsoft YaHei'; letter-spacing: 1px;">{topic} 教学诊断报告</h1>
        <div style="text-align: center; font-size: 11pt; color: #64748b; margin-bottom: 30pt; border-bottom: 2px solid #e2e8f0; padding-bottom: 12pt; font-family: 'Microsoft YaHei'; letter-spacing: 1px;">
            <span style="color: #3b82f6;">◆</span> 主讲教师：{teacher} &nbsp;&nbsp;|&nbsp;&nbsp; <span style="color: #3b82f6;">◆</span> 诊断引擎：AI 智能教研系统
        </div>
        {html_body}
      </div>
    </body>
    </html>
    """
    return word_html_template.encode('utf-8')