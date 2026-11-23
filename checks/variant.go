package main

import (
    "fmt"
    "math"
    "math/rand"
)

// la variante de deepseek mise dans son propre programme (avec l'import math qui manquait)
func main() {
    const essais = 10_000_000
    associatif := 0
    for i := 0; i < essais; i++ {
        x := rand.Float64() * math.Pow(10, float64(rand.Intn(20)-10))
        y := rand.Float64() * math.Pow(10, float64(rand.Intn(20)-10))
        z := rand.Float64() * math.Pow(10, float64(rand.Intn(20)-10))
        if (x+y)+z == x+(y+z) {
            associatif++
        }
    }
    fmt.Printf("variante : %.4f%%\n", float64(associatif)/float64(essais)*100)
}
