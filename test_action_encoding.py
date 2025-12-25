#!/usr/bin/env python3
"""
アクションエンコーディング・デコーディングの詳細確認
"""

import sys
sys.path.append('.')

import yaml
import numpy as np
from cbm_environment_v04 import MultiEquipmentCBMEnvironment

def test_action_encoding():
    """アクションエンコーディングの確認"""
    
    print("🔍 アクションエンコーディング・デコーディング確認")
    print("=" * 50)
    
    # 環境初期化
    config_path = "config_hvac202_v04.yaml"
    env = MultiEquipmentCBMEnvironment(config_path)
    
    print(f"設備数: {env.n_equipment}")
    print(f"アクション空間サイズ: {env.action_space.n}")
    
    # テストパターン
    test_cases = [
        (0, "すべて何もしない"),
        (1, "設備0のみ修理"),
        (2, "設備0のみ交換"),
        (3, "設備0何もしない、設備1修理"),
        (243, "設備0修理、他は何もしない"),
        (486, "設備0交換、他は何もしない"),
    ]
    
    print("\n📊 アクションデコーディング確認:")
    for action_int, description in test_cases:
        if action_int < env.action_space.n:
            decoded = env._decode_action(action_int)
            print(f"Action {action_int:3d}: {decoded} - {description}")
    
    # 設備0のみ修理するアクション番号を計算
    # 設備0が修理(1), 他はすべて何もしない(0)
    # [1, 0, 0, 0, 0, 0] 
    # デコード逆算: 1*3^0 + 0*3^1 + 0*3^2 + 0*3^3 + 0*3^4 + 0*3^5 = 1
    
    correct_repair_action = 1
    print(f"\n🔧 設備0のみ修理の正しいアクション: {correct_repair_action}")
    decoded_correct = env._decode_action(correct_repair_action)
    print(f"デコード結果: {decoded_correct}")
    
    # 実際にこのアクションでテスト
    print(f"\n🎲 アクション{correct_repair_action}での遷移テスト:")
    
    # 遷移行列確認
    trans_matrix_repair = env._get_data_driven_transition(1, 0)  # 設備0, 修理
    print(f"理論修理遷移 Normal→Normal: {trans_matrix_repair[0,0]:.4f}")
    
    # テスト実行
    transitions = []
    n_trials = 1000
    
    for _ in range(n_trials):
        env.reset()
        env.equipment_conditions[0] = 0  # Normal状態
        
        old_state = env.equipment_conditions[0]
        result = env.step(correct_repair_action)
        new_state = env.equipment_conditions[0]
        
        transitions.append(new_state)
    
    # 結果分析
    normal_count = sum(1 for t in transitions if t == 0)
    empirical_normal = normal_count / n_trials
    
    print(f"実測修理遷移 Normal→Normal: {empirical_normal:.4f}")
    print(f"誤差: {abs(trans_matrix_repair[0,0] - empirical_normal):.4f}")
    
    if abs(trans_matrix_repair[0,0] - empirical_normal) < 0.05:
        print("✅ 修理アクションエンコーディング正常")
    else:
        print("❌ 修理アクションエンコーディングに問題")
        
        # デバッグ: stepメソッドで何が起こっているか確認
        print("\n🔍 デバッグ: stepメソッド内の処理確認")
        env.reset()
        env.equipment_conditions[0] = 0
        
        print(f"実行前 設備0状態: {env.equipment_conditions[0]}")
        print(f"使用アクション: {correct_repair_action}")
        print(f"デコード結果: {env._decode_action(correct_repair_action)}")
        
        # stepを実行してデバッグ情報出力
        result = env.step(correct_repair_action)
        print(f"実行後 設備0状態: {env.equipment_conditions[0]}")
    
    print("=" * 50)


if __name__ == "__main__":
    test_action_encoding()