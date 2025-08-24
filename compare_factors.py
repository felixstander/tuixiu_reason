import pandas as pd


def compare_level_1(df):
    """
    第一层级比较：网点产值目标是否为 0
    规则：产值目标 > 0 的胜出
    """
    # 找出所有产值 > 0 的网点
    winners = df[df["产值目标"] > 0]
    if len(winners) == 0:  # 如果所有网点产值都为0，则都进入下一轮
        return df, "所有网点产值目标均为0", df.index.tolist()
    if len(winners) == len(df):  # 如果所有网点产值都>0，则都进入下一轮
        return df, "所有网点产值目标均>0", df.index.tolist()

    # 筛选出胜出者和淘汰者
    losers = df[df["产值目标"] <= 0]
    loser_names = losers["网点名称"].tolist()

    explanation = f"因“产值目标大于0”胜出（淘汰了: {', '.join(loser_names)}）"
    return winners, explanation, winners.index.tolist()


def compare_level_2(df):
    """
    第二层级比较：客户偏好概率
    规则：只有一个网点处于最高偏好概率减去 10% 的范围内
    """
    if len(df) <= 1:
        return df, "已是唯一最优", df.index.tolist()

    max_prob = df["客户偏好概率"].max()
    threshold = max_prob * 0.9  # 最高偏好概率减去10%

    # 找出在最优区间的网点
    winners = df[df["客户偏好概率"] >= threshold]

    if len(winners) == 1:
        winner_name = winners["网点名称"].iloc[0]
        loser_names = df[df.index != winners.index[0]]["网点名称"].tolist()
        explanation = f"因“客户偏好概率最高({max_prob:.2f})”胜出（优于: {', '.join(loser_names)}）"
        return winners, explanation, winners.index.tolist()
    elif len(winners) == len(df):
        return df, "客户偏好概率均在最优区间", df.index.tolist()
    else:
        # 如果有多个胜出者，他们将一起进入下一轮
        loser_names = df[~df.index.isin(winners.index)]["网点名称"].tolist()
        explanation = (
            f"因“客户偏好概率更高”进入下一轮（淘汰了: {', '.join(loser_names)}）"
        )
        return winners, explanation, winners.index.tolist()


def compare_level_3(df):
    """
    第三层级比较：示例，选择距离最近的
    """
    if len(df) <= 1:
        return df, "已是唯一最优", df.index.tolist()

    min_distance = df["距离（km）"].min()
    winners = df[df["距离（km）"] == min_distance]

    if len(winners) == 1:
        winner_name = winners["网点名称"].iloc[0]
        loser_names = df[df.index != winners.index[0]]["网点名称"].tolist()
        explanation = (
            f"因“距离最近({min_distance}km)”胜出（优于: {', '.join(loser_names)}）"
        )
        return winners, explanation, winners.index.tolist()
    else:
        # 如果距离相同，可以认为他们都是最优，或继续下一轮
        return winners, "因“距离最近”胜出", winners.index.tolist()
