"""Command-line selector. Preserve Python's native select module when imported by name."""
if __name__ == "__main__":
    from bench.predict import main
    main()
elif __name__ == "select":
    # This script shares a name with the standard-library extension.
    from importlib.machinery import PathFinder
    from importlib.util import module_from_spec
    import sys
    import sysconfig
    spec = PathFinder.find_spec("select", [sysconfig.get_config_var("DESTSHARED")])
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.modules["select"] = module
