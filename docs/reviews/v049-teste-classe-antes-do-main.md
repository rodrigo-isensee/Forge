---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-classe-antes-do-main
commit: 5a69dc0b546df58498fceb15703f564ca66b386e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (E1.725, PR 1282, TESTE-CLASSE-DEPOIS-DO-MAIN)

Diff `3f1c3735..5a69dc0b`, 2 commits (856a0287 o detector, 5a69dc0b o bloco movido), 10 arquivos, +78 −32.

- ci: 5a69dc0b546df58498fceb15703f564ca66b386e verde

CI lido em `gh pr checks 1282`: todos `pass` fora `bateria (espera parecer)`, que espera este parecer; suíte 10/10, instalação, catraca (conferência), teto de pulados.

## O que foi conferido
- **Os 8 arquivos só movem o bloco:** em cada um, as únicas linhas não-vazias trocadas são `if __name__ == "__main__":` e `unittest.main()`, uma saída e uma entrada (contagem por linha do diff, 32 removidas, 32 acrescidas, contando as linhas em branco). Nada mais mudou.
- **Detector** (`tests/test_main_por_ultimo.py`): `ast` no corpo de topo, primeiro `If` cujo teste cita `__name__` e `__main__`, acusa `FunctionDef`, `AsyncFunctionDef` e `ClassDef` depois dele. Rodado direto (`python3 -I tests/test_main_por_ultimo.py -v`): 3 testes, OK. Os 2 testes do próprio detector cobrem o ramo que acusa (classe e função) e o que não acusa (main no fim com atribuição depois, sem main). Piso de 100 arquivos contra glob errado (CR 11): a pasta tem 344.
- **Varredura independente** (`rglob` em `tests/`, inclusive `tests/evals/`): nenhum arquivo com qualquer nó de topo depois do bloco do main no head; sem falso positivo hoje.
- **Tamanho (H1):** 0 linhas de código de produção; só teste e fragmento de changelog.
- **Commits:** Conventional Commits em português, um por mudança coerente; fragmento em `changelog.d/`.

## Achados
- A1 (recomendado) tests/test_main_por_ultimo.py:23 · Falso negativo: atribuição de topo depois do main (`X = 1`, `B = type(...)`) não é acusada; rodado direto, teste acima que use X dá NameError. Sondado: `depois_do_main` devolve [] nos dois casos. Acusar todo nó de topo depois do bloco fecha a classe.
- A2 (recomendado) tests/test_main_por_ultimo.py:29 · `PASTA.glob("test_*.py")` não desce a `tests/evals/` (3 arquivos de teste); hoje limpos pela varredura com rglob, mas sem guarda. `rglob` cobre.

## Parecer
Aprovado. Faz o que a E1.709 pede: o bloco do main vai ao fim nos 8 arquivos, sem outra mudança, e o detector barra a volta de `def`/`class` abaixo dele, com teste do próprio detector nos dois ramos e piso de arquivos. Os dois recomendados alargam a guarda (atribuições e subpasta), sem defeito no head; viram cartão depois do merge (`R-REVIEW`).
