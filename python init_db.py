# init_db.py
import sqlite3

def init_database():
    print("⏳ 正在初始化本地专属教材数据库...")
    # 1. 连接数据库（如果不存在，会自动在当前目录创建 materials.db 文件）
    conn = sqlite3.connect("materials.db")
    cursor = conn.cursor()

    # 2. 创建教材数据表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS textbooks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stage TEXT,       -- 学段 (如: 小学)
            subject TEXT,     -- 学段学科 (如: 小学语文)
            edition TEXT,     -- 版本 (如: 人教版)
            grade TEXT,       -- 年级 (如: 三年级)
            title TEXT,       -- 课题/知识点名称
            content TEXT      -- 核心教材原文/课标内容
        )
    """)

    # 3. 清空旧数据（防止您重复运行脚本导致数据重复）
    cursor.execute("DELETE FROM textbooks")

    # 4. 插入您的第一批真实教材数据！（您可以随时在这里依葫芦画瓢添加新课文）
    sample_data = [
        ("小学", "小学语文", "人教版", "三年级", "秋天的雨",
         "【官方教材原文】秋天的雨，是一把钥匙。它带着清凉和温柔，轻轻地，趁你没留意，把秋天的大门打开了。秋天的雨，有一盒五彩缤纷的颜料。你看，它把黄色给了银杏树...【教参重难点】引导学生体会秋天的美好，学习运用比喻、拟人等修辞手法表达情感。"),

        ("初中", "初中物理", "人教版", "八年级", "牛顿第一定律",
         "【官方教材原文】一切物体总保持匀速直线运动状态或静止状态，除非作用在它上面的力迫使它改变这种状态。这就是著名的牛顿第一定律。它揭示了力不是维持物体运动的原因，而是改变物体运动状态的原因。【教参重难点】难点在于纠正学生日常生活中“物体的运动需要力来维持”的错误前概念，深刻理解“惯性”是物体本身的固有属性。"),

        ("高中", "高中数学", "苏教版", "高一", "集合的含义",
         "【官方教材原文】一般地，我们把研究对象统称为元素，把一些元素组成的总体叫做集合。集合中的元素具有确定性、互异性、无序性。【课标要求】了解集合的含义，体会元素与集合的属于关系，能用自然语言、图形语言、集合语言（列举法或描述法）精确描述具体问题。")
    ]

    cursor.executemany("""
        INSERT INTO textbooks (stage, subject, edition, grade, title, content)
        VALUES (?, ?, ?, ?, ?, ?)
    """, sample_data)

    # 5. 提交保存并关闭连接
    conn.commit()
    conn.close()
    print("✅ 数据库 materials.db 初始化成功！已成功录入 3 篇经典教材。")

if __name__ == "__main__":
    init_database()