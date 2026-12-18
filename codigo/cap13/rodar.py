"""Executa os roteiros do capítulo 13.

Uso (na pasta Livro, no Windows), com BQ_PROJETO definido:  python -m codigo.cap13.rodar
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

from codigo.cap10.rodar import _wsl
from codigo.comum.gerar_dados import gerar

CAP = Path(__file__).resolve().parent
RAIZ = CAP.parents[1]
SAIDAS = CAP / "saidas"


def _blocos(texto):
    blocos, atual = {}, None
    for linha in texto.splitlines():
        marca = re.match(r"### (\w+)", linha)
        if marca:
            atual = marca.group(1)
            blocos[atual] = ""
        elif atual:
            blocos[atual] += linha + "\n"
    return blocos


def infra(projeto: str) -> dict:
    """Usa as credenciais do 'gcloud auth application-default login' feito no capítulo 9."""
    adc = Path(os.environ["APPDATA"]) / "gcloud" / "application_default_credentials.json"
    no_linux = f"/mnt/{adc.drive[0].lower()}{adc.as_posix()[2:]}"
    saida = _wsl(f"PROJETO='{projeto}' GOOGLE_APPLICATION_CREDENTIALS='{no_linux}' "
                 f"bash codigo/cap13/infra/roteiro.sh 2>&1", 900)
    blocos = _blocos(saida)
    lista = subprocess.run([shutil.which("bq.cmd") or shutil.which("bq"), f"--project_id={projeto}", "ls"],
                           capture_output=True)
    blocos["listar"] = lista.stdout.decode("utf-8", "replace")
    return blocos


def kubernetes() -> dict:
    gerar(RAIZ / "dados")
    return _blocos(_wsl("bash codigo/cap13/k8s/roteiro.sh 2>&1", 900))


def resumo_infra(bloco: str) -> str:
    uteis = ("Plan:", "Apply complete", "Destroy complete", "No changes", "  # ", "  ~ ", "Error")
    return "".join(l + "\n" for l in bloco.splitlines() if l.startswith(uteis))


if __name__ == "__main__":
    SAIDAS.mkdir(exist_ok=True)
    blocos = infra(os.environ["BQ_PROJETO"])
    for nome in ("criar", "conferir", "mudar", "destruir"):
        (SAIDAS / f"tofu_{nome}.txt").write_text(resumo_infra(blocos[nome]), encoding="utf-8", newline="\n")
    for nome, texto in kubernetes().items():
        texto = re.sub(r"(?m)^Found \d+ pods.*\n", "", texto)      # o nome do pod muda a cada execução
        (SAIDAS / f"k8s_{nome}.txt").write_text(texto, encoding="utf-8", newline="\n")
    portao = _wsl("bash codigo/cap13/verificar.sh 2>&1; rm -rf dist")
    (SAIDAS / "portao.txt").write_text(portao, encoding="utf-8", newline="\n")
    for arquivo in sorted(SAIDAS.glob("*.txt")):
        print("==", arquivo.stem, "\n" + arquivo.read_text(encoding="utf-8"))
