#!/usr/bin/env python3
"""Apply a small set of deterministic terminology normalizations."""

from pathlib import Path


REPLACEMENTS = [
    ("馃憠", "👉"),
    ("馃", "🤗"),
    ("馃敟", "🔥"),
    ("馃殌", "🚀"),
    ("馃弳", "🏆"),
    ("馃コ", "🤖"),
    ("馃", "🦾"),
    ("馃毀", "🚧"),
    ("馃ぉ", "🤩"),
    ("馃憞", "👇"),
    ("馃弾锔?", "🏎️"),
    ("馃攽", "🔑"),
    ("馃憦", "👏"),
    ("猸愶笍", "⭐️"),
    ("鈥渙ff the cliff鈥?", "“off the cliff”"),
    ("鈥渞einforced鈥?", "“reinforced”"),
    ("跳跃鈥?）", "跳跃……）"),
    ("> 鈥?一类", "> “一类"),
    ("3 部分）鈥?Proximal", "3 部分）— Proximal"),
    ("RL 鈥?Proximal", "RL — Proximal"),
    ("Modeling鈥?”", "Modeling”"),
    ("什么鈥?）。", "什么……）。"),
    ("鈥淕", "“G"),
    ("鈥漖", "”"),
    ("鈥檚", "’s"),
    ("鈥庘€嶐煄?", ""),
    ("哈吉狗狗", "Huggy 小狗"),
    ("哈吉", "Huggy"),
    ("奖励单元", "Bonus Unit"),
    ("Github", "GitHub"),
    ("贝尔曼方程（Bellman equation）", "Bellman equation（贝尔曼方程）"),
    ("贝尔曼方程（Bellman Equation）", "Bellman equation（贝尔曼方程）"),
    ("贝尔曼方程 (Bellman equation)", "Bellman equation（贝尔曼方程）"),
    ("贝尔曼方程 (Bellman Equation)", "Bellman equation（贝尔曼方程）"),
    ("Bellman Equation（贝尔曼方程）", "Bellman equation（贝尔曼方程）"),
    ("Bellman 方程", "Bellman equation（贝尔曼方程）"),
    ("截断代理目标函数", "Clipped Surrogate Objective（截断替代目标函数）"),
    ("截断的代理目标函数（Clipped Surrogate Objective Function）", "Clipped Surrogate Objective Function（截断替代目标函数）"),
    ("截断代理目标损失（Clipped Surrogate Objective Loss）", "Clipped Surrogate Objective Loss（截断替代目标损失）"),
    ("截断的代理目标（clipped surrogate objective）", "Clipped Surrogate Objective（截断替代目标）"),
    ("代理的策略网络", "智能体的 policy network（策略网络）"),
    ("基于记忆的代理", "基于记忆的智能体"),
    ("训练代理", "训练智能体"),
    ("教导代理", "教导智能体"),
    ("代理只知道", "智能体只知道"),
    ("强化学习（Reinforcement Learning）代理", "Reinforcement Learning（强化学习）智能体"),
]


def targets() -> list[Path]:
    paths = list(Path("units/zh").rglob("*.mdx"))
    paths += [Path("units/zh/_toctree.yml")]
    paths += list(Path("notebooks").rglob("*_zh.ipynb"))
    paths += [Path("README.zh-CN.md"), Path("TRANSLATION_ZH.md")]
    return [path for path in paths if path.exists()]


def main() -> None:
    changed = 0
    for path in targets():
        original = path.read_text(encoding="utf-8")
        normalized = original
        for before, after in REPLACEMENTS:
            normalized = normalized.replace(before, after)
        if normalized != original:
            path.write_text(normalized, encoding="utf-8", newline="\n")
            changed += 1
    print(f"normalized {changed} file(s)")


if __name__ == "__main__":
    main()
