from pathlib import Path


def test_scout_package_imports():
    import scout

    # Must come from src/scout (the installed package), not some stray copy.
    assert Path(scout.__file__).parent.parts[-2:] == ("src", "scout")
