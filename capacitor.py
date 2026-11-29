from ex3 import TransformCreatureFactory
from ex3.capability import TransformCapability


def main() -> None:
    print("Testing Creature with transform capability")
    factory = TransformCreatureFactory()

    for label, creature in (("base", factory.create_base()),
                            ("evolved", factory.create_evolved())):
        print(f"{label}:")
        print(creature.describe())
        print(creature.attack())
        if isinstance(creature, TransformCapability):
            print(f"{creature.transform()}")
            print(f"{creature.attack()}")
            print(f"{creature.revert()}")


if __name__ == "__main__":
    main()
