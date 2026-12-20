---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-contador-ref-expressao
commit: c8bfcbf1b58a4217958db1df4c2005c986119fb9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3135, PR 1626, contador com --ref expressão)

## Achados
- A1 (recomendado) bin/forge-contador:7 · A ajuda diz que "ref que não é nome de ramo" avisa, mas marca (vX.Y.Z) e origin/develop dão nome simbólico e seguem sem aviso nem comparação; restrinja o texto a "expressão ou nome ambíguo", como na linha 77.

## Parecer
Aprovado. O diff faz o que a etapa E1.3121 pede, sem mais: em `conferir_ref`, a ref que o `rev-parse --symbolic-full-name` não resolve e que não é prefixo do sha (comparado em minúsculas) ganha a linha de aviso no stderr e sai antes da comparação com a origin, que antes acontecia contra `refs/remotes/origin/` vazio e nunca casava. O stdout não muda; `--ref <ramo>` e `--ref <sha>` seguem pelo caminho antigo.

Checklist (skill engineering-practices):
- Escopo e regras: 6 linhas de código (teto H1 respeitado), um comportamento; fragmento em `changelog.d/`, sem tocar `CHANGELOG.md` nem versão. O `docs/engineering/praticas.md` não tem regra "decidida por: leitura" que alcance o diff.
- Legibilidade e erros: a guarda é uma linha, com o ID CONTADOR-REF-EXPRESSAO-SEM-AVISO no comentário; o retorno antecipado não esconde erro (ref inexistente segue rc=2 no `rev-parse --verify`, coberto por teste).
- Testes: `tests/test_forge_contador_ref_expressao.py` cobre `develop~0`, `develop^0`, `develop@{0}`, nome ambíguo (ramo e marca iguais), sha inteiro, curto e em maiúsculas, ramo atrás (o aviso antigo continua e o novo não aparece) e ref inexistente. Subprocesso com ambiente limpo e Python `-I` (herdado da `Base` de `tests/test_forge_contador.py`). Rodei o módulo na cópia de review: 5 testes, OK.
- Guardas: uma linha de guarda mudada (`bin/forge-contador:76`), com quatro mutantes em `tests/mutantes/v049-contador-ref-expressao.json` (guarda desligada, sem a exceção do sha, sem o minúsculo, sem o teste do nome), cada um com teste de comportamento; o job "mutação (specs do diff)" do CI no head saiu verde.
- Segurança e custo: sem entrada nova de fora, sem rede nova, sem custo (`R-CUSTO`).
- Commit: um só, Conventional Commits em português, com atribuição.

Afrouxamento real: não. O diff não toca `tests/config.json`, hooks, `docs/regras/` nem arquivo protegido; só acrescenta um aviso. O PR traz o rótulo `afrouxa-regra`, que esta mudança não precisa; registro sem pedir a retirada (o rótulo é do dono).

O critério de reversão está no PR (falso positivo para sha ou ramo válido reverte o commit).

- ci: c8bfcbf1b58a4217958db1df4c2005c986119fb9 verde
`gh pr checks 1626` no head: todos pass (suíte 10/10, instalação, mutação das specs do diff, verificações longas, catraca); só `bateria (espera parecer)` pendente, que espera este parecer.
