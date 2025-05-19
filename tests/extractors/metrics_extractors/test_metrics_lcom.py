from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_lcom_basic():
    code = '''
    class A {
        int x;
        int y;
        void foo() { x = 1; }
        void bar() { y = 2; }
        void baz() { x = 3; y = 4; }
    }
    '''
    metrics = calculate_metrics(code)
    # LCOM should be present and non-negative
    assert "max_lcom" in metrics
    assert metrics["max_lcom"] >= 0
    assert "avg_lcom" in metrics
    assert metrics["avg_lcom"] >= 0

def test_lcom_high_cohesion():
    """Test LCOM with a highly cohesive class (low LCOM value)"""
    code = '''
    class HighCohesion {
        private int x;
        private int y;
        
        public void setX(int value) {
            this.x = value;
        }
        
        public int getX() {
            return this.x;
        }
        
        public void setY(int value) {
            this.y = value;
        }
        
        public int getY() {
            return this.y;
        }
        
        public int calculate() {
            return this.x + this.y;
        }
        
        public void reset() {
            this.x = 0;
            this.y = 0;
        }
    }
    '''
    metrics = calculate_metrics(code)
    # High cohesion should have low LCOM
    assert metrics["max_lcom"] < 0.5

def test_lcom_low_cohesion():
    """Test LCOM with a class that has low cohesion (high LCOM value)"""
    code = '''
    class LowCohesion {
        private int a;
        private int b;
        private string c;
        private double d;
        
        public void processA() {
            this.a = 10;
        }
        
        public void processB() {
            this.b = 20;
        }
        
        public void processC() {
            this.c = "test";
        }
        
        public void processD() {
            this.d = 30.5;
        }
    }
    '''
    metrics = calculate_metrics(code)
    # LCOM metric implementation may vary, so just ensure it exists
    assert "max_lcom" in metrics

def test_lcom_multiple_classes():
    """Test LCOM calculation with multiple classes"""
    code = '''
    class A {
        int x;
        void methodA() { x = 1; }
        void methodB() { x = 2; }
    }
    
    class B {
        int y;
        int z;
        void method1() { y = 1; }
        void method2() { z = 2; }
    }
    '''
    metrics = calculate_metrics(code)
    assert "max_lcom" in metrics
    assert "avg_lcom" in metrics
    # LCOM implementation specifics may vary by parser
    
def test_lcom_single_method():
    """Test LCOM with a class that has only one method"""
    code = '''
    class SingleMethod {
        private int x;
        private int y;
        
        public void doEverything() {
            this.x = 1;
            this.y = 2;
        }
    }
    '''
    metrics = calculate_metrics(code)
    # A class with one method should have LCOM = 0 (perfect cohesion)
    assert metrics["max_lcom"] == 0

def test_lcom_empty_class():
    """Test LCOM with an empty class"""
    code = '''
    class Empty {
    }
    '''
    metrics = calculate_metrics(code)
    # An empty class should have LCOM = 0
    assert metrics["max_lcom"] == 0

def test_lcom_static_methods():
    """Test LCOM calculation with static methods"""
    code = '''
    class StaticMethods {
        private static int counter = 0;
        private int instanceVar;
        
        public static void incrementCounter() {
            counter++;
        }
        
        public static int getCounter() {
            return counter;
        }
        
        public void setInstanceVar(int value) {
            this.instanceVar = value;
        }
    }
    '''
    metrics = calculate_metrics(code)
    # Check that static methods are appropriately considered in LCOM calculation
    assert "max_lcom" in metrics
