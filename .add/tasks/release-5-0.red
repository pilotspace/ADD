### freeze · 2027-01-02T07:38:41Z
cmd: cd add-method && python3 -m pytest -q tests/test_release_5_0.py
FFF                                                                      [100%]
=================================== FAILURES ===================================
____________________________ test_5_0_0_is_declared ____________________________

    def test_5_0_0_is_declared():
>       assert 'version = "5.0.0"' in read("pyproject.toml")
E       assert 'version = "5.0.0"' in '[build-system]\nrequires = ["setuptools>=77"]\nbuild-backend = "setuptools.build_meta"\n\n[project]\nname = "pilotspa.../\n# regardless of whether files are git-tracked or MANIFEST.in is processed.\nadd_method = [\n  "_bundled/**/*",\n]\n'
E        +  where '[build-system]\nrequires = ["setuptools>=77"]\nbuild-backend = "setuptools.build_meta"\n\n[project]\nname = "pilotspa.../\n# regardless of whether files are git-tracked or MANIFEST.in is processed.\nadd_method = [\n  "_bundled/**/*",\n]\n' = read('pyproject.toml')

tests/test_release_5_0.py:13: AssertionError
_______________ test_the_changelog_tells_a_4_x_user_what_changes _______________

    def test_the_changelog_tells_a_4_x_user_what_changes():
>       entry = read("CHANGELOG.md").split("## [5.0.0]", 1)[1].split("\n## [", 1)[0]
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

tests/test_release_5_0.py:21: IndexError
______________________ test_the_book_has_a_migration_page ______________________

    def test_the_book_has_a_migration_page():
>       page = read("docs/21-whats-new-in-5.md")
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/test_release_5_0.py:29: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_release_5_0.py:9: in read
    return (PKG / rel).read_text(encoding="utf-8")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.13/pathlib/_local.py:546: in read_text
    return PathBase.read_text(self, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.13/pathlib/_abc.py:632: in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = PosixPath('/home/user/ADD/add-method/docs/21-whats-new-in-5.md')
mode = 'r', buffering = -1, encoding = 'utf-8', errors = None, newline = None

    def open(self, mode='r', buffering=-1, encoding=None,
             errors=None, newline=None):
        """
        Open the file pointed to by this path and return a file object, as
        the built-in open() function does.
        """
        if "b" not in mode:
            encoding = io.text_encoding(encoding)
>       return io.open(self, mode, buffering, encoding, errors, newline)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       FileNotFoundError: [Errno 2] No such file or directory: '/home/user/ADD/add-method/docs/21-whats-new-in-5.md'

/usr/local/lib/python3.13/pathlib/_local.py:537: FileNotFoundError
=========================== short test summary info ============================
FAILED tests/test_release_5_0.py::test_5_0_0_is_declared - assert 'version = ...
FAILED tests/test_release_5_0.py::test_the_changelog_tells_a_4_x_user_what_changes
FAILED tests/test_release_5_0.py::test_the_book_has_a_migration_page - FileNo...
3 failed in 0.04s
### exit 1
