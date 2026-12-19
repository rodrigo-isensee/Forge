---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: 6e35ef406ef7169e304394faa7556d63490a67fb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (selo em paralelo sem quebra, PR 1581, E1.2966)

Revalidação por delta. Li `forge-check parecer delta --base develop` (c158e0f1..6e35ef40, sem o que veio da develop). O delta é só o merge 6e35ef40 da develop, com conflito resolvido em `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md` (fora do domínio). No domínio, só `bin/forge-testes`: contra a develop 9808fb46, a única linha da branch é `test_selo_paralelo` em `FORGE_CHECK` (`bin/forge-testes:182`), que já estava na rodada anterior; o resto é o texto da develop. O `bin/forge-check` não mudou desde c158e0f1. A rodada anterior fica no git.

- ci: 6e35ef406ef7169e304394faa7556d63490a67fb verde

Gatilhos: controles-do-forge (`brief selar`, corte M16, releitura do pedido sob a trava).

Afrouxamento real: sim. É o mesmo das rodadas anteriores (o corte M16 deixa de reprovar a etapa de outro papel acrescentada depois do `gerar`, coberto pela DECISÃO DO DONO de 2026-12-16 10:17, opção D; o rótulo `afrouxa-regra` volta depois do último envio). O delta não afrouxa nada nem muda comportamento.

## Delta lido
- `tests/apoio_volta_unica.py:332-345`: o teto `interpretador` soma os dois lados, 7180061 (develop) + 1659 (este PR, medido no CI) = 7181720, +31554 e +0,441% sobre 7150166, dentro da alçada de +0,5% das ordens do dono; `subprocessos` segue 6816 e `RUIDO_DO_CORPUS` segue zero. A conta confere. É medida de custo, não controle de segurança.
- `tests/provas/v0479-corpus-custo.md`: as duas seções ficam inteiras, uma após a outra.

## Estado dos achados anteriores
- A1, A2 (bloqueantes) e A3 (recomendado): seguem corrigidos; o código que os corrige (`bin/forge-check`) não mudou no delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, `git show --cc`, `git diff` contra a develop, `gh pr checks` e o PQ-2 do brief (`tests.test_hooks_volta_corpus` e `tests.test_hooks_volta_lancador` no head). Sem varredura de segredos nem de dependências: o delta não toca nenhuma das duas.
