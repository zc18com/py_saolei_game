from features.achievement import AchievementManager, AchievementCategory, AchievementType, AchievementReward


def test_achievement_system():
    print("测试成就系统...")
    
    manager = AchievementManager()
    
    print(f"\n总成就数量: {len(manager.get_all_achievements())}")
    print(f"已解锁成就数量: {len(manager.get_unlocked_achievements())}")
    print(f"未解锁成就数量: {len(manager.get_locked_achievements())}")
    print(f"完成度: {manager.get_completion_percentage():.1f}%")
    print(f"获得技能点总数: {manager.get_total_skill_points_earned()}")
    
    print("\n按类别分类的成就:")
    for category in AchievementCategory:
        achievements = manager.get_achievements_by_category(category)
        print(f"{category.value}: {len(achievements)} 个成就")
    
    print("\n测试游戏完成检查...")
    unlocked = manager.check_game_completion(
        won=True,
        difficulty="easy",
        mode="classic",
        time_elapsed=25.0,
        flags_used=0
    )
    
    if unlocked:
        print(f"解锁了 {len(unlocked)} 个成就:")
        for achievement in unlocked:
            print(f"  - {achievement.name}: {achievement.description}")
            print(f"    奖励: {achievement.reward.skill_points} 技能点")
    else:
        print("没有解锁新成就")
    
    print(f"\n更新后的完成度: {manager.get_completion_percentage():.1f}%")
    print(f"更新后获得技能点总数: {manager.get_total_skill_points_earned()}")
    
    print("\n测试特殊方块使用...")
    achievement = manager.check_special_cell_usage("safe_zone")
    if achievement:
        print(f"解锁成就: {achievement.name}")
    
    print("\n测试每日挑战连续...")
    unlocked = manager.check_daily_challenge_streak(7)
    if unlocked:
        print(f"解锁了 {len(unlocked)} 个成就:")
        for achievement in unlocked:
            print(f"  - {achievement.name}: {achievement.description}")
    
    print("\n测试生存模式地雷...")
    unlocked = manager.check_survival_mines(15)
    if unlocked:
        print(f"解锁了 {len(unlocked)} 个成就:")
        for achievement in unlocked:
            print(f"  - {achievement.name}: {achievement.description}")
    
    print("\n成就系统测试完成!")


if __name__ == "__main__":
    test_achievement_system()
