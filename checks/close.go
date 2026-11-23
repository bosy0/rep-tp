package main

import (
    "fmt"
    "math/rand"
)

// deepseek dit « souvent 100 % » pour des nombres du même ordre de grandeur
func main() {
    const trials = 10_000_000
    ok := 0
    for i := 0; i < trials; i++ {
        x, y, z := 1+rand.Float64(), 1+rand.Float64(), 1+rand.Float64()
        if (x+y)+z == x+(y+z) {
            ok++
        }
    }
    fmt.Printf("x, y, z dans [1, 2) : %.4f%%\n", float64(ok)/float64(trials)*100)
}
