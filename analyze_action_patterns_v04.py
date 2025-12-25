"""
保全アクション頻度分析 - 簡易版
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

def analyze_simple_patterns():
    """
    学習履歴からコストパターンを簡単に分析
    """
    
    print("=" * 80)
    print("🔍 保全アクション&コスト分析")
    print("=" * 80)
    
    # 学習履歴をロード
    results_path = Path("outputs_hvac202_mvp_v04_enhanced") / "training_history.json"
    with open(results_path, 'r') as f:
        data = json.load(f)
    
    costs = data['episode_costs']
    rewards = data['episode_rewards']
    
    print(f"\n📊 コスト分析:")
    print(f"   総エピソード数: {len(costs)}")
    print(f"   平均コスト: {np.mean(costs):.4f}")
    print(f"   最大コスト: {np.max(costs):.4f}")
    print(f"   コスト>0のエピソード: {sum(1 for c in costs if c > 0)}/{len(costs)} ({sum(1 for c in costs if c > 0)/len(costs)*100:.1f}%)")
    
    print(f"\n📈 報酬分析:")
    print(f"   平均報酬: {np.mean(rewards):.2f}")
    print(f"   最終20エピソード平均報酬: {np.mean(rewards[-20:]):.2f}")
    print(f"   改善度: {np.mean(rewards[-20:]) - np.mean(rewards[:20]):.2f}")
    
    # 問題の診断
    zero_cost_ratio = sum(1 for c in costs if c == 0.0) / len(costs)
    
    if zero_cost_ratio > 0.95:
        print(f"\n❌ 重大な問題: {zero_cost_ratio*100:.1f}%のエピソードでコスト0")
        print("   原因推定:")
        print("   1. 「何もしない」行動ばかり選択されている")
        print("   2. 安全ボーナス+アクションボーナスで「何もしない」が最適化されている")
        print("   3. 実際のコスト計算に問題がある可能性")
        
        print("\n🔧 次の修正案:")
        print("   1. アクションボーナスを条件付きに変更（異常設備に対してのみ）")
        print("   2. 定期的な強制保全を報酬に組み込む")
        print("   3. 長期間無保全のペナルティを追加")
    else:
        print(f"\n✅ 改善: {(1-zero_cost_ratio)*100:.1f}%のエピソードで保全実行")
    
    # 可視化
    create_cost_reward_plot(costs, rewards)

def create_cost_reward_plot(costs, rewards):
    """コストと報酬の関係を可視化"""
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # 1. コスト推移
    axes[0, 0].plot(costs, 'g-', alpha=0.7, linewidth=1)
    axes[0, 0].set_title('エピソードコストの推移', fontweight='bold')
    axes[0, 0].set_xlabel('エピソード')
    axes[0, 0].set_ylabel('コスト')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. 報酬推移  
    axes[0, 1].plot(rewards, 'b-', alpha=0.7, linewidth=1)
    axes[0, 1].plot(np.convolve(rewards, np.ones(10)/10, mode='valid'), 'r-', linewidth=2, label='10-episode avg')
    axes[0, 1].set_title('報酬の推移', fontweight='bold')
    axes[0, 1].set_xlabel('エピソード')
    axes[0, 1].set_ylabel('報酬')
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].legend()
    
    # 3. コスト分布
    non_zero_costs = [c for c in costs if c > 0]
    if len(non_zero_costs) > 0:
        axes[1, 0].hist(non_zero_costs, bins=20, alpha=0.7, color='green', edgecolor='black')
        axes[1, 0].set_title(f'コスト分布 (非ゼロのみ, n={len(non_zero_costs)})', fontweight='bold')
    else:
        axes[1, 0].text(0.5, 0.5, 'コスト>0の\nエピソードなし', ha='center', va='center', 
                       transform=axes[1, 0].transAxes, fontsize=14, fontweight='bold', color='red')
        axes[1, 0].set_title('コスト分布 - データなし', fontweight='bold')
    axes[1, 0].set_xlabel('コスト')
    axes[1, 0].set_ylabel('頻度')
    
    # 4. コスト vs 報酬
    if len(non_zero_costs) > 0:
        cost_episode_indices = [i for i, c in enumerate(costs) if c > 0]
        cost_rewards = [rewards[i] for i in cost_episode_indices]
        axes[1, 1].scatter(non_zero_costs, cost_rewards, alpha=0.6)
        axes[1, 1].set_title('コスト vs 報酬の関係', fontweight='bold')
        axes[1, 1].set_xlabel('コスト')
        axes[1, 1].set_ylabel('報酬')
    else:
        axes[1, 1].text(0.5, 0.5, 'コスト>0の\nデータなし', ha='center', va='center',
                       transform=axes[1, 1].transAxes, fontsize=14, fontweight='bold', color='red')
        axes[1, 1].set_title('コスト vs 報酬 - データなし', fontweight='bold')
    
    plt.tight_layout()
    
    # 保存
    save_path = Path("outputs_hvac202_mvp_v04_enhanced") / "cost_reward_analysis_v04.png"
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"\n✅ コスト・報酬分析プロット保存: {save_path}")
    
    plt.show()

if __name__ == "__main__":
    analyze_simple_patterns()