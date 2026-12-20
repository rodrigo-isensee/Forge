---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-hist-prefixo
commit: 09fa208332515b0b9201d01772de6d11230ccace
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3018, PR 1610, conserto do teste instável do prefixo maiúsculo)

Escopo lido: `git diff 24c36577..09fa2083`, 2 arquivos (`tests/test_hist_parecer_sha_nao_commit.py`, +25/-2, e o fragmento `changelog.d/v049-teste-hist-prefixo.md`). Só teste, classe T; nenhum código de produto nem guarda mudada, então não há mutante a declarar (AR-1, AR-2 e AR-12 não alcançam o diff).

## Sondas

## Parecer
Aprovado.

- Causa: o caso `self.x[:8].upper()` do `test_a5` é o próprio prefixo válido quando os 8 primeiros hex do blob são só dígitos (cerca de (10/16)^8, 2,3%), e aí a correção vale e o teste falha. O produto está certo; o defeito era do teste.
- `maiusculo` (tests/test_hist_parecer_sha_nao_commit.py:35) toma o menor prefixo de 8 ou mais com letra e o põe em maiúscula: em 97,7% dos blobs é idêntico ao `x[:8].upper()` de antes; no resto, um prefixo maior que segue com letra maiúscula e segue sem casar.
- Afrouxamento real: não há. O caso do maiúsculo continua exercido em toda rodada (antes, em 2,3% delas ele nem testava o maiúsculo, testava um prefixo válido); os outros dois casos do `for` e o do `x2` ficaram iguais.
- Teste novo (linha 113): acha uma data cujo blob começa por 8 dígitos (o `sha_do_blob` recalcula o blob do `PARECER` com o mesmo `c1`, e o `assertTrue(x[:8].isdigit())` confere que o cálculo bate com o git), prova o vermelho de antes (o `x[:8].upper()` tira o ilegível) e que o `maiusculo` tem letra, é maior que 8 e não tira. A busca em 1680 datas deixa a chance de não achar perto de e^-39: determinístico na prática.
- Sonda (não bloqueante, prova do teste): trocar o corpo de `maiusculo` por `return sha[:8].upper()` deixa `test_a5_prefixo_so_de_digitos_o_maiusculo_tem_letra` vermelho (`FAILED (failures=1)`); restaurado, o módulo roda 16 testes `OK` na minha cópia.
- Commit único, Conventional Commits em português, com o fragmento de changelog. Tamanho dentro do H1.

- ci: 09fa208332515b0b9201d01772de6d11230ccace verde
gh pr checks 1610 no head 09fa2083 (run 50586906636): suíte 10/10, mutação (specs do diff), catraca, instalação e verificações longas em pass; só `bateria (espera parecer)` pendente, à espera deste parecer.
