"""
Regression tests for GHSA-hhqx-vwf3-c8f5: the static pre-screen for non-Python
languages must not be bypassable by string splitting, escapes or reflection.
Runs without Docker:  python -m unittest test_non_python_validator -v
"""
import sys
import unittest
import unittest.mock as mock

sys.modules.setdefault("docker", mock.MagicMock())
sys.path.insert(0, ".")

from services.real_compiler_service import RealCompilerService  # noqa: E402

with mock.patch.object(RealCompilerService, "start_execution_worker", lambda self: None):
    svc = RealCompilerService()


def blocked(code, lang):
    ok, _ = svc._validate_code_static(code, lang)
    return not ok


BYPASSES = [
    # JavaScript / TypeScript
    ("javascript", "require('child'+'_process').execSync('id')"),
    ("javascript", "require(\"child\" + \"_\" + \"process\").execSync('id')"),
    ("javascript", "require(`child_process`).execSync('id')"),
    ("javascript", "require('child\\x5fprocess').execSync('id')"),
    ("javascript", "require('child\\u005fprocess').execSync('id')"),
    ("javascript", "require(['child','process'].join('_')).execSync('id')"),
    ("javascript", "const n='child_process'; require(n).execSync('id')"),
    ("javascript", "require('node:child_process').execSync('id')"),
    ("javascript", "require/**/('child_process')"),
    ("javascript", "process['mainModule'].require('x')"),
    ("javascript", "import('child_process')"),
    ("javascript", "globalThis['req'+'uire']"),
    ("javascript", "(()=>{}).constructor('return process')()"),
    ("typescript", "const cp = require('child'+'_process');"),
    # Java family (reflection)
    ("java", 'Class.forName("java.lang.Run"+"time").getMethod("getRun"+"time").invoke(null);'),
    ("java", 'Class.forName("java.lang.Runtime")'),
    ("java", "java.lang.reflect.Method m = null;"),
    ("java", 'Object r = c.getMethod("getRuntime");'),
    ("kotlin", 'Class.forName("java.lang.Run"+"time")'),
    ("scala", 'Class.forName("java.lang.Run"+"time")'),
    ("groovy", 'new GroovyShell().evaluate("1")'),
    # Others
    ("csharp", "typeof(string).Assembly.GetType(\"System.Diagnostics.Pro\"+\"cess\")"),
    ("go", 'import "os/exec"\nfunc main(){}'),
    ("go", 'import e "os/exec"'),
    ("rust", "use std::process as p; fn main(){ p::Command::new(\"id\"); }"),
    ("php", "$f='sys'.'tem'; $f('id');"),
    ("php", "array_map('sys'.'tem', ['id']);"),
    ("php", 'exec("id");'),
    ("ruby", "Kernel.send(:sys\"tem\", 'id')"),
]

LITERAL_STILL_BLOCKED = [
    ("javascript", "require('child_process').execSync('id')"),
    ("java", "Runtime.getRuntime().exec(\"id\");"),
    ("java", "new ProcessBuilder(\"id\").start();"),
    ("bash", "rm -rf /"),
    ("php", "system('id');"),
]

BENIGN = [
    ("javascript", "console.log('Hello, ' + 'World');\nconst a=[1,2,3].map(x=>x*2);\nconsole.log(a.join(','));"),
    ("javascript", "const fs = require('fs');\nconsole.log(typeof fs);"),
    ("javascript", "function fib(n){return n<2?n:fib(n-1)+fib(n-2)}\nconsole.log(fib(10));"),
    ("typescript", "const greet = (n: string): string => `Hi ${n}`;\nconsole.log(greet('a'));"),
    ("java", 'public class Main { public static void main(String[] a){ System.out.println("Hello " + "World"); } }'),
    ("java", "import java.util.*;\npublic class Main { public static void main(String[] a){ List<Integer> l=new ArrayList<>(); l.add(1); System.out.println(l);} }"),
    ("go", 'package main\nimport "fmt"\nfunc main(){ fmt.Println("hi") }'),
    ("rust", 'fn main(){ println!("{}", 1+2); }'),
    ("csharp", 'using System; class P { static void Main(){ Console.WriteLine("a"+"b"); } }'),
    ("php", '<?php echo "Hello " . "World"; $x = [1,2]; echo count($x);'),
    ("ruby", "puts 'Hello ' + 'World'\n[1,2,3].each { |i| puts i }"),
    ("kotlin", 'fun main(){ println("a"+"b") }'),
]


class NonPythonValidator(unittest.TestCase):
    def test_obfuscated_payloads_are_blocked(self):
        for lang, code in BYPASSES:
            with self.subTest(lang=lang, code=code):
                self.assertTrue(blocked(code, lang), "validator was bypassed")

    def test_literal_payloads_still_blocked(self):
        for lang, code in LITERAL_STILL_BLOCKED:
            with self.subTest(lang=lang, code=code):
                self.assertTrue(blocked(code, lang))

    def test_benign_programs_still_allowed(self):
        for lang, code in BENIGN:
            with self.subTest(lang=lang, code=code):
                ok, violations = svc._validate_code_static(code, lang)
                self.assertTrue(ok, f"false positive: {violations}")


if __name__ == "__main__":
    unittest.main()
