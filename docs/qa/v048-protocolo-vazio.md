---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-protocolo-vazio
commit: 7e09b1b8ba8bd8b8667f405dde257b0aeef7f205
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 protocolo vazio (E14.254, PR 995, 1ª rodada)

- ci: 7e09b1b8ba8bd8b8667f405dde257b0aeef7f205 verde via 0415e430671fe0595a0c52dc26310f482f121890 (diff do descendente só em docs/security/); fora bateria (pareceres), catraca e bateria: suítes 1/5 a 5/5, passos, python 3.14, verificações longas, instalação e árvore provada: pass. `bateria (pareceres)` fail no run do descendente (espera parecer).

## Achados
- A1 (bloqueante) hooks/conformidade.py:313 · Reproduzido: com remote.origin.vcs vazio e alias.remote- na config da cópia, o hook do head roda o shell do alias (marca criada, sem nada no PATH). O vazio vira um transporte de nome vazio; a mudança não fecha o A6 (mesmo achado do review de segurança, A1).
- A2 (bloqueante) tests/mutantes/v048-protocolo-vazio.json:5 · A prova de mutação só troca vazio por none; o teste irmão só cobre vcs=none com helper no PATH. Falta teste com alias.remote-<nome> sem PATH (vcs vazio e vcs=none) e mutante que remova a correção real. Critério mudou: o teste passa no head com a fuga aberta.
- A3 (recomendado) docs/hooks.md:77 · Texto, comentário (conformidade.py:311) e changelog afirmam que o vazio não libera transporte; falso (A1). Alinhar ao mecanismo corrigido.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste irmão falha com none e passa com vazio | `ParecerDeItem(+NoForge).test_transporte_chamado_none_nao_roda_no_clone_parcial` | transporte `none` com `git-remote-none` no PATH | passou |
| Mutante morre por asserção | `C1B2-PROTOCOLO-VAZIO-M1` | `GIT_ALLOW_PROTOCOL` | morreu |
| Controle fecha o transporte de nome livre da cópia (A6) | sonda: vcs vazio + alias.remote- (sem PATH) | nome vazio e alias da cópia | falhou: marca criada |
| M32 com texto alinhado | `v0481-f1p2-c1b2-4.json` | n/a | só texto; sem teste novo |

## Cenários e resultado real
- Vermelho (`bin/forge-testes --vermelho a25d07abb --modulos tests.test_conformidade_pareceres`): `vermelho: base=a25d07abb9cf head=7e09b1b8ba8b`; revertidos à base: hooks/conformidade.py, docs/hooks.md, changelog; `ParecerDeItem.test_transporte_chamado_none_nao_roda_no_clone_parcial · H=ok · B=falha · prova (asserção)` e o par `ParecerDeItemNoForge`; contagem: não prova (passa na base)=48; prova (asserção)=2.
- Mutante: `bin/forge-mutante tests/mutantes/v048-protocolo-vazio.json` deu `C1B2-PROTOCOLO-VAZIO-M1 · morreu · hooks/conformidade.py:313`. A lista cobre a linha mudada, mas não mata a fuga real (A2).
- Sonda local (git 2.43.0, teste do autor ajustado só na minha cópia e revertido): vcs vazio + `alias.remote-` com `!touch MARCA11`, sem PATH; resultado: `AssertionError: True is not false : o hook rodou o transporte chamado none da cópia`. Correção sugerida pela segurança: `GIT_NO_LAZY_FETCH=1` no `SEM_PROTOCOLO`; dono: autor.
- O defeito é o A1 (severidade alta); sem arquivo separado em docs/qa/bugs.
