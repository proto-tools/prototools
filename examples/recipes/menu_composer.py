from prototools.menu import Composer

composer = Composer()
print(
    "\n".join(
        composer.compose(
            title="ProtoTools",
            subtitle="https://pypi.org/projects/prototools",
            prologue=(
                "ProtoTools is toolkit for building interactive command-line"
                " applications and terminal user interfaces."
            ),
            epilogue="MIT License",
        )
    )
)
