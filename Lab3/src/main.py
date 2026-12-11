
from abc import ABC, abstractmethod
from copy import deepcopy
from dataclasses import dataclass, field
from enum import Enum
import random


# 1. SINGLETON: единый источник случайных чисел
class Dice:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._random = random.Random()
        return cls._instance

    def reseed(self, seed):
        self._random.seed(seed)

    def next_seed(self):
        return self._random.randrange(1_000_000)

    def roll(self, low, high):
        return self._random.randint(low, high)

    def chance(self, probability):
        return self._random.random() < probability

    def pick(self, values):
        return self._random.choice(values)


# 2. PROTOTYPE: предметы создаются копированием образцов из каталога
@dataclass
class Item:
    code: str
    name: str
    price: int
    enchantments: list = field(default_factory=list)

    def clone(self):
        # Глубокая копия отделяет вложенный список от оригинала.
        return deepcopy(self)

    def description(self):
        return self.name


@dataclass
class Relic(Item):
    power: int = 0
    critical_chance: float = 0.0

    def description(self):
        return f"сила {self.power}, шанс особого эффекта {int(self.critical_chance * 100)}%"


@dataclass
class Armor(Item):
    defense: float = 0.0

    def description(self):
        return f"защита {int(self.defense * 100)}%"


class ItemCatalog:
    def __init__(self):
        self.prototypes = {}

    def register(self, item):
        self.prototypes[item.code] = item

    def create(self, code):
        if code not in self.prototypes:
            raise ValueError(f"Предмет '{code}' не найден")
        return self.prototypes[code].clone()


def create_catalog():
    catalog = ItemCatalog()

    # Стартовые предметы
    catalog.register(Relic("scout_relic", "Фокус следопыта", 20, power=12, critical_chance=0.30))
    catalog.register(Relic("scholar_relic", "Исследовательский фокус", 20, power=14, critical_chance=0.20))
    catalog.register(Relic("guardian_relic", "Фокус хранителя", 20, power=13, critical_chance=0.10))
    catalog.register(Armor("scout_cloak", "Лёгкая накидка", 30, defense=0.20))
    catalog.register(Armor("scholar_robe", "Защитная мантия", 15, defense=0.10))
    catalog.register(Armor("guardian_armor", "Крепкая броня", 40, defense=0.30))

    # Товары торговца
    catalog.register(Relic("advanced_relic", "Усиленный фокус", 90, power=20, critical_chance=0.25))
    catalog.register(Armor("reinforced_armor", "Усиленная броня", 120, defense=0.40))

    # Добыча из локаций
    catalog.register(Relic("forest_relic", "Реликвия лесного света", 50, power=16, critical_chance=0.25))
    catalog.register(Armor("crypt_armor", "Защита хранителя склепа", 160, defense=0.45))
    catalog.register(Relic("dragon_relic", "Древняя реликвия", 500, power=30, critical_chance=0.35))
    catalog.register(Armor("dragon_armor", "Драконья чешуя", 500, defense=0.55))

    return catalog


# 3. ABSTRACT FACTORY: фабрики создают семейства связанных предметов
class StarterKitFactory(ABC):
    @abstractmethod
    def create_relic(self):
        pass

    @abstractmethod
    def create_armor(self):
        pass


class ScoutKitFactory(StarterKitFactory):
    def __init__(self, catalog):
        self.catalog = catalog

    def create_relic(self):
        return self.catalog.create("scout_relic")

    def create_armor(self):
        return self.catalog.create("scout_cloak")


class ScholarKitFactory(StarterKitFactory):
    def __init__(self, catalog):
        self.catalog = catalog

    def create_relic(self):
        return self.catalog.create("scholar_relic")

    def create_armor(self):
        return self.catalog.create("scholar_robe")


class GuardianKitFactory(StarterKitFactory):
    def __init__(self, catalog):
        self.catalog = catalog

    def create_relic(self):
        return self.catalog.create("guardian_relic")

    def create_armor(self):
        return self.catalog.create("guardian_armor")


class HeroClass(Enum):
    SCOUT = ("Следопыт", ScoutKitFactory, 100)
    SCHOLAR = ("Учёный", ScholarKitFactory, 90)
    GUARDIAN = ("Хранитель", GuardianKitFactory, 120)

    @property
    def title(self):
        return self.value[0]

    @property
    def base_health(self):
        return self.value[2]

    def create_factory(self, catalog):
        return self.value[1](catalog)


@dataclass
class Hit:
    damage: int
    critical: bool = False


class Combatant(ABC):
    @abstractmethod
    def roll_damage(self):
        pass

    @abstractmethod
    def receive_hit(self, damage):
        pass

    @abstractmethod
    def is_alive(self):
        pass


# 4. BUILDER: пошаговое создание героя с проверкой параметров
class Hero(Combatant):
    EXPERIENCE_PER_LEVEL = 100

    def __init__(self, builder):
        self.name = builder.name
        self.hero_class = builder.hero_class
        self.relic = builder.relic
        self.armor = builder.armor
        self.level = builder.level
        self.experience = 0
        self.gold = builder.gold
        self.max_health = self.hero_class.base_health
        self.health = self.max_health
        self.potions = 2
        self.inventory = []
        self.completed_locations = set()

    class Builder:
        def __init__(self):
            self.name = None
            self.hero_class = None
            self.relic = None
            self.armor = None
            self.level = 1
            self.gold = 50

        def set_name(self, name):
            self.name = name.strip()
            return self

        def set_class(self, hero_class):
            self.hero_class = hero_class
            return self

        def set_starter_kit(self, factory):
            self.relic = factory.create_relic()
            self.armor = factory.create_armor()
            return self

        def set_level(self, level):
            self.level = level
            return self

        def set_gold(self, gold):
            self.gold = gold
            return self

        def build(self):
            if not self.name:
                raise ValueError("Не указано имя героя")
            if len(self.name) > 20:
                raise ValueError("Имя не должно быть длиннее 20 символов")
            if self.hero_class is None:
                raise ValueError("Не выбран класс героя")
            if self.relic is None or self.armor is None:
                raise ValueError("Не выбрано стартовое снаряжение")
            if self.level < 1 or self.gold < 0:
                raise ValueError("Некорректные характеристики героя")
            return Hero(self)

    @property
    def attack(self):
        return self.relic.power + (self.level - 1) * 3

    @property
    def defense(self):
        return self.armor.defense

    def roll_damage(self):
        dice = Dice()
        damage = dice.roll(max(1, self.attack - 2), self.attack + 2)
        critical = dice.chance(self.relic.critical_chance)
        if critical:
            damage = int(damage * 1.7)
        return Hit(damage, critical)

    def receive_hit(self, damage):
        actual = max(1, int(damage * (1 - self.defense)))
        self.health = max(0, self.health - actual)
        return actual

    def is_alive(self):
        return self.health > 0

    def heal(self, amount):
        old = self.health
        self.health = min(self.max_health, self.health + amount)
        return self.health - old

    def restore_health(self):
        self.health = self.max_health

    def add_experience(self, amount):
        self.experience += amount
        print(f"Получено опыта: {amount}.")

        while self.experience >= self.level * self.EXPERIENCE_PER_LEVEL:
            self.experience -= self.level * self.EXPERIENCE_PER_LEVEL
            self.level += 1
            self.max_health += 15
            self.health = self.max_health
            print(f"Новый уровень: {self.level}! Здоровье увеличено.")

    def show_info(self):
        print("\n========== ПЕРСОНАЖ ==========")
        print(f"Имя: {self.name} | Класс: {self.hero_class.title}")
        print(f"Уровень: {self.level} | Опыт: {self.experience}/{self.level * self.EXPERIENCE_PER_LEVEL}")
        print(f"Здоровье: {self.health}/{self.max_health}")
        print(f"Сила: {self.attack} | Защита: {int(self.defense * 100)}%")
        print(f"Золото: {self.gold} | Зелья: {self.potions}")
        print(f"Реликвия: {self.relic.name} | Броня: {self.armor.name}")
        print("Рюкзак:")

        if not self.inventory:
            print("  пуст")
        else:
            for i, item in enumerate(self.inventory, 1):
                print(f"  {i}. {item.name} ({item.description()})")

        print("==============================")


# Противники и боевая система
class Enemy(Combatant):
    def __init__(self, name, health, min_damage, max_damage, experience, gold, loot_codes):
        self.name = name
        self.max_health = health
        self.health = health
        self.min_damage = min_damage
        self.max_damage = max_damage
        self.experience_reward = experience
        self.gold_reward = gold
        self.loot_codes = loot_codes

    def roll_damage(self):
        return Hit(Dice().roll(self.min_damage, self.max_damage))

    def receive_hit(self, damage):
        self.health = max(0, self.health - damage)
        return damage

    def is_alive(self):
        return self.health > 0


class Battle:
    def run(self, hero, enemy):
        print(f"\nНа пути появляется противник: {enemy.name}!")
        defending = False
        round_number = 0

        while hero.is_alive() and enemy.is_alive():
            round_number += 1
            print(f"\nРаунд {round_number}: {hero.name} — {hero.health}/{hero.max_health} HP; "
                  f"{enemy.name} — {enemy.health}/{enemy.max_health} HP")
            print("1. Атаковать")
            print("2. Защититься")
            print("3. Использовать зелье")
            action = read_choice("Ваше действие: ", {"1", "2", "3"})

            if action == "1":
                hit = hero.roll_damage()
                enemy.receive_hit(hit.damage)
                print(f"Вы нанесли {hit.damage} урона." +
                      (" Особый удар!" if hit.critical else ""))
            elif action == "2":
                defending = True
                print("Вы приготовились защищаться.")
            elif hero.potions > 0:
                hero.potions -= 1
                print(f"Восстановлено здоровья: {hero.heal(30)}.")
            else:
                print("Зелий больше нет. Ход пропущен.")

            if enemy.is_alive():
                hit = enemy.roll_damage()
                incoming = hit.damage // 2 if defending else hit.damage
                defending = False
                print(f"{enemy.name} нанёс {hero.receive_hit(incoming)} урона.")

        if hero.is_alive():
            print(f"Победа! {enemy.name} повержен.")
            return True

        print("Поражение. Вас возвращают в лагерь, здоровье частично восстановлено.")
        hero.health = max(1, hero.max_health // 2)
        hero.gold //= 2
        print("Вы потеряли половину золота.")
        return False


# 5. FACTORY METHOD: каждая локация создаёт своего противника
class Location(ABC):
    code = "unknown"
    title = "Неизвестная локация"

    def __init__(self, catalog):
        self.catalog = catalog

    @abstractmethod
    def create_enemy(self, hero):
        pass

    @abstractmethod
    def loot_table(self):
        pass

    def explore(self, hero):
        dice = Dice()
        seed = dice.next_seed()
        dice.reseed(seed)
        print(f"\n=== Экспедиция: {self.title} ===")
        hero.restore_health()

        enemy = self.create_enemy(hero)
        if not Battle().run(hero, enemy):
            return False

        hero.completed_locations.add(self.code)
        hero.add_experience(enemy.experience_reward)

        gold = dice.roll(max(1, enemy.gold_reward // 2), enemy.gold_reward)
        hero.gold += gold
        print(f"Получено золота: {gold}.")

        if self.loot_table() and dice.chance(0.65):
            item = self.catalog.create(dice.pick(self.loot_table()))
            print(f"Найдена добыча: {item.name} ({item.description()}).")
            hero.inventory.append(item)
        else:
            print("Ценной добычи не найдено.")

        return True


class ForestLocation(Location):
    code = "forest"
    title = "Мистический лес"

    def create_enemy(self, hero):
        return Enemy("Лесной дух", 45 + hero.level * 5, 5, 8 + hero.level,
                     45, 35, ["forest_relic"])

    def loot_table(self):
        return ["forest_relic"]


class CryptLocation(Location):
    code = "crypt"
    title = "Заброшенный склеп"

    def create_enemy(self, hero):
        return Enemy("Страж склепа", 75 + hero.level * 7, 8, 12 + hero.level,
                     75, 65, ["crypt_armor"])

    def loot_table(self):
        return ["crypt_armor"]


class DragonLairLocation(Location):
    code = "dragon"
    title = "Логово древнего дракона"

    def create_enemy(self, hero):
        return Enemy("Древний дракон", 150 + hero.level * 10, 12, 18 + hero.level,
                     200, 200, ["dragon_relic", "dragon_armor"])

    def loot_table(self):
        return ["dragon_relic", "dragon_armor"]


# Управление экипировкой
def equip_item(hero, item):
    if isinstance(item, Relic):
        if item.power > hero.relic.power:
            hero.inventory.append(hero.relic)
            hero.relic = item
            print(f"Экипирована реликвия: {item.name}.")
            return True

        print("Эта реликвия слабее текущей.")
        return False

    if isinstance(item, Armor):
        if item.defense > hero.armor.defense:
            hero.inventory.append(hero.armor)
            hero.armor = item
            print(f"Экипирована броня: {item.name}.")
            return True

        print("Эта броня слабее текущей.")
        return False

    return False


def manage_equipment(hero):
    if not hero.inventory:
        print("Рюкзак пуст.")
        return

    for i, item in enumerate(hero.inventory, 1):
        print(f"{i}. {item.name} ({item.description()})")

    print("0. Назад")
    choice = read_choice(
        "Выберите предмет: ",
        {str(i) for i in range(len(hero.inventory) + 1)}
    )

    if choice == "0":
        return

    item = hero.inventory.pop(int(choice) - 1)

    if not equip_item(hero, item):
        hero.inventory.append(item)


# Торговец продаёт предметы и покупает ненужные за половину цены
class Merchant:
    SELL_PERCENT = 50

    def __init__(self, catalog):
        self.catalog = catalog
        self.assortment = ["advanced_relic", "reinforced_armor"]

    def buy(self, hero, code):
        item = self.catalog.create(code)

        if hero.gold < item.price:
            print("Недостаточно золота.")
            return

        hero.gold -= item.price
        hero.inventory.append(item)
        print(f"Куплено: {item.name} за {item.price} золота.")

    def sell(self, hero, index):
        item = hero.inventory.pop(index)
        price = item.price * self.SELL_PERCENT // 100
        hero.gold += price
        print(f"Продано: {item.name}. Получено {price} золота.")


class Camp:
    def __init__(self, catalog):
        self.merchant = Merchant(catalog)

    def visit(self, hero):
        while True:
            print("\n========== ЛАГЕРЬ ==========")
            print("1. Отдохнуть и восстановить здоровье (10 золота)")
            print("2. Купить зелье (15 золота)")
            print("3. Купить предмет")
            print("4. Продать предмет из рюкзака")
            print("5. Управление экипировкой")
            print("6. Информация о герое")
            print("0. Вернуться")

            choice = read_choice(
                "Ваш выбор: ",
                {"0", "1", "2", "3", "4", "5", "6"}
            )

            if choice == "0":
                return

            if choice == "1":
                if hero.gold >= 10:
                    hero.gold -= 10
                    print(f"Восстановлено здоровья: {hero.heal(hero.max_health)}.")
                else:
                    print("Недостаточно золота.")

            elif choice == "2":
                if hero.gold >= 15:
                    hero.gold -= 15
                    hero.potions += 1
                    print("Куплено зелье.")
                else:
                    print("Недостаточно золота.")

            elif choice == "3":
                for i, code in enumerate(self.merchant.assortment, 1):
                    item = self.merchant.catalog.create(code)
                    print(f"{i}. {item.name} — {item.price} золота")

                print("0. Назад")
                buy_choice = read_choice("Что купить? ", {"0", "1", "2"})

                if buy_choice != "0":
                    self.merchant.buy(
                        hero,
                        self.merchant.assortment[int(buy_choice) - 1]
                    )

            elif choice == "4":
                if not hero.inventory:
                    print("В рюкзаке нет предметов для продажи.")
                else:
                    for i, item in enumerate(hero.inventory, 1):
                        print(f"{i}. {item.name} — {item.price * 50 // 100} золота")

                    print("0. Назад")
                    sell_choice = read_choice(
                        "Что продать? ",
                        {str(i) for i in range(len(hero.inventory) + 1)}
                    )

                    if sell_choice != "0":
                        self.merchant.sell(hero, int(sell_choice) - 1)

            elif choice == "5":
                manage_equipment(hero)

            elif choice == "6":
                hero.show_info()


def read_choice(prompt, allowed):
    while True:
        value = input(prompt).strip().lower()

        if value in allowed:
            return value

        print("Некорректный ввод. Попробуйте ещё раз.")


# Демонстрация паттернов отдельно от игрового процесса
def demonstrate_patterns(catalog):
    print("\n========== ДЕМОНСТРАЦИЯ ПАТТЕРНОВ ==========")

    print("\n1. SINGLETON")
    dice1 = Dice()
    dice2 = Dice()
    print("Один ли объект создан?", dice1 is dice2)

    print("\n2. PROTOTYPE")
    first = catalog.create("forest_relic")
    second = catalog.create("forest_relic")
    first.enchantments.append("Сияющее")

    print("Первая копия:", first.name, first.enchantments)
    print("Вторая копия:", second.name, second.enchantments)
    print("Это разные объекты?", first is not second)

    print("\n3. ABSTRACT FACTORY")
    for hero_class in HeroClass:
        factory = hero_class.create_factory(catalog)
        relic = factory.create_relic()
        armor = factory.create_armor()
        print(f"{hero_class.title}: {relic.name} и {armor.name}")

    print("\n4. BUILDER")
    factory = HeroClass.GUARDIAN.create_factory(catalog)

    demo_hero = (
        Hero.Builder()
        .set_name("Артур")
        .set_class(HeroClass.GUARDIAN)
        .set_starter_kit(factory)
        .set_level(2)
        .build()
    )

    demo_hero.show_info()

    try:
        Hero.Builder().set_class(HeroClass.GUARDIAN).set_starter_kit(factory).build()
    except ValueError as error:
        print("Проверка строителя:", error)

    print("\n5. FACTORY METHOD")
    for location in (
        ForestLocation(catalog),
        CryptLocation(catalog),
        DragonLairLocation(catalog)
    ):
        enemy = location.create_enemy(demo_hero)
        print(f"{location.title} создаёт противника: {enemy.name}")

    print("\n========== КОНЕЦ ДЕМОНСТРАЦИИ ==========")


def create_hero(catalog):
    print("\nСоздание героя. Выберите класс:")
    classes = list(HeroClass)

    for i, hero_class in enumerate(classes, 1):
        factory = hero_class.create_factory(catalog)
        print(
            f"{i}. {hero_class.title}: "
            f"{factory.create_relic().name}, {factory.create_armor().name}"
        )

    choice = read_choice(
        "Ваш выбор: ",
        {str(i) for i in range(1, len(classes) + 1)}
    )

    hero_class = classes[int(choice) - 1]
    name = input("Введите имя героя: ")

    return (
        Hero.Builder()
        .set_name(name)
        .set_class(hero_class)
        .set_starter_kit(hero_class.create_factory(catalog))
        .build()
    )


def main():
    catalog = create_catalog()
    camp = Camp(catalog)

    locations = {
        "1": ForestLocation(catalog),
        "2": CryptLocation(catalog),
        "3": DragonLairLocation(catalog)
    }

    print("========================================")
    print("       ЛЕГЕНДА О ДРЕВНЕМ ДРАКОНЕ")
    print("========================================")
    print("1. Новая игра")
    print("2. Демонстрация паттернов проектирования")
    print("0. Выход")

    start = read_choice("Выберите действие: ", {"0", "1", "2"})

    if start == "0":
        print("До встречи!")
        return

    if start == "2":
        demonstrate_patterns(catalog)
        return

    try:
        hero = create_hero(catalog)
    except ValueError as error:
        print("Не удалось создать героя:", error)
        return

    print(f"\n{hero.name} разбивает лагерь на опушке мистического леса.")

    while True:
        print("\n========== ГЛАВНОЕ МЕНЮ ==========")
        print("1. Отправиться в мистический лес")
        print("2. Отправиться в заброшенный склеп")

        unlocked = (
            {"forest", "crypt"}.issubset(hero.completed_locations)
            and hero.level >= 3
        )

        if unlocked:
            print("3. Логово древнего дракона [ДОСТУПНО]")
        else:
            print("3. Логово древнего дракона [ЗАКРЫТО: пройдите лес и склеп, достигните 3 уровня]")

        print("4. Вернуться в лагерь")
        print("5. Информация о герое")
        print("6. Демонстрация паттернов")
        print("0. Завершить игру")

        choice = read_choice(
            "Ваш выбор: ",
            {"0", "1", "2", "3", "4", "5", "6"}
        )

        if choice == "0":
            print("Игра завершена.")
            break

        if choice == "4":
            camp.visit(hero)

        elif choice == "5":
            hero.show_info()

        elif choice == "6":
            demonstrate_patterns(catalog)

        elif choice == "3":
            if not unlocked:
                print("Пока вы не готовы к финальному испытанию.")

            elif locations[choice].explore(hero):
                print("\nПОБЕДА! Древний дракон побеждён!")
                hero.show_info()
                break

        else:
            locations[choice].explore(hero)

    print("\nСпасибо за игру!")


if __name__ == "__main__":
    main()
