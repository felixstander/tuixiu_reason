from compare_factors import compare_level_1, compare_level_2, compare_level_3
import pandas as pd


def explain_recommendation(outlets_data):
    """
    主函数，用于生成归因解释
    :param outlets_data: 一个包含多个网点信息的列表，每个网点是字典
    :return: 解释结果的字符串和详细的对比DataFrame
    """
    df = pd.DataFrame(outlets_data)

    # 定义比较层级和对应的函数
    comparison_levels = [
        {"level_name": "产值目标", "func": compare_level_1},
        {"level_name": "客户偏好概率", "func": compare_level_2},
        {"level_name": "距离（km）", "func": compare_level_3},
        # ...可以继续添加更多层级
    ]

    # 存储每一步的解释
    explanation_path = []
    # 初始对比组
    remaining_outlets_df = df.copy()

    # 逐层对比
    for level in comparison_levels:
        if len(remaining_outlets_df) <= 1:
            break

        winners_df, explanation, winner_indices = level["func"](remaining_outlets_df)

        step_explanation = {
            "level": level["level_name"],
            "explanation": explanation,
            "winners": winners_df["网点名称"].tolist(),
            "all_compared": remaining_outlets_df["网点名称"].tolist(),
        }
        explanation_path.append(step_explanation)

        remaining_outlets_df = winners_df

    # 最终推荐的网点
    final_recommendation = (
        remaining_outlets_df.iloc[0] if not remaining_outlets_df.empty else None
    )

    # --- 生成最终呈现给用户的文本 ---
    if not final_recommendation is None:
        # 方案A：总结性卡片输出
        print("--- 归因解释报告（总结版） ---")
        print(f"\n最终推荐网点：【{final_recommendation['网点名称']}】\n")
        print("核心胜出原因：")

        # 简化解释路径
        key_factors = []
        # 只展示造成了淘汰的步骤
        for step in explanation_path:
            if set(step["winners"]) != set(step["all_compared"]):
                key_factors.append(
                    f"  - 在比拼【{step['level']}】时, {step['explanation']}"
                )

        if not key_factors:
            print("  - 在所有对比因子上均表现优异或与其他最优网点持平。")
        else:
            for factor in key_factors:
                print(factor)

        print("\n--- 对比详情 ---")
        # 添加一个'是否推荐'的列用于展示
        df["推荐"] = df["网点名称"].apply(
            lambda x: "⭐" if x == final_recommendation["网点名称"] else ""
        )
        print(df.to_string(index=False))

    else:
        print("没有找到合适的推荐网点。")

    return explanation_path, df


# --- 模拟数据 ---
# 场景1：网点A在第一层就胜出
outlets_scenario_1 = [
    {"网点名称": "网点A", "产值目标": 10000, "客户偏好概率": 0.8, "距离（km）": 5.2},
    {"网点名称": "网点B", "产值目标": 0, "客户偏好概率": 0.75, "距离（km）": 3.1},
    {"网点名称": "网点C", "产值目标": 0, "客户偏好概率": 0.9, "距离（km）": 4.5},
]

# 场景2：网点A和C进入第二层，C最终胜出
outlets_scenario_2 = [
    {"网点名称": "网点A", "产值目标": 12000, "客户偏好概率": 0.8, "距离（km）": 5.2},
    {"网点名称": "网点B", "产值目标": 0, "客户偏好概率": 0.75, "距离（km）": 3.1},
    {"网点名称": "网点C", "产值目标": 15000, "客户偏好概率": 0.9, "距离（km）": 4.5},
]

# 场景3：经过前两层筛选，最终比拼距离
outlets_scenario_3 = [
    {"网点名称": "网点A", "产值目标": 12000, "客户偏好概率": 0.8, "距离（km）": 5.2},
    {"网点名称": "网点B", "产值目标": 0, "客户偏好概率": 0.75, "距离（km）": 3.1},
    {"网点名称": "网点C", "产值目标": 15000, "客户偏好概率": 0.88, "距离（km）": 2.1},
]


if __name__ == "__main__":
    print("================== 场景1分析 ==================")
    explain_recommendation(outlets_scenario_1)
    print("\n\n================== 场景2分析 ==================")
    explain_recommendation(outlets_scenario_2)
    print("\n\n================== 场景3分析 ==================")
    explain_recommendation(outlets_scenario_3)
