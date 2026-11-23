package main

import (
    "fmt"
    "math/rand"
)

func main() {
    const essais = 10_000_000

    associatif := 0

    for i := 0; i < essais; i++ {
        x := rand.Float64() * 1000
        y := rand.Float64() * 1000
        z := rand.Float64() * 1000

        gauche := (x + y) + z
        droite := x + (y + z)

        if gauche == droite {
            associatif++
        }
    }

    pourcentage := float64(associatif) / float64(essais) * 100
    fmt.Printf("Cas associatifs : %d / %d\n", associatif, essais)
    fmt.Printf("Pourcentage : %.4f%%\n", pourcentage)
}
