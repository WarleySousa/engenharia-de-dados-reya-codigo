# Soma os itens dos pedidos pagos, em centavos, e compara com o esperado
total=$(awk -F, '{ sub(/\r$/, "") }
  NR == FNR { if ($4 == "pago") pago[$1] = 1; next }
  $1 in pago { split($4, p, "."); soma += $3 * (p[1] * 100 + substr(p[2] "00", 1, 2)) }
  END { printf "%d.%02d", int(soma / 100), soma % 100 }' /dados/pedidos.csv /dados/itens_pedido.csv)
echo "TOTAL $total"
test "$total" = "$ESPERADO"
