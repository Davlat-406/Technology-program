from abc import ABC, abstractmethod
from copy import copy
from dataclasses import dataclass
from enum import Enum
import random


# 1. SINGLETON

class Dice:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.random = random.Random()
        return cls._instance

    def roll(self, sides=6):
        return self.random.randint(1, sides)


# 2. PROTOTYPE
@dataclass
class Gear:
    name: str
    bonus: int

    def clone(self):
        return copy(self)


class GearCatalog:
    def __init__(self):
        self.items = {
            "compass": Gear("Компас", 2),
            "boots": Gear("Походные ботинки", 3)
        }

    def get_item(self, name):
        return self.items[name].clone()


@dataclass
class Upgrade:
    name: str
    bonus: int


# 3. ABSTRACT FACTORY

class Tool(ABC):
    @abstractmethod
    def use(self):
        pass


class Outfit(ABC):
    @abstractmethod
    def wear(self):
        pass


class ScoutTool(Tool):
    def use(self):
        print("Разведчик использует бинокль.")


class ScoutOutfit(Outfit):
    def wear(self):
        print("Разведчик надевает лёгкую одежду.")


class ScholarTool(Tool):
    def use(self):
        print("Учёный использует исследовательский набор.")


class ScholarOutfit(Outfit):
    def wear(self):
        print("Учёный надевает защитную одежду.")


class ExplorerKitFactory(ABC):
    @abstractmethod
    def create_tool(self):
        pass

    @abstractmethod
    def create_outfit(self):
        pass


class ScoutKitFactory(ExplorerKitFactory):
    def create_tool(self):
        return ScoutTool()

    def create_outfit(self):
        return ScoutOutfit()


class ScholarKitFactory(ExplorerKitFactory):
    def create_tool(self):
        return ScholarTool()

    def create_outfit(self):
        return ScholarOutfit()


class ExplorerRole(Enum):
    SCOUT = 1
    SCHOLAR = 2


def get_factory(role):
    if role == ExplorerRole.SCOUT:
        return ScoutKitFactory()
    if role == ExplorerRole.SCHOLAR:
        return ScholarKitFactory()
    raise ValueError("Неизвестная роль")


# 4. BUILDER

class Explorer:
    def __init__(self, name, role, tool, outfit, level):
        self.name = name
        self.role = role
        self.tool = tool
        self.outfit = outfit
        self.level = level

    def show_info(self):
        print(f"\nИсследователь: {self.name}")
        print(f"Уровень: {self.level}")
        self.tool.use()
        self.outfit.wear()

    class Builder:
        def __init__(self):
            self.name = None
            self.role = None
            self.tool = None
            self.outfit = None
            self.level = 1

        def set_name(self, name):
            self.name = name
            return self

        def set_role(self, role):
            self.role = role
            return self

        def set_kit(self, factory):
            self.tool = factory.create_tool()
            self.outfit = factory.create_outfit()
            return self

        def set_level(self, level):
            self.level = level
            return self

        def build(self):
            if not self.name:
                raise ValueError("Не указано имя исследователя")
            if self.role is None:
                raise ValueError("Не указана роль")
            if self.tool is None or self.outfit is None:
                raise ValueError("Не выбран комплект")
            if self.level < 1:
                raise ValueError("Уровень должен быть больше нуля")

            return Explorer(
                self.name,
                self.role,
                self.tool,
                self.outfit,
                self.level
            )


# 5. FACTORY METHOD

class Challenge(ABC):
    @abstractmethod
    def complete(self):
        pass


class TrailChallenge(Challenge):
    def complete(self):
        print("Вы успешно прошли лесную тропу.")
        return True


class GateRiddleChallenge(Challenge):
    def complete(self):
        print("Вы разгадали загадку древних ворот.")
        return True


class ChallengeLocation(ABC):
    @abstractmethod
    def create_challenge(self):
        pass

    def explore(self):
        challenge = self.create_challenge()
        print("\nНачинается испытание!")
        result = challenge.complete()

        if result:
            print("Испытание пройдено!")


class ForestLocation(ChallengeLocation):
    def create_challenge(self):
        return TrailChallenge()


class RuinsLocation(ChallengeLocation):
    def create_challenge(self):
        return GateRiddleChallenge()


# MAIN

def main():

    # Singleton
    print("\n1. SINGLETON")
    dice1 = Dice()
    dice2 = Dice()

    print("Один ли объект создан?", dice1 is dice2)
    print("Результат броска:", dice1.roll())

    # Prototype
    print("\n2. PROTOTYPE")
    catalog = GearCatalog()

    compass1 = catalog.get_item("compass")
    compass2 = catalog.get_item("compass")

    print("Первый предмет:", compass1)
    print("Второй предмет:", compass2)
    print("Это один объект?", compass1 is compass2)

    # Abstract Factory
    print("\n3. ABSTRACT FACTORY")
    factory = get_factory(ExplorerRole.SCOUT)

    tool = factory.create_tool()
    outfit = factory.create_outfit()

    tool.use()
    outfit.wear()

    # Builder
    print("\n4. BUILDER")
    explorer = (
        Explorer.Builder()
        .set_name("Алекс")
        .set_role(ExplorerRole.SCOUT)
        .set_kit(ScoutKitFactory())
        .set_level(3)
        .build()
    )

    explorer.show_info()

    # Factory Method
    print("\n5. FACTORY METHOD")

    forest = ForestLocation()
    ruins = RuinsLocation()

    forest.explore()
    ruins.explore()


if __name__ == "__main__":
    main()