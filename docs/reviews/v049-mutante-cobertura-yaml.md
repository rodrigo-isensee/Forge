---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 07cb3980dc2125c5ee61acb4d41bc30db58c125b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.956, PR 1319, cartão MUTANTE-COBERTURA-SO-LE-PYTHON, fatia YAML)

- ci: 07cb3980dc2125c5ee61acb4d41bc30db58c125b verde (run 48047732207, headSha conferido; só `bateria (espera parecer)` pendente, que espera este parecer)

## Achados
- A1 (bloqueante) bin/forge-mutante:791 · chave entre aspas escapa: `"if": x` e `'if': x` são a chave if (YAML válido) e saem `texto sem mutante`, rc 0 (S1, S2); o cartão pede que a chave if: nova conte. Aceitar aspas opcionais em volta de if/run no CHAVE_DE_GUARDA, com teste.
- A2 (bloqueante) bin/forge-mutante:846 · a guarda do YAML sem mutante não tem saída por isenta: a isenta com o trecho do if: sai `isenta velha` e o rc fica 1 (S3); o cartão manda tratar como a condição Python, que aceita isenta. Cruzar as isentas do arquivo com o bloco, com teste.
- A3 (recomendado) bin/forge-mutante:791 · mapa de fluxo (`- {name: b, if: x}`) e valor ancorado (`x: &c ...` usado em `if: *c`, só a âncora muda) saem texto, rc 0 (S4, S5); sem parser não fecha; registrar o limite na docstring e na referencia.md.
- A4 (recomendado) bin/forge-mutante:59 · linha do uso com 169 colunas, fora do recuo das vizinhas; quebrar como o resto do bloco.

## Sondas
- S1 · YML do teste com `        "if": github.ref == 'x'` antes do run: · espera: rc 1, sem mutante :7 · obtido: rc 0, texto sem mutante :7
- S2 · YML do teste com `        'if': github.ref == 'x'` antes do run: · espera: rc 1, sem mutante :7 · obtido: rc 0, texto sem mutante :7
- S3 · if: novo do teste mais isenta {arquivo: .github/workflows/x.yml, trecho: "github.ref == 'refs/heads/main'"} · espera: rc 0, isenta · arq:7 · obtido: rc 1, sem mutante :7 e isenta velha

## Parecer
Reprovado no head 07cb3980. O resto confere: o rc só endurece (antes todo o YAML saía texto, rc 0; a tabulação na coluna 0 vira `não coberto`, também fora do rc, sem nada que hoje dá 1 passar a 0); comentário, `name:`, `with:` e `ifx:` não contam; YAML inválido (`if: [`, `: : :`) é lido por linha sem quebrar; `- if:`, `if: >-` e o bloco `run: |` saem uma vez pela 1.ª linha nova. A classe `Cobertura` passa (64 testes, FORGE_SUITE_PROCS=1) e os 8 mutantes declarados em tests/mutantes/v049-mutante-cobertura-yaml.json morreram, um por linha de guarda mudada (800, 802, 804, 805, 829, 831, 834, 846). Tamanho: cerca de 35 linhas de código, um comportamento.

Volta: A1 é uma troca no regex com teste das duas aspas; A2 faz a guarda do YAML seguir a isenta como a Python (sem isso, todo `if:` novo de workflow exige mutante com teste que o mate, sem saída). A3 e A4 vão às ideias depois do merge, se não entrarem na volta.
