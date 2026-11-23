package main

import "fmt"

// l'exemple de deepseek, puis les mêmes nombres dans un autre ordre
func main() {
    a, b, c := 1e16, 1.0, -1e16
    fmt.Println("(1e16 + 1) + (-1e16) =", (a+b)+c)
    fmt.Println("1e16 + (1 + (-1e16)) =", a+(b+c))
    x, y, z := 1e16, -1e16, 1.0
    fmt.Println("(1e16 + -1e16) + 1 =", (x+y)+z)
    fmt.Println("1e16 + (-1e16 + 1) =", x+(y+z))
}
