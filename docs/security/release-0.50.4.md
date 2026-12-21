---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4-reval
commit: 13b57cddff2425c2e34a9bdc5039ae75bff3841e
parecer: aprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: release-0.50.4 (E3.12, revalidação da leva no delta 86eba826..771fbbc3)

Volta da leva da 0.50.4. A rodada anterior (E2.4, `commit:` fe8e3508, aprovado) está no git em 39b8cbfa e não é recopiada. Esta volta lê só o delta `86eba826..771fbbc3`, os merges que entraram na develop depois da marca. São três PRs, não dois como diz o brief: 1630 (catraca, R11 do G2), 1632 (`bin/forge-copia`, manifesto por fd) e 1634 (`bin/forge_erros.py`, teto de 2 MB). O brief atribui o `bin/forge-copia` ao 1630, mas ele vem do 1632.

Gatilhos: controles-do-forge (catraca do CI, `tests/catraca.py`), leitura de árvore e apagamento de cópia (`forge-copia` manifesto), teto de leitura do controle de erros da promoção (`bin/forge_erros.py`, lido por `scripts/promover-homolog.py:219`), regras afrouxadas.

- ci: 771fbbc3081d12a2f3e942e2c5f725a0d68c2e1a verde

No run 50811055165 (push na develop, no Revisar-sha), passaram `árvore do PR já provada` e `checagem rápida`. A árvore é a do merge do PR 1634, provada no CI do head 9f8969f4: suíte 10/10, baterias (passos, pareceres, verificações longas, python 3.14), instalação e mutação das cinco specs do diff, todos verdes. Na catraca, a falha é de uma rodada anterior ao rótulo (run 50808653744), e a rodada seguinte passou.

## Delta lido
Republicação: `forge-check parecer delta` em `771fbbc3..d2c9346` dá "nenhum arquivo do domínio mudou" (só `CHANGELOG.md` e `changelog.d/`, do 13b57cdd, e pareceres). O veredito não muda; o `commit:` passa a 13b57cdd para a publicação conferir. No 13b57cdd passaram a suíte 10/10, as baterias de passos, longas e python 3.14, a instalação e a mutação; a de pareceres recusou só por esta publicação.

`git diff --stat 86eba826..771fbbc3`: 26 arquivos. Fora de `docs/`, `tests/` e `changelog.d/`, só `bin/forge-copia` e `bin/forge_erros.py` mudam. Nenhum arquivo de `.github/`, `hooks/`, `.githooks/` nem `docs/regras/` muda, e `tests/config.json` também não. Cada arquivo de código está no Revisar-sha igual ao `commit:` do parecer de segurança do seu PR (`git diff <commit> 771fbbc3 -- <arquivo>` vazio):
- `tests/catraca.py` = 93ee1073 (`docs/security/v049-g2-r11-lista-so-diminui.md`, aprovado);
- `bin/forge-copia` = 73680e8e (`docs/security/v049-copia-manifesto-por-fd.md`, aprovado, sem achado);
- `bin/forge_erros.py` = cd7d096a (`docs/security/release-0.50.4-retro-le-pedido-grande.md`, aprovado, sem achado).

Li também o código:
- `bin/forge-copia:337` (`abrir_regular`) e `:405` (`manifesto`): abre com `O_NOFOLLOW|O_NONBLOCK`, recusa o que não é arquivo comum e percorre por `dir_fd`. A mudança aperta, porque tira a corrida de link e o travamento em FIFO.
- `bin/forge_erros.py:25`, `:67-74` e `:88`: o teto sobe a 2 MB até 2027-01-10 pelo relógio em UTC, sem variável de ambiente nem fuso que adie. No dia 11 volta ao `TETO` sozinho. O aviso de 90% acompanha o teto em vigor, e `TETO_DO_HISTORICO` não muda.
- Nas linhas acrescentadas, procurei forma de chave de serviço, chave privada e token literal, sem achado.

## Achados
- A1 (recomendado) bin/forge-copia:697 · não explorável: segue da 0.50.3 (cartão C-LIMPAR-SUJEIRA-POS-RENAME), sem mudança. A linha desce de :672 pelo 1632, que não toca o limpar.
- A2 (recomendado) bin/forge-status:79 · fora do delta (G1.2): segue no cartão do parecer do 1627, sem mudança. O arquivo não muda neste delta.
- A3 (recomendado) tests/catraca.py:1374 · não explorável: vem do parecer do 1630 e fica no cartão dele. A criação da lista fechada não confere a forma, mas só a dona a cria, com rótulo, e o efeito é só autobloqueio do portão. Conferir a forma na criação antes do PR da virada.

## Sondas

## Afrouxamento
Afrouxamento real: sim

| PR | Regra | Rótulo | Afrouxamento real | Leitura |
|---|---|---|---|---|
| 1603 | R-CONFORMIDADE (testes do prune do fechar) | sim | sim, no comportamento | O prune automático sai e o fechar deixa de podar órfãos de outra sessão. Os testes trocam pelo contrato "nunca prune", mais forte. |
| 1606 | R-CONFORMIDADE (destino opaco) | sim | sim, na grafia | O destino com `$` ou crase só entre aspas simples ou escapado no nível 0 passa como texto literal. Decisão do dono de 15/12 (opção A). |
| 1621 | R-CONFORMIDADE (`$?`) | sim | sim, na grafia | O `$?` só impresso por echo ou printf depois da ação deixa de ser recusado. A linha é reconferida com `0` no lugar (`hooks/conformidade.py:2865`). |
| 1634 | R-CONFORMIDADE O1 (teto de leitura do pedido em `bin/forge_erros.py`) | sim | sim, temporário | O teto passa de 1 MB a 2 MB até 10/01/2027 (UTC) e volta sozinho no dia 11 (`bin/forge_erros.py:25`, `:74`). DECISÃO DO DONO 21/12 08:36 (O1). O arquivamento fica no cartão ARQUIVAR-REGISTRO-PEDIDO-GRANDE. |
| 1602, 1614, 1619, 1620, 1622, 1623 | R-CONFORMIDADE e outras no título | sim | não | Só acrescentam recusa, apertam a forma, mudam texto de aviso ou somam guarda de link. |
| 1630 | R-CONFORMIDADE (arquivo protegido `tests/catraca.py`) | sim | não (aperta) | Acrescenta o R11, que impede a lista fechada de crescer, sem rótulo que o cale. O rótulo vem só por ser arquivo protegido. |
| 1607 | ADR 0003 item 7 no título | não | não | A frase só descreve o desempate que `hooks/vigia.py` já fazia. |
| 1618 | R-REVIEW | não | não (aperta) | Acrescenta que o diff que afrouxa leva o rótulo `afrouxa-regra`. |
| 1624 | R-VERIFY (cópia sem worktree) | não | não | Resta o A2 do parecer dele, não explorável (`bin/forge-fechar:2055`). |
| 1632 | nenhuma | não | não (aperta) | O manifesto passa a ser lido por fd, sem seguir link nem travar em FIFO. |

Os quatro PRs com afrouxamento real têm o rótulo. A volta da leva não afrouxa nada além deles.

## Detalhe dos achados
- A1, severidade baixa. Evidência, correção mínima e dono: os da 0.50.3 (`docs/security/release-0.50.3.md`). Esforço P, dono `tech-lead`.
- A2, severidade baixa. Correção mínima: passar a linha montada inteira por `sem_controle`, como em `bin/forge-status:123` e `:194`. Esforço P, dono `tech-lead`.
- A3, severidade baixa. Disponibilidade apenas, sem atacante com ganho. Correção mínima: conferir a forma de L_m e L_h também quando a base não tem a lista (`tests/catraca.py:1374`). Esforço P, dono `tech-lead`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O afrouxamento do 1634 é decisão do dono, não risco aceito deste parecer. Ferramentas: git e gh (só leitura). Os testes afetados não rodaram aqui, porque o delta não tem teste novo de abuso e as specs do diff passaram no CI do 1634. A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH. É uma lacuna, que os passos do CI cobrem.
