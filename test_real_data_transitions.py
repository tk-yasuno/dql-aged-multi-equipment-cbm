#!/usr/bin/env python3
"""
実データベース状態遷移行列のテストスクリプト
Base_equipment-cbm-mvpベースコード実装を検証
"""

import sys
sys.path.append('.')

from data_preprocessor import CBMDataPreprocessor
import yaml
import numpy as np
from cbm_environment_v04 import MultiEquipmentCBMEnvironment

def test_real_data_transitions():
    """実データベースの状態遷移行列読み込みテスト"""
    
    print("🧪 実データベース状態遷移行列テスト開始")
    print("=" * 60)
    
    # 1. データプロセッサのテスト
    print("\n1️⃣ データプロセッサー初期化テスト")
    try:
        data_processor = CBMDataPreprocessor()
        print("✅ CBMDataPreprocessor 初期化成功")
    except Exception as e:
        print(f"❌ データプロセッサー初期化失敗: {e}")
        return
    
    # 2. 実データベース遷移行列読み込みテスト
    print("\n2️⃣ 実データベース遷移行列読み込みテスト")
    try:
        real_transitions = data_processor.load_real_data_transitions()
        print(f"✅ 遷移行列読み込み成功: {len(real_transitions)} 設備分")
        
        for eq_id, data in real_transitions.items():
            print(f"   📊 設備ID {eq_id}: {data['name']} (年数: {data['age']}年)")
            
            # 各アクションの遷移行列を確認
            for action in ['do_nothing', 'repair', 'replace']:
                if action in data:
                    matrix = data[action]
                    print(f"      {action}: Normal→Normal {matrix[0,0]:.3f}, Normal→Anomalous {matrix[0,1]:.3f}")
                    
    except Exception as e:
        print(f"❌ 遷移行列読み込み失敗: {e}")
        return
        
    # 3. 環境での実データベース使用テスト
    print("\n3️⃣ 環境での実データベース使用テスト")
    try:
        # 設定ファイル読み込み
        config_path = "config_hvac202_v04.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        print(f"✅ 設定ファイル読み込み: {config_path}")
        print(f"   use_real_data_transitions: {config['environment'].get('use_real_data_transitions', False)}")
        
        # 環境初期化 (設定ファイルのパスを渡す)
        env = MultiEquipmentCBMEnvironment(config_path)
        print("✅ 環境初期化成功")
        print(f"   実データベース使用: {env.use_real_data_transitions}")
        print(f"   実データ遷移行列: {'読み込み済み' if env.real_transitions else '未読み込み'}")
        
        # 簡単なステップ実行テスト
        state = env.reset()
        print(f"✅ 環境リセット成功 - 初期状態サイズ: {len(state)}")
        
        # ランダムアクション実行
        action = env.action_space.sample()
        result = env.step(action)
        
        # Gymバージョンに応じて戻り値を処理
        if len(result) == 5:  # 新しいGym (truncated追加)
            next_state, reward, done, truncated, info = result
        else:  # 古いGym
            next_state, reward, done, info = result
            
        print(f"✅ ステップ実行成功 - 報酬: {reward:.2f}")
        
        if 'transition_info' in info:
            print(f"   遷移情報: {info['transition_info']}")
            
    except Exception as e:
        print(f"❌ 環境テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "=" * 60)
    print("🎉 全テスト完了！ベースコード準拠の実データベース状態遷移行列実装成功")
    

if __name__ == "__main__":
    test_real_data_transitions()