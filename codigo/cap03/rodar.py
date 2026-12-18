"""Executa os exemplos do capítulo 3 dentro do Ubuntu (WSL) e grava as saídas.

Uso (na pasta Livro, no Windows):  python -m codigo.cap03.rodar
"""
import shutil
import subprocess
from pathlib import Path

CAP = Path(__file__).resolve().parent
RAIZ = CAP.parents[1]
SAIDAS = CAP / "saidas"


def linux(comando):
    feito = subprocess.run(["wsl", "-d", "Ubuntu", "--cd", str(RAIZ), "--exec", "bash", "-c", comando],
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=900)
    saida = feito.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    if feito.returncode != 0:
        raise RuntimeError(saida + feito.stderr.decode("utf-8", "replace"))
    return saida


def ha_docker():
    if not shutil.which("wsl"):
        return False
    try:
        linux("docker info >/dev/null 2>&1")
        return True
    except (RuntimeError, subprocess.TimeoutExpired):
        return False


def roteiro():
    yield "rotina", ('t=$(mktemp -d); python3 codigo/comum/gerar_dados.py $t/dados >/dev/null; '
                     'bash codigo/cap03/rotina.sh $t/dados $t/copias; rm -rf $t')
    yield "git_demo", "bash codigo/cap03/exemplos/git_demo.sh"
    yield "banco", "bash codigo/cap03/exemplos/banco.sh"
    yield "volume", "bash codigo/cap03/evite/volume.sh"
    yield "sem_parar", "bash codigo/cap03/evite/sem_parar.sh 2>&1"


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    for nome, comando in roteiro():
        (SAIDAS / f"{nome}.txt").write_text(linux(comando).rstrip() + "\n", encoding="utf-8", newline="\n")
        print("ok", nome)
