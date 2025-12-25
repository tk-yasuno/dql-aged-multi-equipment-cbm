#!/usr/bin/env python3
"""
環境の実際のstepメソッドでのマルコフ連鎖動作確認
単一設備のみでのテスト
"""

import sys
sys.path.append('.')

import yaml
import numpy as np
from collections import Counter
from cbm_environment_v04 import MultiEquipmentCBMEnvironment

def test_environment_markov():
    """環境のstepメソッドでのマルコフ連鎖テスト"""
    
    print("🔍 環境stepメソッドでのマルコフ連鎖確認")
    print("=" * 50)
    
    # 環境初期化
    config_path = "config_hvac202_v04.yaml"
    env = MultiEquipmentCBMEnvironment(config_path)
    
    print(f"✅ 環境初期化完了")
    print(f"実データベース遷移: {env.use_real_data_transitions}")
    
    # 設備0、アクション0 (Do Nothing) での遷移確率を取得
    equipment_idx = 0
    action = 0
    trans_matrix = env._get_data_driven_transition(action, equipment_idx)
    
    print(f"\n📊 理論遷移確率 (設備{equipment_idx}, アクション{action}):")
    print(f"Normal → Normal: {trans_matrix[0,0]:.4f}")
    print(f"Normal → Anomalous: {trans_matrix[0,1]:.4f}")
    print(f"Anomalous → Normal: {trans_matrix[1,0]:.4f}")
    print(f"Anomalous → Anomalous: {trans_matrix[1,1]:.4f}")
    
    # すべて「何もしない」アクションのエンコード
    # action_space = 3^6 = 729, すべて0なら index = 0
    all_do_nothing_action = 0
    
    n_trials = 2000
    
    for initial_state in [0, 1]:
        print(f"\n🎲 初期状態{'Normal' if initial_state == 0 else 'Anomalous'}での遷移テスト:")
        
        transitions = []
        
        for _ in range(n_trials):
            # 環境をリセット
            env.reset()
            
            # 設備0を特定の初期状態に設定
            env.equipment_conditions[equipment_idx] = initial_state
            old_state = env.equipment_conditions[equipment_idx]
            
            # すべて「何もしない」でステップ実行
            result = env.step(all_do_nothing_action)
            
            # 設備0の新しい状態を確認
            new_state = env.equipment_conditions[equipment_idx]
            transitions.append(new_state)
        
        # 実測遷移確率を計算
        counter = Counter(transitions)
        empirical_normal = counter.get(0, 0) / n_trials
        empirical_anomalous = counter.get(1, 0) / n_trials
        
        # 理論確率
        theoretical_normal = trans_matrix[initial_state, 0]
        theoretical_anomalous = trans_matrix[initial_state, 1]
        
        print(f"  Normal遷移 - 理論: {theoretical_normal:.4f}, 実測: {empirical_normal:.4f}, 誤差: {abs(theoretical_normal-empirical_normal):.4f}")
        print(f"  Anomalous遷移 - 理論: {theoretical_anomalous:.4f}, 実測: {empirical_anomalous:.4f}, 誤差: {abs(theoretical_anomalous-empirical_anomalous):.4f}")
        
        if abs(theoretical_normal - empirical_normal) < 0.02:
            print(f"  ✅ 環境stepでの遷移確率が正確")
        else:
            print(f"  ❌ 環境stepでの遷移確率に誤差")
    
    print("\n" + "=" * 50)
    
    # さらに詳細に他のアクションも確認
    print("\n🔧 修理アクション (action=1) の確認:")
    
    # 設備0のみ修理、他は何もしない = 1 * 3^5 = 243
    repair_equipment_0_action = 1 * (3 ** (6 - 1))  # = 243
    
    trans_matrix_repair = env._get_data_driven_transition(1, equipment_idx)  # repair action
    print(f"理論修理遷移 Normal→Normal: {trans_matrix_repair[0,0]:.4f}")
    
    # Normal状態からの修理テスト（少数回）
    repair_transitions = []
    for _ in range(500):
        env.reset()
        env.equipment_conditions[equipment_idx] = 0  # Normal
        
        result = env.step(repair_equipment_0_action)
        new_state = env.equipment_conditions[equipment_idx]
        repair_transitions.append(new_state)
    
    repair_counter = Counter(repair_transitions)
    repair_empirical_normal = repair_counter.get(0, 0) / 500
    
    print(f"修理実測 Normal→Normal: {repair_empirical_normal:.4f}")
    print(f"修理誤差: {abs(trans_matrix_repair[0,0] - repair_empirical_normal):.4f}")
    
    if abs(trans_matrix_repair[0,0] - repair_empirical_normal) < 0.05:
        print("✅ 修理アクションも正常動作")
    else:
        print("❌ 修理アクションに問題")
    
    print("=" * 50)


if __name__ == "__main__":
    test_environment_markov()