from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex4 import (AggressiveStrategy, BattleStrategy,
                 InvalidStrategyError, NormalStrategy)


def battle(opponents: list[tuple[CreatureFactory, BattleStrategy]]) -> None:
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")
    fighters = [(factory.create_base(), strategy)
                for factory, strategy in opponents]  # list comp
    try:
        for i in range(len(fighters)):
            for j in range(i + 1, len(fighters)):
                creature1, strategy1 = fighters[i]
                creature2, strategy2 = fighters[j]
                print()
                print("* Battle *")
                print(f"{creature1.describe()}")
                print("vs.")
                print(f"{creature2.describe()}")
                print("now fight!")
                strategy1.act(creature1)
                strategy2.act(creature2)
    except InvalidStrategyError as e:
        print(f"Battle error, aborting tournament: {e}")


def show(title: str, opponents: list[tuple[CreatureFactory,
                                           BattleStrategy]]) -> None:
    print(title)
    names = ", ".join(
        f"({factory.create_base().name}"
        f"+{type(strategy).__name__.replace('Strategy', '')})"
        for factory, strategy in opponents)
    print(f"[ {names} ]")
    battle(opponents)


def main() -> None:
    flame = FlameFactory()
    transform = TransformCreatureFactory()

    show("Tournament 0 (basic)",
         [(flame, NormalStrategy()), (transform, AggressiveStrategy())])
    print()
    show("Tournament 1 (error)",
         [(transform, AggressiveStrategy()), (flame, AggressiveStrategy())])


if __name__ == "__main__":
    main()
