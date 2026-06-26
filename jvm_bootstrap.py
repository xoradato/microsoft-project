"""Start the JVM for MPXJ via JPype, with auto-detection so the repo is portable.

Resolution order for the JVM:
  1. explicit path argument / config `runtime.jvm_path`
  2. env var MSPROJECT_JVM_PATH
  3. env var JAVA_HOME (.../bin/server/jvm.dll | .../lib/server/libjvm.so | .../lib/jli/libjli.dylib)
  4. jpype.getDefaultJVMPath()

The MPXJ jars ship inside the installed `mpxj` package, so we locate them there.
"""
import glob
import os

import jpype
import jpype.imports  # noqa: F401  enables `from org.mpxj import ...` after start


def _mpxj_lib_dir():
    import mpxj
    return os.path.join(os.path.dirname(mpxj.__file__), "lib")


def _under(root):
    return [
        os.path.join(root, "bin", "server", "jvm.dll"),
        os.path.join(root, "lib", "server", "libjvm.so"),
        os.path.join(root, "lib", "server", "libjvm.dylib"),
        os.path.join(root, "lib", "jli", "libjli.dylib"),
    ]


def _from_java_home():
    java_home = os.environ.get("JAVA_HOME")
    if not java_home:
        return None
    for c in _under(java_home):
        if os.path.exists(c):
            return c
    return None


def _search_install_dirs():
    patterns = [
        r"C:\Program Files\Java\*",
        r"C:\Program Files\Eclipse Adoptium\*",
        r"C:\Program Files\Microsoft\jdk*",
        r"C:\Program Files\Amazon Corretto\*",
        "/usr/lib/jvm/*",
        "/Library/Java/JavaVirtualMachines/*/Contents/Home",
    ]
    for pattern in patterns:
        for root in sorted(glob.glob(pattern), reverse=True):  # prefer newer versions
            for c in _under(root):
                if os.path.exists(c):
                    return c
    return None


def resolve_jvm_path(explicit=None):
    sources = (explicit, os.environ.get("MSPROJECT_JVM_PATH"), _from_java_home())
    for candidate in sources:
        if candidate and os.path.exists(candidate):
            return candidate
    try:
        return jpype.getDefaultJVMPath()
    except Exception:  # noqa: BLE001  fall back to scanning common install dirs
        found = _search_install_dirs()
        if found:
            return found
        raise


def start(jvm_path=None):
    """Idempotent JVM start. Pass a jvm_path to override auto-detection."""
    if jpype.isJVMStarted():
        return
    jars = glob.glob(os.path.join(_mpxj_lib_dir(), "*.jar"))
    if not jars:
        raise RuntimeError(
            "No MPXJ jars found. Install the wrapper with `pip install mpxj`."
        )
    jpype.startJVM(jvmpath=resolve_jvm_path(jvm_path), classpath=jars)


if __name__ == "__main__":
    start()
    from org.mpxj import ProjectFile, RelationType  # noqa: E402

    ProjectFile()
    print("JVM OK. FINISH_START =", RelationType.FINISH_START)
