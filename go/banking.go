package main

import (
    "fmt"
    "math"
)

func main() {
    // Capital initial = e
    capital := math.E

    // Simuler 50 années
    for annee := 1; annee <= 50; annee++ {
        // Prendre 1 euro de frais
        capital -= 1
        // Multiplier par le numéro de l'année
        capital *= float64(annee)
    }

    // Frais de retrait final
    capital -= 1

    fmt.Printf("Capital après 50 ans : %.2f euros\n", capital)
    fmt.Printf("Valeur exacte : %v\n", capital)
}
