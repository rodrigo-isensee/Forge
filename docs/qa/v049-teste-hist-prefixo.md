---
tipo: qa
contrato: 1
pedido: v049-teste-hist-prefixo
branch: melhoria/v049-teste-hist-prefixo
commit: 09fa208332515b0b9201d01772de6d11230ccace
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049-teste-hist-prefixo

Passada única, classe C (conserto de teste instável), PR 1610, head de código 09fa2083 (E1.3019, mesmo escopo da E1.3018). Diff contra a base 24c36577: `tests/test_hist_parecer_sha_nao_commit.py` (função `maiusculo`, teste novo, a5 passa a usá-la) e o fragmento de changelog. Nenhum código de produção.

- ci: 09fa208332515b0b9201d01772de6d11230ccace verde
- CI lido: `gh pr checks 1610` no head 09fa2083: suíte 1/10 a 10/10, instalação, verificações longas, teto de pulados, catraca, mutação (specs do diff) verdes; pendente só `bateria (espera parecer)`.

## Achados

## Afrouxamento
Não há afrouxamento real. O a5 segue afirmando que o prefixo maiúsculo (8 ou mais hex, com letra) não tira o blob; para o blob com letra nos 8 primeiros hex, `maiusculo` devolve o mesmo `sha[:8].upper()` de antes. Só o caso de 8 dígitos, em que o maiúsculo era o próprio prefixo válido (correção legítima, não ataque), muda: ali o teste estica o prefixo até a primeira letra. A fronteira do ataque (prefixo maiúsculo não vale) fica igual, e o teste novo ainda afirma que o prefixo só de dígitos em maiúscula tira (a correção válida).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Conserto: o a5 deixa de falhar quando os 8 primeiros hex do blob são dígitos (TESTE-HIST-PARECER-INSTAVEL) | `Leitura.test_a5_prefixo_so_de_digitos_o_maiusculo_tem_letra` | blob com 8 dígitos iniciais (cerca de 2,3%), prefixo maiúsculo com letra | passou, 3 de 3 execuções |
| O a5 original segue barrando prefixo curto, maiúsculo e de outro sha | `Leitura.test_a5_prefixo_curto_maiusculo_ou_de_outro_sha_nao_tira` | prefixo de 6, maiúsculo, `deadbee` | passou |
| Nada mais do módulo muda | módulo `tests.test_hist_parecer_sha_nao_commit` (16 testes) | n/a | 16 testes, OK |

## Cenários e resultado real
- Módulo local: `python3 -m unittest tests.test_hist_parecer_sha_nao_commit` → `Ran 16 tests`, OK.
- Teste novo: determinístico, procura a data cujo parecer gera blob com 8 dígitos iniciais (varre 2026 a 2030) e confere o caso em vez de depender do acaso; 3 execuções seguidas, OK.
- Vermelho com o prefixo de hoje: o `bin/forge-testes --vermelho 24c365773e5c --modulos test_hist_parecer_sha_nao_commit` saiu `nenhum teste prova a mudança` (16 `não prova (passa na base)`, rc=0 do relatório). Era esperado: a mudança é no próprio arquivo de teste, que a ferramenta mantém no HEAD, e a base de código não muda; a ferramenta não mede conserto de teste. A prova foi por mutante, abaixo.
- Mutante da função (cópia em `$TMPDIR`, `maiusculo` trocada por `return sha[:8].upper()`, o prefixo de antes): o teste novo cai com `AssertionError: Tuples differ: (False, True, False) != (True, True, True)` (prefixo sem letra); o mutante morre. O a5 original continua verde sob o mutante, como se espera (o blob dele tem letra), logo só o teste novo guarda o caso.
- Acessibilidade, contrato de API e E2E: n/a (teste interno da fábrica).
- Janela de carga: n/a (sem rodada longa nem E2E; suíte inteira no CI).
- Risco residual aceito: `maiusculo` levanta `StopIteration` se os 40 hex forem dígitos (probabilidade desprezível, cerca de 7 em 1 bilhão por blob); não vale cartão.
