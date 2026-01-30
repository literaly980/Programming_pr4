"""
Тестирование алгоритма расчета воды без GUI
Практическая работа №4
"""

def trap_water(elevation_data):
    """Алгоритм расчета объема воды"""
    if not elevation_data:
        return 0, {}
        
    # Создание полного ландшафта с пропущенными координатами
    min_x = min(x for x, h in elevation_data)
    max_x = max(x for x, h in elevation_data)
    
    # Создание словаря высот
    heights = {x: h for x, h in elevation_data}
    
    # Заполнение всех координат от min_x до max_x
    x_coords = list(range(min_x, max_x + 1))
    landscape = [heights.get(x, 0) for x in x_coords]
    
    # Алгоритм двух указателей для расчета воды
    left, right = 0, len(landscape) - 1
    left_max, right_max = landscape[left], landscape[right]
    water_volume = 0
    water_levels = [0] * len(landscape)
    
    while left < right:
        if landscape[left] < landscape[right]:
            left += 1
            left_max = max(left_max, landscape[left])
            water_at_left = max(0, left_max - landscape[left])
            water_volume += water_at_left
            water_levels[left] = water_at_left
        else:
            right -= 1
            right_max = max(right_max, landscape[right])
            water_at_right = max(0, right_max - landscape[right])
            water_volume += water_at_right
            water_levels[right] = water_at_right
            
    # Создание детальной информации
    water_details = {
        'landscape': landscape,
        'water_levels': water_levels,
        'x_coordinates': x_coords,
        'min_x': min_x,
        'max_x': max_x
    }
    
    return water_volume, water_details

def test_example():
    """Тестирование примера из задания"""
    print("=== Тестирование примера из задания ===")
    
    # Пример из задания
    example_data = [(-5,1), (-3,2), (-2,3), (-1,1), (1,2)]
    
    print(f"Входные данные: {example_data}")
    
    water_volume, water_details = trap_water(example_data)
    
    print(f"Ожидаемый результат: 4")
    print(f"Полученный результат: {water_volume}")
    print(f"Тест {'пройден' if water_volume == 4 else 'не пройден'}")
    
    # Детальная информация
    print("\nДетализация:")
    landscape = water_details['landscape']
    water_levels = water_details['water_levels']
    x_coords = water_details['x_coordinates']
    
    print("Координата | Высота | Вода")
    print("-" * 25)
    for x, h, w in zip(x_coords, landscape, water_levels):
        print(f"{x:10d} | {h:6d} | {w:4d}")
    
    print(f"\nОбщий объем воды: {water_volume}")
    
    return water_volume == 4

def test_additional_cases():
    """Тестирование дополнительных случаев"""
    print("\n=== Тестирование дополнительных случаев ===")
    
    test_cases = [
        # (данные, ожидаемый результат, описание)
        ([], 0, "Пустые данные"),
        ([(0,5)], 0, "Одна точка"),
        ([(0,3), (2,3)], 0, "Две точки одинаковой высоты"),
        ([(0,1), (1,3), (2,1)], 2, "Простая впадина"),
        ([(0,5), (1,1), (2,2), (3,1), (4,5)], 8, "Сложная впадина"),
        ([(0,0), (1,0), (2,0)], 0, "Все нулевые высоты"),
        ([(0,10), (1,0), (2,10)], 10, "Максимальная высота"),
        ([(-10,5), (-5,2), (0,8), (5,3), (10,6)], 14, "Разные координаты"),
    ]
    
    all_passed = True
    
    for i, (data, expected, description) in enumerate(test_cases, 1):
        print(f"\nТест {i}: {description}")
        print(f"Данные: {data}")
        
        water_volume, _ = trap_water(data)
        
        print(f"Ожидаемый результат: {expected}")
        print(f"Полученный результат: {water_volume}")
        
        passed = water_volume == expected
        print(f"Результат: {'✅ Пройден' if passed else '❌ Не пройден'}")
        
        if not passed:
            all_passed = False
    
    return all_passed

def main():
    """Главная функция тестирования"""
    print("Практическая работа №4: Тестирование алгоритма расчета воды")
    print("=" * 60)
    
    # Тестирование примера из задания
    example_passed = test_example()
    
    # Тестирование дополнительных случаев
    additional_passed = test_additional_cases()
    
    print("\n" + "=" * 60)
    print("ИТОГИ ТЕСТИРОВАНИЯ:")
    print(f"Пример из задания: {'✅ Пройден' if example_passed else '❌ Не пройден'}")
    print(f"Дополнительные тесты: {'✅ Пройдены' if additional_passed else '❌ Не пройдены'}")
    
    if example_passed and additional_passed:
        print("\n🎉 Все тесты пройдены! Алгоритм работает корректно.")
    else:
        print("\n⚠️ Некоторые тесты не пройдены. Проверьте алгоритм.")

if __name__ == "__main__":
    main()
