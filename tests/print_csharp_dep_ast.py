"""Unit tests for the DocumentationExtractor class."""
from code_analysis.ast_parser import ASTParser

C_SHARP_DEP_SAMPLE = '''
using System;
using MyCompany.MyLib;

namespace Demo {
    class Foo : Bar, IBaz {
        void Method() {
            System.Console.WriteLine("hi");
            MyCompany.MyLib.Helper.Do();
        }
    }
}
'''

def print_csharp_dep_ast():
    """Print the AST for a C# code sample."""
    parser = ASTParser("csharp")
    tree = parser.parse(C_SHARP_DEP_SAMPLE)
    def walk(node, depth=0):
        print("  " * depth + f"{node.type} [{node.start_byte}:{node.end_byte}] {parser.language}")
        for child in node.children:
            walk(child, depth+1)
    walk(tree)

if __name__ == "__main__":
    print_csharp_dep_ast()
