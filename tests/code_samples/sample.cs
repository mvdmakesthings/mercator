using System;
using MyCompany.MyLib;

namespace Demo {
    /// <summary>Demo class</summary>
    class Foo : Bar, IBaz {
        /// <summary>Does something</summary>
        void Method(int x) {
            System.Console.WriteLine("hi");
            MyCompany.MyLib.Helper.Do();
        }
    }
}
