#!/usr/bin/env bash
# Cria um cluster de estudo, roda a conferência certa e a errada, e apaga tudo
cd "$(dirname "$0")"
export PATH="$HOME/livro-ferramentas/bin:$PATH"
set -e                               # se a preparação falhar, para aqui
kind create cluster --name loja --image kindest/node:v1.37.0 >/dev/null 2>&1
trap 'kind delete cluster --name loja >/dev/null 2>&1' EXIT      # apaga o cluster em qualquer saída
N=loja-control-plane
# leva a imagem já baixada para dentro do nó (o "kind load" falhou com o Docker 29 que usamos)
docker save --platform linux/amd64 postgres:19 | docker exec -i $N ctr -n k8s.io images import - >/dev/null
K="docker exec -i $N kubectl --kubeconfig /etc/kubernetes/admin.conf"

docker exec $N mkdir -p /loja        # não use /tmp: no nó ele fica em memória e esconde o que se copia
for f in ../../../dados/pedidos.csv ../../../dados/itens_pedido.csv conferir.sh; do
  docker cp "$f" $N:/loja/
done
$K wait --for=condition=Ready node/$N --timeout=120s >/dev/null
$K create configmap loja --from-file=/loja/pedidos.csv --from-file=/loja/itens_pedido.csv \
  --from-file=/loja/conferir.sh >/dev/null
$K apply -f - < cronjob.yaml >/dev/null
set +e

executar() {                         # cria uma execução agora, sem esperar as 7h
  $K create job --from=cronjob/conferencia "$1" >/dev/null
  for i in $(seq 1 90); do
    estado=$($K get job "$1" -o jsonpath='{.status.conditions[?(@.status=="True")].type}')
    case "$estado" in *Complete*|*Failed*) break ;; esac
    sleep 2
  done
  $K logs "job/$1"
  echo "estado: $estado"
}
echo "### certo";  executar certo
$K set env cronjob/conferencia ESPERADO=1.00 >/dev/null
echo "### errado"; executar errado
