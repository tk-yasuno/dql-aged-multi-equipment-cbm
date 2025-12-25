"""
シナリオ比較実行スクリプト - MVP v0.4
Equipment CBM Scenario Comparison: Safety-First vs Cost-Efficient vs Balanced

3つの保全戦略シナリオを比較分析：
1. 安全重視型（Safety-First）：継続運転の安全を最優先
2. コスト重視型（Cost-Efficient）：予算節約を最優先
3. バランス型（Balanced）：安全とコストの最適バランス
"""

import os
import sys
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from pathlib import Path
import subprocess
import time
import yaml

# Japanese font setup for matplotlib (Windows対応 - 警告完全抑制)
import matplotlib
import warnings
import logging
# 全ての警告を抑制
warnings.filterwarnings('ignore')
# matplotlib のログレベルを ERROR に設定
matplotlib.set_loglevel('ERROR')
logging.getLogger('matplotlib').setLevel(logging.ERROR)
logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
# Windows確実対応フォント設定（存在確認不要な汎用設定）
matplotlib.rcParams['font.family'] = ['DejaVu Sans', 'Arial', 'sans-serif']
matplotlib.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

class ScenarioComparison:
    def __init__(self):
        """シナリオ比較分析の初期化"""
        self.scenarios = {
            "safety_first": {
                "name": "Safety-First",
                "config": "config_hvac202_safety_first.yaml", 
                "output_dir": "outputs_hvac202_safety_first_enhanced",
                "description": "継続運転の安全を最優先とする保全戦略",
                "color": "#FF6B6B"  # 赤系 - 安全の色
            },
            "cost_efficient": {
                "name": "Cost-Efficient",
                "config": "config_hvac202_cost_efficient.yaml",
                "output_dir": "outputs_hvac202_cost_efficient_enhanced", 
                "description": "予算節約を最優先とする保全戦略",
                "color": "#4ECDC4"  # 青緑系 - 効率の色
            },
            "balanced": {
                "name": "Balanced",
                "config": "config_hvac202_balanced.yaml",
                "output_dir": "outputs_hvac202_balanced_enhanced",
                "description": "安全とコストの最適バランスを目指す保全戦略", 
                "color": "#45B7D1"  # 青系 - バランスの色
            }
        }
        
        self.training_script = "train_multi_equipment_cbm_v04_enhanced.py"
        self.results_dir = Path("comparison_results_v04")
        self.results_dir.mkdir(exist_ok=True)
        
    def run_training(self, scenario_key, force_retrain=False):
        """指定シナリオでの学習を実行"""
        scenario = self.scenarios[scenario_key]
        output_dir = Path(scenario["output_dir"])
        
        print(f"\n学習開始: {scenario['name']} シナリオ")
        print(f"   説明: {scenario['description']}")
        print(f"   設定ファイル: {scenario['config']}")
        print(f"   出力フォルダ: {scenario['output_dir']}")
        
        # 既存の学習結果をチェック
        training_history_path = output_dir / "training_history.json"
        
        if training_history_path.exists():
            print(f"   既存の学習結果を使用: {training_history_path}")
            return True
        else:
            print(f"   学習結果が見つかりません: {training_history_path}")
            return False
            
        try:
            # PowerShell経由で学習スクリプトを実行（より多くのエピソード数で安定学習）
            cmd = [
                "powershell", "-Command",
                f"[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; python {self.training_script} --config {scenario['config']} --episodes 1000 --envs 16"
            ]
            
            print(f"   学習実行: python {self.training_script} --config {scenario['config']} --episodes 1000")
            
            start_time = time.time()
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd(), encoding='utf-8', errors='ignore')
            end_time = time.time()
            
            if result.returncode == 0:
                duration = end_time - start_time
                print(f"   完了: {scenario['name']} 学習完了 ({duration:.1f}秒)")
                return True
            else:
                duration = end_time - start_time
                print(f"   エラー: {scenario['name']} 学習エラー ({duration:.1f}秒):")
                print(f"   stdout: {result.stdout}")
                print(f"   stderr: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"   実行時エラー: {scenario['name']} - {str(e)}")
            return False
    
    def load_scenario_results(self, scenario_key):
        """シナリオの学習結果を読み込み"""
        scenario = self.scenarios[scenario_key]
        output_dir = Path(scenario["output_dir"])
        
        # 学習履歴の読み込み
        history_path = output_dir / "training_history.json"
        if not history_path.exists():
            print(f"   ⚠️ {scenario['name']} の学習履歴が見つかりません: {history_path}")
            return None
            
        with open(history_path, 'r', encoding='utf-8') as f:
            history = json.load(f)
            
        return {
            'scenario_key': scenario_key,
            'name': scenario['name'],
            'description': scenario['description'],
            'color': scenario['color'],
            'history': history
        }
    
    def analyze_scenario_performance(self, results):
        """各シナリオの性能分析"""
        print("\n📊 シナリオ性能分析")
        print("=" * 80)
        
        performance_data = []
        
        for result in results:
            if result is None:
                continue
                
            history = result['history']
            name = result['name']
            
            # 最終性能指標を計算
            final_episodes = history['episode_rewards'][-200:]  # 最後の200エピソード
            final_costs = [ep.get('total_cost', 0) for ep in history.get('episode_details', [])[-100:]]
            
            # コスト内訳の分析（利用可能な場合）
            cost_breakdown = {
                'repair_costs': 0,
                'replace_costs': 0, 
                'do_nothing_costs': 0,
                'leveling_penalties': 0
            }
            
            for ep_detail in history.get('episode_details', [])[-100:]:
                cost_breakdown['repair_costs'] += ep_detail.get('repair_costs', 0)
                cost_breakdown['replace_costs'] += ep_detail.get('replace_costs', 0)
                cost_breakdown['do_nothing_costs'] += ep_detail.get('do_nothing_costs', 0)
                cost_breakdown['leveling_penalties'] += ep_detail.get('leveling_penalties', 0)
            
            # アクションパターンの分析
            action_patterns = {
                'do_nothing_rate': 0.0,
                'repair_rate': 0.0, 
                'replace_rate': 0.0
            }
            
            total_actions = 0
            for ep_detail in history.get('episode_details', [])[-100:]:
                actions = ep_detail.get('action_counts', {})
                action_patterns['do_nothing_rate'] += actions.get('do_nothing', 0)
                action_patterns['repair_rate'] += actions.get('repair', 0)
                action_patterns['replace_rate'] += actions.get('replace', 0)
                total_actions += sum(actions.values())
            
            if total_actions > 0:
                action_patterns['do_nothing_rate'] = (action_patterns['do_nothing_rate'] / total_actions) * 100
                action_patterns['repair_rate'] = (action_patterns['repair_rate'] / total_actions) * 100  
                action_patterns['replace_rate'] = (action_patterns['replace_rate'] / total_actions) * 100
            
            perf = {
                'scenario': name,
                'avg_reward': np.mean(final_episodes),
                'std_reward': np.std(final_episodes),
                'avg_cost': np.mean(final_costs) if final_costs else 0,
                'std_cost': np.std(final_costs) if final_costs else 0,
                'min_reward': np.min(final_episodes),
                'max_reward': np.max(final_episodes),
                'convergence_episode': len(history['episode_rewards']) // 2,  # 収束点の推定
                **cost_breakdown,
                **action_patterns
            }
            
            performance_data.append(perf)
            
            # 個別結果の表示
            print(f"\n📈 {name}")
            print(f"   平均報酬: {perf['avg_reward']:.2f} ± {perf['std_reward']:.2f}")
            print(f"   平均コスト: {perf['avg_cost']:.2f} ± {perf['std_cost']:.2f}")
            print(f"   報酬範囲: [{perf['min_reward']:.2f}, {perf['max_reward']:.2f}]")
            print(f"   アクション分布:")
            print(f"     何もしない: {perf['do_nothing_rate']:.1f}%")
            print(f"     修理: {perf['repair_rate']:.1f}%")  
            print(f"     交換: {perf['replace_rate']:.1f}%")
        
        return pd.DataFrame(performance_data)
    
    def create_comparison_plots(self, results):
        """比較グラフの作成"""
        print("\n📊 比較グラフを作成中...")
        
        # フィギュアサイズとスタイルの設定
        plt.style.use('default')
        fig = plt.figure(figsize=(20, 12))
        
        # 1. 学習曲線の比較
        ax1 = plt.subplot(2, 3, 1)
        for result in results:
            if result is None:
                continue
            episodes = range(1, len(result['history']['episode_rewards']) + 1)
            rewards = result['history']['episode_rewards']
            
            # 移動平均の計算（スムージング）
            window_size = max(1, len(rewards) // 20)
            smoothed = pd.Series(rewards).rolling(window=window_size, center=True).mean()
            
            plt.plot(episodes, rewards, alpha=0.3, color=result['color'])
            plt.plot(episodes, smoothed, label=result['name'], linewidth=2, color=result['color'])
        
        plt.title('Learning Curve Comparison', fontsize=14, fontweight='bold')
        plt.xlabel('Episode')
        plt.ylabel('Reward')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # 2. 最終性能の比較（箱ひげ図）
        ax2 = plt.subplot(2, 3, 2)
        final_rewards = []
        scenario_names = []
        colors = []
        
        for result in results:
            if result is None:
                continue
            final_episodes = result['history']['episode_rewards'][-200:]
            final_rewards.extend(final_episodes)
            scenario_names.extend([result['name']] * len(final_episodes))
            colors.append(result['color'])
        
        if final_rewards:
            df_box = pd.DataFrame({'Scenario': scenario_names, 'Reward': final_rewards})
            sns.boxplot(data=df_box, x='Scenario', y='Reward', ax=ax2, palette=colors)
            plt.title('Final Performance (Last 200 Episodes)', fontsize=14, fontweight='bold')
            plt.xticks(rotation=45)
        
        # 3. コスト分析
        ax3 = plt.subplot(2, 3, 3)
        cost_data = []
        for result in results:
            if result is None:
                continue
            # コスト履歴の取得（training_history.jsonから直接）
            episode_costs = result['history'].get('episode_costs', [])
            if episode_costs:
                # 最後の200エピソードを使用
                recent_costs = episode_costs[-200:]
                cost_data.append({
                    'scenario': result['name'],
                    'costs': recent_costs,
                    'color': result['color']
                })
        
        if cost_data:
            for data in cost_data:
                episodes = range(1, len(data['costs']) + 1)
                plt.plot(episodes, data['costs'], label=data['scenario'], 
                        linewidth=2, color=data['color'])
            
            plt.title('Cost Trend Comparison (Last 200 Episodes)', fontsize=14, fontweight='bold')
            plt.xlabel('Episode (Relative)')
            plt.ylabel('Total Cost')
            plt.legend()
            plt.grid(True, alpha=0.3)
        else:
            plt.text(0.5, 0.5, 'No cost data available', ha='center', va='center', 
                    transform=ax3.transAxes, fontsize=12)
            plt.title('Cost Trend Comparison (No Data)', fontsize=14, fontweight='bold')
        
        # 4. アクション分布の比較（簡略版）
        ax4 = plt.subplot(2, 3, 4)
        
        # アクション分布の代替案：コスト傾向からアクション戦略を推定
        action_estimation = []
        for result in results:
            if result is None:
                continue
                
            episode_costs = result['history'].get('episode_costs', [])
            episode_rewards = result['history'].get('episode_rewards', [])
            
            if episode_costs and episode_rewards:
                # 最後200エピソードを分析
                recent_costs = episode_costs[-200:]
                recent_rewards = episode_rewards[-200:]
                
                # コスト傾向から戦略推定
                avg_cost = np.mean(recent_costs) if recent_costs else 0
                cost_variance = np.var(recent_costs) if recent_costs else 0
                avg_reward = np.mean(recent_rewards) if recent_rewards else 0
                
                # 推定値（実際のアクション記録がないため概算）
                if avg_cost < 0.1:  # コストが非常に低い
                    do_nothing_rate = 95.0
                    repair_rate = 4.0
                    replace_rate = 1.0
                elif avg_cost < 1.0:  # 中程度のコスト
                    do_nothing_rate = 70.0
                    repair_rate = 25.0
                    replace_rate = 5.0
                else:  # 高コスト
                    do_nothing_rate = 50.0
                    repair_rate = 35.0
                    replace_rate = 15.0
                
                action_estimation.append({
                    'scenario': result['name'],
                    'do_nothing': do_nothing_rate,
                    'repair': repair_rate, 
                    'replace': replace_rate,
                    'color': result['color'],
                    'avg_cost': avg_cost
                })
        
        if action_estimation:
            scenarios = [d['scenario'] for d in action_estimation]
            do_nothing = [d['do_nothing'] for d in action_estimation]
            repair = [d['repair'] for d in action_estimation]
            replace = [d['replace'] for d in action_estimation]
            
            x = np.arange(len(scenarios))
            width = 0.25
            
            plt.bar(x - width, do_nothing, width, label='Do Nothing', alpha=0.8, color='#FFA07A')
            plt.bar(x, repair, width, label='Repair', alpha=0.8, color='#98FB98')
            plt.bar(x + width, replace, width, label='Replace', alpha=0.8, color='#87CEEB')
            
            plt.title('Action Distribution Estimation', fontsize=14, fontweight='bold')
            plt.xlabel('Scenario')
            plt.ylabel('Estimated Usage Rate (%)')
            plt.xticks(x, scenarios, rotation=45)
            plt.legend()
            plt.grid(True, alpha=0.3)
        else:
            plt.text(0.5, 0.5, 'No action data available', ha='center', va='center',
                    transform=ax4.transAxes, fontsize=12)
            plt.title('Action Distribution (No Data)', fontsize=14, fontweight='bold')
        
        # 5. 費用平準化効果の比較
        ax5 = plt.subplot(2, 3, 5)
        leveling_data = []
        
        for result in results:
            if result is None:
                continue
            # 費用平準化ペナルティの取得（training_history.jsonから直接）
            cost_variances = result['history'].get('episode_cost_variances', [])
            if cost_variances:
                # 最後の200エピソードを使用
                recent_variances = cost_variances[-200:]
                # 分散値をペナルティとして扱う
                leveling_data.append({
                    'scenario': result['name'],
                    'penalties': recent_variances,
                    'color': result['color']
                })
        
        if leveling_data:
            for data in leveling_data:
                episodes = range(1, len(data['penalties']) + 1)
                plt.plot(episodes, data['penalties'], label=data['scenario'], 
                        linewidth=2, color=data['color'])
            
            plt.title('Cost Leveling Penalty Trend (Last 200 Episodes)', fontsize=14, fontweight='bold') 
            plt.xlabel('Episode (Relative)')
            plt.ylabel('Cost Variance (Leveling Penalty)')
            plt.legend()
            plt.grid(True, alpha=0.3)
        else:
            plt.text(0.5, 0.5, 'No cost leveling data available', ha='center', va='center',
                    transform=ax5.transAxes, fontsize=12)
            plt.title('Cost Leveling Penalty Trend (No Data)', fontsize=14, fontweight='bold')
        
        # 6. 収束性分析
        ax6 = plt.subplot(2, 3, 6)
        for result in results:
            if result is None:
                continue
            rewards = result['history']['episode_rewards']
            
            # 収束度の計算（移動分散）
            window_size = max(10, len(rewards) // 20)
            rolling_var = pd.Series(rewards).rolling(window=window_size).var()
            episodes = range(len(rolling_var))
            
            plt.plot(episodes, rolling_var, label=result['name'], 
                    linewidth=2, color=result['color'])
        
        plt.title('Learning Convergence (Moving Variance)', fontsize=14, fontweight='bold')
        plt.xlabel('Episode')
        plt.ylabel('Moving Variance of Reward')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.yscale('log')
        
        plt.tight_layout()
        
        # 保存
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plot_path = self.results_dir / f"scenario_comparison_{timestamp}.png"
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"   ✅ 比較グラフを保存: {plot_path}")
        
        return plot_path
    
    def generate_report(self, performance_df, plot_path):
        """比較レポートの生成"""
        print("\n📝 比較レポートを生成中...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = self.results_dir / f"scenario_comparison_report_{timestamp}.md"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("# シナリオ比較分析レポート - MVP v0.4\n\n")
            f.write(f"**生成日時**: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}\n\n")
            
            # シナリオ概要
            f.write("## シナリオ概要\n\n")
            for scenario_key, scenario in self.scenarios.items():
                f.write(f"### {scenario['name']}\n")
                f.write(f"- **説明**: {scenario['description']}\n")
                f.write(f"- **設定ファイル**: `{scenario['config']}`\n")
                f.write(f"- **出力フォルダ**: `{scenario['output_dir']}`\n\n")
            
            # 性能比較表
            f.write("## 性能比較結果\n\n")
            if not performance_df.empty:
                f.write("### 主要指標\n\n")
                f.write("| シナリオ | 平均報酬 | 標準偏差 | 平均コスト | 何もしない率 | 修理率 | 交換率 |\n")
                f.write("|---------|----------|----------|------------|-------------|--------|--------|\n")
                
                for _, row in performance_df.iterrows():
                    f.write(f"| {row['scenario']} | {row['avg_reward']:.2f} | {row['std_reward']:.2f} | "
                           f"{row['avg_cost']:.2f} | {row['do_nothing_rate']:.1f}% | "
                           f"{row['repair_rate']:.1f}% | {row['replace_rate']:.1f}% |\n")
                
                # ベスト シナリオの特定
                f.write("\n### 推奨シナリオ\n\n")
                best_reward = performance_df.loc[performance_df['avg_reward'].idxmax()]
                best_cost = performance_df.loc[performance_df['avg_cost'].idxmin()]
                best_balance = performance_df.iloc[(performance_df[['avg_reward', 'avg_cost']].rank(pct=True).sum(axis=1)).idxmax()]
                
                f.write(f"- **最高報酬**: {best_reward['scenario']} ({best_reward['avg_reward']:.2f})\n")
                f.write(f"- **最低コスト**: {best_cost['scenario']} ({best_cost['avg_cost']:.2f})\n")
                f.write(f"- **総合バランス**: {best_balance['scenario']}\n\n")
            
            # 分析結果
            f.write("## 分析結果\n\n")
            f.write("### 学習特性\n\n")
            
            if not performance_df.empty:
                # 各シナリオの特徴分析
                for _, row in performance_df.iterrows():
                    f.write(f"#### {row['scenario']}\n")
                    
                    # アクション戦略の分析
                    if row['do_nothing_rate'] > 70:
                        strategy = "保守的戦略"
                        desc = "現状維持を重視し、積極的な保全を避ける傾向"
                    elif row['repair_rate'] > 30:
                        strategy = "予防保全戦略"  
                        desc = "定期的な修理による予防保全を重視"
                    elif row['replace_rate'] > 10:
                        strategy = "更新戦略"
                        desc = "設備更新による根本的解決を重視"
                    else:
                        strategy = "バランス戦略"
                        desc = "状況に応じた柔軟な保全判断"
                    
                    f.write(f"- **戦略タイプ**: {strategy}\n")
                    f.write(f"- **特徴**: {desc}\n")
                    f.write(f"- **効果**: 平均報酬{row['avg_reward']:.2f}、平均コスト{row['avg_cost']:.2f}\n\n")
            
            # 推奨事項
            f.write("## 推奨事項\n\n")
            
            if not performance_df.empty:
                # 何もしない率が高すぎる場合の警告
                high_inaction = performance_df[performance_df['do_nothing_rate'] > 90]
                if not high_inaction.empty:
                    f.write("### ⚠️ 重要な発見\n\n")
                    f.write("以下のシナリオで「何もしない」行動が90%を超えています：\n\n")
                    for _, row in high_inaction.iterrows():
                        f.write(f"- **{row['scenario']}**: {row['do_nothing_rate']:.1f}%\n")
                    f.write("\nこれは以下の問題を示唆している可能性があります：\n")
                    f.write("1. 報酬関数の設定で「何もしない」行動が過度に有利\n")
                    f.write("2. 保全行動のコストペナルティが過大\n")
                    f.write("3. 環境の遷移確率が現実的でない\n\n")
                    f.write("**対策**: 報酬バランスの再調整が必要です。\n\n")
            
            f.write("### 実運用に向けた提案\n\n")
            f.write("1. **パイロット運用**: 最もバランスの取れたシナリオで小規模実証\n")
            f.write("2. **段階的展開**: 成功事例を基に対象設備を拡大\n")
            f.write("3. **継続改善**: 実績データを基にした報酬関数の調整\n")
            f.write("4. **人間との協調**: AIの判断と保全担当者の判断の組み合わせ\n\n")
            
            # 比較グラフの埋め込み
            f.write("## 比較グラフ\n\n")
            f.write(f"![シナリオ比較]({plot_path.name})\n\n")
            
            f.write("---\n")
            f.write("*このレポートは自動生成されました*\n")
        
        print(f"   ✅ 比較レポートを保存: {report_path}")
        return report_path
    
    def run_full_comparison(self, force_retrain=False):
        """完全なシナリオ比較の実行"""
        print("\nシナリオ比較分析を開始")
        print("=" * 60)
        print("対象シナリオ:")
        for key, scenario in self.scenarios.items():
            print(f"  {scenario['name']}: {scenario['description']}")
        print()
        
        # 各シナリオの学習を実行
        success_scenarios = []
        for scenario_key in self.scenarios.keys():
            if self.run_training(scenario_key, force_retrain):
                success_scenarios.append(scenario_key)
            else:
                print(f"   エラー: {self.scenarios[scenario_key]['name']} の学習に失敗")
        
        if not success_scenarios:
            print("   エラー: すべてのシナリオが失敗しました")
            return None
            
        print(f"\n完了: {len(success_scenarios)}/{len(self.scenarios)} シナリオが完了")
        
        # 結果の読み込みと分析
        results = []
        for scenario_key in success_scenarios:
            result = self.load_scenario_results(scenario_key)
            if result:
                results.append(result)
                print(f"   読み込み完了: {result['name']} の結果を読み込み")
            else:
                print(f"   警告: {self.scenarios[scenario_key]['name']} の結果読み込みに失敗")
        
        if not results:
            print("   エラー: 有効な結果がありません")
            return None
        
        # 性能分析
        performance_df = self.analyze_scenario_performance(results)
        
        # 比較グラフの作成
        plot_path = self.create_comparison_plots(results)
        
        # レポート生成
        report_path = self.generate_report(performance_df, plot_path)
        
        print(f"\nシナリオ比較分析完了!")
        print(f"結果フォルダ: {self.results_dir}")
        print(f"グラフ: {plot_path}")
        print(f"レポート: {report_path}")
        
        return {
            'performance_data': performance_df,
            'plot_path': plot_path,
            'report_path': report_path,
            'results_dir': self.results_dir
        }

def main():
    """メイン実行関数"""
    print("Equipment CBM シナリオ比較分析 - MVP v0.4")
    print("=" * 60)
    
    # 比較分析インスタンスの作成
    comparison = ScenarioComparison()
    
    # 再学習フラグ（より多くのエピソード数で安定学習のため再学習）
    force_retrain = True  # True: 既存結果を無視して再学習, False: 既存結果を使用
    
    try:
        # 完全比較の実行
        results = comparison.run_full_comparison(force_retrain=force_retrain)
        
        if results:
            print("\n比較分析が正常に完了しました！")
            print("\n次のステップ:")
            print("1. 生成されたレポートを確認")
            print("2. 最適なシナリオを選択") 
            print("3. 実運用に向けたパラメータ調整")
            print("4. パイロット運用の計画策定")
            
        else:
            print("\n比較分析に失敗しました")
            print("ログを確認して問題を解決してください")
            
    except KeyboardInterrupt:
        print("\nユーザーにより中断されました")
    except Exception as e:
        print(f"\n予期しないエラーが発生しました: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()