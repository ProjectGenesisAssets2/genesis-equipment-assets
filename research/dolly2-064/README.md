# Dolly 064 · Turn en ciega grande

La base es Selective 062. Las 70.908 alternativas evaluadas para 063 no produjeron una regla aceptada. La 064 compara tamaños de apuesta después de pasar en el flop ante rivales que abren seguido a dos ciegas y apuestan medio pozo con frecuencia. Se ajustaron seis reglas con 94.890 alternativas en 28.387 decisiones de 57.600 manos simuladas.

El ensayo emparejado reservó 96.000 manos por versión. Las primeras dos condiciones, 13 y 14, son simulaciones de apertura frecuente con Dolly en la ciega grande. Los controles 3, 6 y 40 corresponden a HoldemBot, presión y 040 RC, con posiciones alternadas. En validation064.json el orden es 062 y 064. Los campos 200 y 20 muestran diferencia media en BB/100, extremos del intervalo aproximado al 95 % calculado sobre 16 bloques y cantidad de bloques positivos. El campo 20 limita cada resultado a ±20 BB solo para sensibilidad. La pila inicial es 200 BB.

En las dos condiciones objetivo la mejora media fue +6,273 BB/100, con intervalo [1,436, 11,111]. Ante HoldemBot fue −0,078 y ante 040 RC y presión la nueva regla no se activó. La 064 no jugó en vivo contra Slumbot. No se modificó Fernandito.

[Entrenamiento](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51407765024) · [Validación](https://github.com/ProjectGenesisAssets2/genesis-equipment-assets/actions/runs/51408235452)
