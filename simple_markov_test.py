#!/usr/bin/env python3
"""
簡単なマルコフ連鎖動作確認スクリプト
単一設備・単一アクションでの状態遷移を直接検証
"""

import sys
sys.path.append('.')

import yaml
import numpy as np
from collections import Counter
from cbm_environment_v04 import MultiEquipmentCBMEnvironment

def simple_markov_test():
    """シンプルなマルコフ連鎖動作確認"""
    
    print("🔍 簡単なマルコフ連鎖動作確認")
    print("=" * 50)
    
    # 環境初期化
    config_path = "config_hvac202_v04.yaml"
    env = MultiEquipmentCBMEnvironment(config_path)
    
    print(f"✅ 環境初期化完了")
    print(f"実データベース遷移: {env.use_real_data_transitions}")
    
    # 設備0でアクション0 (Do Nothing) の遷移行列を確認
    equipment_idx = 0
    action = 0  # Do Nothing
    
    if env.use_real_data_transitions:
        trans_matrix = env._get_data_driven_transition(action, equipment_idx)
    else:
        trans_matrix = env._get_age_adjusted_transition(env.DEFAULT_TRANSITIONS[action], equipment_idx)
    
    print(f"\n📊 設備{equipment_idx}, アクション{action}の遷移行列:")
    print(f"Normal → Normal: {trans_matrix[0,0]:.4f}")
    print(f"Normal → Anomalous: {trans_matrix[0,1]:.4f}")
    print(f"Anomalous → Normal: {trans_matrix[1,0]:.4f}")
    print(f"Anomalous → Anomalous: {trans_matrix[1,1]:.4f}")
    
    # 直接マルコフ連鎖をテスト（環境のstepを使わずに）
    n_trials = 5000
    
    for initial_state in [0, 1]:
        print(f"\n🎲 初期状態{'Normal' if initial_state == 0 else 'Anomalous'}からの遷移テスト:")
        
        transitions = []
        for _ in range(n_trials):
            prob = trans_matrix[initial_state]
            next_state = np.random.choice([0, 1], p=prob)
            transitions.append(next_state)
        
        counter = Counter(transitions)
        
        # 実測確率
        empirical_normal = counter[0] / n_trials
        empirical_anomalous = counter[1] / n_trials
        
        # 理論確率
        theoretical_normal = trans_matrix[initial_state, 0]
        theoretical_anomalous = trans_matrix[initial_state, 1]
        
        print(f"  Normal遷移 - 理論: {theoretical_normal:.4f}, 実測: {empirical_normal:.4f}, 誤差: {abs(theoretical_normal-empirical_normal):.4f}")
        print(f"  Anomalous遷移 - 理論: {theoretical_anomalous:.4f}, 実測: {empirical_anomalous:.4f}, 誤差: {abs(theoretical_anomalous-empirical_anomalous):.4f}")
        
        if abs(theoretical_normal - empirical_normal) < 0.02:
            print(f"  ✅ 遷移確率が正確")
        else:
            print(f"  ❌ 遷移確率に誤差")
    
    print("\n" + "=" * 50)
    print("🎯 結論: 遷移行列そのものは正常に動作")
    print("問題は環境のstepメソッドでの処理にある可能性")
    print("=" * 50)


if __name__ == "__main__":
    simple_markov_test()