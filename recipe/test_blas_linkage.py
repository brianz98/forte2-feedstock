# The extension must link the generic BLAS library, which every libblas variant provides, so
# users can switch implementations at install time. A build that linked a specific
# implementation, for example because the host env was not pinned to netlib, fails here.
import pathlib
import sys

from forte2 import lib

ext = pathlib.Path(lib.__file__)
data = ext.read_bytes()

generic = "libblas.3.dylib" if sys.platform == "darwin" else "libblas.so.3"
assert generic.encode() in data, f"{ext.name} does not link {generic}"

specific = ["libopenblas", "libmkl", "libblas_reexport", "Accelerate.framework", "libblis", "libnvpl"]
linked = [name for name in specific if name.encode() in data]
assert not linked, f"{ext.name} links a specific BLAS implementation: {', '.join(linked)}"

print(f"{ext.name} links {generic}")
