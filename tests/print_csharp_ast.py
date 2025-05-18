from code_analysis.ast_parser import ASTParser

C_SHARP_SAMPLE = '''
// This is a sample C# class
namespace Sample {
    // Main class doc
    class MyClass {
        // Method doc
        void MyMethod() {
        }
    }
    // Top-level method doc
    void TopLevelMethod() {
    }
}
'''

def print_csharp_ast():
    parser = ASTParser("csharp")
    tree = parser.parse(C_SHARP_SAMPLE)
    def walk(node, depth=0):
        print("  " * depth + f"{node.type} [{node.start_byte}:{node.end_byte}]")
        for child in node.children:
            walk(child, depth+1)
    walk(tree)

if __name__ == "__main__":
    print_csharp_ast()
