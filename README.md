# Engenharia de Dados com o Método Data Reya: código do livro

Este repositório reúne o código, os testes e as saídas gravadas dos capítulos do livro. O texto do livro não está aqui.
Todos os dados são **fictícios** (Loja Aurora) e saem de `codigo/comum/gerar_dados.py`, sempre iguais.

## Antes de começar

- Python 3.14 e `pip install -r requirements.txt`
- Os capítulos 3 em diante usam WSL com Docker, PostgreSQL e o Google Cloud (modo gratuito, sem cartão). O livro explica cada instalação.
- Rode os comandos **na pasta deste repositório**.

## Conferir que tudo está no lugar

```
python -m unittest
```

Sem o PostgreSQL, o Docker ou o projeto do Google, os testes que dependem deles são **pulados**, e os demais rodam. Para os testes do BigQuery e da nuvem, defina `BQ_PROJETO` com o seu projeto.

## Onde está cada capítulo

| Capítulo | Pasta | Precisa de |
|---|---|---|
| 2 a 4 | `codigo/cap02` a `cap04` | Python |
| 5 e 6 | `codigo/cap05`, `cap06` | PostgreSQL; BigQuery (opcional) |
| 7 | `codigo/cap07` | BigQuery |
| 8 | `codigo/cap08` | Python |
| 9 | `codigo/cap09` | PostgreSQL, BigQuery, dbt-oss |
| 10 | `codigo/cap10` | Docker |
| 11 e 12 | `codigo/cap11`, `cap12` | Docker |
| 13 | `codigo/cap13` | Docker, OpenTofu, kind, BigQuery |
| 14 | `codigo/cap14` | BigQuery |
| 15 a 18 | `codigo/cap15` a `cap18` | Python |

## Cuidados

- **Nunca** coloque senhas, chaves ou arquivos `.env` no Git. O `.gitignore` já ignora os mais comuns.
- O que criar na nuvem durante o estudo, apague quando terminar (o livro mostra como).
- As versões testadas estão em `versoes.md`.

## Licença

O **código** deste repositório usa a licença MIT (arquivo `LICENSE`): você pode usar, copiar e adaptar, mantendo o aviso de copyright. A licença vale **só para o código**. O texto, as imagens e o projeto gráfico do livro continuam protegidos e não fazem parte deste repositório.

Os dados e o código são para estudo. Não têm garantia, e nada aqui é parecer jurídico.
