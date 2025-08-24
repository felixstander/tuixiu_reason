import pandas as pd
import json  # Redis通常存储字符串，json是常用的序列化方式

# --- 1. 模拟数据源 (Redis) ---
# 在真实场景中，你会用 redis-py 库来连接和查询
mock_redis_db = {
    "outlet:A": json.dumps(
        {"网点名称": "网点A", "产值目标": 12000, "客户偏好概率": 0.8, "距离（km）": 5.2}
    ),
    "outlet:B": json.dumps(
        {"网点名称": "网点B", "产值目标": 0, "客户偏好概率": 0.75, "距离（km）": 3.1}
    ),
    "outlet:C": json.dumps(
        {"网点名称": "网点C", "产值目标": 15000, "客户偏好概率": 0.9, "距离（km）": 4.5}
    ),
    "outlet:D": json.dumps(
        {
            "网点名称": "网点D",
            "产值目标": 11000,
            "客户偏好概率": 0.85,
            "距离（km）": 2.1,
        }
    ),
}


def get_outlet_data_from_redis(outlet_name, db):
    """从模拟的Redis中获取网点数据"""
    # Key的命名惯例通常是 'object_type:id'
    key = f"outlet:{outlet_name.split('网点')[-1]}"
    data_str = db.get(key)
    if data_str:
        return json.loads(data_str)
    return None


# --- 2. 复用之前的比较逻辑函数 ---
def compare_level_1(df):
    """第一层级比较：网点产值目标是否为 0"""
    winners = df[df["产值目标"] > 0]
    if len(winners) == 0 or len(winners) == len(df):
        return df, "双方均持平", df.index.tolist()
    return winners, "因“产值目标大于0”胜出", winners.index.tolist()


def compare_level_2(df):
    """第二层级比较：客户偏好概率"""
    if len(df) <= 1:
        return df, "已是唯一最优", df.index.tolist()
    max_prob = df["客户偏好概率"].max()
    winners = df[df["客户偏好概率"] == max_prob]
    if len(winners) == len(df):  # 如果概率相同
        return df, "双方均持平", df.index.tolist()
    explanation = f"因“客户偏好概率更高({max_prob:.2f})”胜出"
    return winners, explanation, winners.index.tolist()


def compare_level_3(df):
    """第三层级比较：距离最近"""
    if len(df) <= 1:
        return df, "已是唯一最优", df.index.tolist()
    min_dist = df["距离（km）"].min()
    winners = df[df["距离（km）"] == min_dist]
    if len(winners) == len(df):  # 如果距离相同
        return df, "双方均持平", df.index.tolist()
    explanation = f"因“距离最近({min_dist}km)”胜出"
    return winners, explanation, winners.index.tolist()


# --- 3. 核心：执行一对一比较并生成报告 ---
def compare_specific_outlets(recommended_outlet_name, queried_outlet_name, db):
    """
    获取两个特定网点的数据，并生成一对一的比较报告。
    """
    print(
        f"--- 【{recommended_outlet_name}】 vs 【{queried_outlet_name}】对比分析 ---\n"
    )

    # 从模拟Redis中获取数据
    recommended_data = get_outlet_data_from_redis(recommended_outlet_name, db)
    queried_data = get_outlet_data_from_redis(queried_outlet_name, db)

    if not recommended_data or not queried_data:
        print("错误：一个或多个网点信息不存在。")
        return

    outlets_to_compare = [recommended_data, queried_data]
    df = pd.DataFrame(outlets_to_compare)

    # 定义比较层级
    comparison_levels = [
        {"level_name": "产值目标", "func": compare_level_1},
        {"level_name": "客户偏好概率", "func": compare_level_2},
        {"level_name": "距离（km）", "func": compare_level_3},
    ]

    remaining_outlets_df = df.copy()
    final_winner = None

    # 开始逐层对比
    for level in comparison_levels:
        level_name = level["level_name"]

        # 获取对比前的数据
        rec_value_before = remaining_outlets_df.loc[
            remaining_outlets_df["网点名称"] == recommended_outlet_name, level_name
        ].iloc[0]
        que_value_before = remaining_outlets_df.loc[
            remaining_outlets_df["网点名称"] == queried_outlet_name, level_name
        ].iloc[0]

        winners_df, explanation, _ = level["func"](remaining_outlets_df)

        print(f"▶ 第{comparison_levels.index(level) + 1}轮对比：【{level_name}】")

        # 判断胜负
        if len(winners_df) == 1:
            winner_name = winners_df["网点名称"].iloc[0]
            loser_name = df[df["网点名称"] != winner_name]["网点名称"].iloc[0]

            # 高亮胜者
            if winner_name == recommended_outlet_name:
                print(f"  - {recommended_outlet_name}: {rec_value_before} ✅")
                print(f"  - {queried_outlet_name}: {que_value_before} ❌")
            else:
                print(f"  - {recommended_outlet_name}: {rec_value_before} ❌")
                print(f"  - {queried_outlet_name}: {que_value_before} ✅")

            print(f"  结论：【{winner_name}】{explanation}，对比结束。")
            final_winner = winner_name
            break  # 已分出胜负，终止循环
        else:
            print(f"  - {recommended_outlet_name}: {rec_value_before}")
            print(f"  - {queried_outlet_name}: {que_value_before}")
            print("  结论：双方在此维度持平，进入下一轮比较。")

        remaining_outlets_df = winners_df
        print("-" * 20)

    if not final_winner and len(remaining_outlets_df) > 1:
        print("\n在所有已定义的因子维度上，两个网点均持平或无法区分优劣。")
        final_winner = recommended_outlet_name  # 默认推荐原始的

    print(f"\n综合来看，系统更推荐【{final_winner}】")

    # --- 生成最终的并排对比表 ---
    print("\n--- 详细数据对比 ---")
    # 转置DataFrame以便于并排比较
    df.set_index("网点名称", inplace=True)
    comparison_table = df.T
    print(comparison_table.to_string())


# --- 4. 模拟场景触发 ---
if __name__ == "__main__":
    # 场景：系统本来推荐了"网点C"，但用户点击查询了"网点A"，想知道为什么不推A
    system_recommendation = "网点C"
    user_query = "网点A"

    print("================== 场景：系统推荐C，用户查询A ==================")
    compare_specific_outlets(system_recommendation, user_query, mock_redis_db)

    print("\n\n================== 场景：系统推荐C，用户查询D ==================")
    # 另一个场景：C和D在产值和偏好上都很接近，最终靠距离胜出
    user_query_2 = "网点D"
    compare_specific_outlets(system_recommendation, user_query_2, mock_redis_db)
